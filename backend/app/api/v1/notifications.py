"""Notifications API routes."""

from datetime import datetime

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.exceptions import NotFoundError
from app.database.session import get_db
from app.models.alert import NotificationRecord
from app.models.user import User
from app.notifications.email import EmailNotifier
from app.notifications.push import PushNotifier
from app.notifications.telegram import TelegramNotifier
from app.services.notification_service import list_notifications

router = APIRouter(prefix="/notifications", tags=["Notifications"])


class NotificationOut(BaseModel):
    id: str
    title: str
    message: str
    channel: str
    is_read: bool
    created_at: datetime

    model_config = {"from_attributes": True}


@router.get("", response_model=list[NotificationOut])
async def get_notifications(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list:
    return await list_notifications(db, current_user.id)


@router.get("/channels/status")
async def notification_channels_status(_: User = Depends(get_current_user)) -> list[dict]:
    return [
        {"channel": "web", "configured": True, "status": "ready"},
        {"channel": "email", "configured": EmailNotifier().is_configured(), "status": "ready" if EmailNotifier().is_configured() else "unconfigured"},
        {"channel": "telegram", "configured": TelegramNotifier().is_configured(), "status": "ready" if TelegramNotifier().is_configured() else "unconfigured"},
        {"channel": "push", "configured": PushNotifier().is_configured(), "status": "ready" if PushNotifier().is_configured() else "unconfigured"},
    ]


@router.patch("/{notification_id}/read", response_model=NotificationOut)
async def mark_read(
    notification_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> NotificationRecord:
    rec = (
        await db.execute(
            select(NotificationRecord).where(
                NotificationRecord.id == notification_id,
                NotificationRecord.user_id == current_user.id,
            )
        )
    ).scalar_one_or_none()
    if rec is None:
        raise NotFoundError("Notification not found")
    rec.is_read = True
    await db.commit()
    await db.refresh(rec)
    return rec
