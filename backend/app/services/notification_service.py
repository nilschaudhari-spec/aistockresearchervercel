"""Notification persistence, deduplication, and multi-channel dispatch."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.alert import NotificationRecord
from app.notifications.email import EmailNotifier
from app.notifications.push import PushNotifier
from app.notifications.telegram import TelegramNotifier


async def dispatch_notification(
    db: AsyncSession,
    user_id: str,
    title: str,
    message: str,
    channels: list[str] | None = None,
    dedup_key: str | None = None,
    recipient_email: str = "",
) -> dict:
    if dedup_key:
        existing = (
            await db.execute(
                select(NotificationRecord).where(
                    NotificationRecord.user_id == user_id,
                    NotificationRecord.dedup_key == dedup_key,
                )
            )
        ).scalar_one_or_none()
        if existing is not None:
            return {"deduplicated": True, "notification_id": existing.id, "deliveries": []}

    record = NotificationRecord(
        user_id=user_id,
        title=title,
        message=message,
        channel=",".join(channels or ["web"]),
        dedup_key=dedup_key,
    )
    db.add(record)
    await db.commit()
    await db.refresh(record)

    deliveries = [{"channel": "web", "sent": True, "status": "stored"}]
    req_channels = set(channels or ["web"])
    if "email" in req_channels:
        deliveries.append(await EmailNotifier().send(recipient_email, title, message))
    if "telegram" in req_channels:
        deliveries.append(await TelegramNotifier().send("", title, message))
    if "push" in req_channels:
        deliveries.append(await PushNotifier().send("", title, message))

    return {"deduplicated": False, "notification_id": record.id, "deliveries": deliveries}


async def list_notifications(db: AsyncSession, user_id: str) -> list[NotificationRecord]:
    return list(
        (
            await db.execute(
                select(NotificationRecord)
                .where(NotificationRecord.user_id == user_id)
                .order_by(NotificationRecord.created_at.desc())
                .limit(100)
            )
        )
        .scalars()
        .all()
    )
