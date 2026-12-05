"""Alert rules engine with cooldown and deduplication."""

from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.alert import AlertRule
from app.services.notification_service import dispatch_notification
from app.websocket.manager import ws_manager


async def create_alert_rule(
    db: AsyncSession,
    user_id: str,
    canonical_symbol: str,
    alert_type: str,
    threshold: float | None = None,
    condition: dict | None = None,
    cooldown_minutes: int = 30,
    channels: list[str] | None = None,
) -> AlertRule:
    rule = AlertRule(
        user_id=user_id,
        canonical_symbol=canonical_symbol.upper(),
        alert_type=alert_type,
        threshold=threshold,
        condition=condition or {},
        cooldown_minutes=cooldown_minutes,
        channels=channels or ["web"],
    )
    db.add(rule)
    await db.commit()
    await db.refresh(rule)
    return rule


async def list_alert_rules(db: AsyncSession, user_id: str) -> list[AlertRule]:
    return list(
        (
            await db.execute(
                select(AlertRule)
                .where(AlertRule.user_id == user_id)
                .order_by(AlertRule.created_at.desc())
            )
        )
        .scalars()
        .all()
    )


async def evaluate_price_alert(
    db: AsyncSession, rule: AlertRule, current_price: float, change_pct: float = 0.0
) -> bool:
    """Evaluate an alert rule respecting cooldown and deduplication."""
    now = datetime.now(timezone.utc)
    if rule.last_triggered_at:
        last_ts = (
            rule.last_triggered_at
            if rule.last_triggered_at.tzinfo
            else rule.last_triggered_at.replace(tzinfo=timezone.utc)
        )
        if now - last_ts < timedelta(minutes=rule.cooldown_minutes):
            return False

    triggered = False
    if rule.alert_type == "price_above" and rule.threshold is not None and current_price >= rule.threshold:
        triggered = True
    elif rule.alert_type == "price_below" and rule.threshold is not None and current_price <= rule.threshold:
        triggered = True
    elif rule.alert_type == "pct_change" and rule.threshold is not None and abs(change_pct) >= rule.threshold:
        triggered = True

    if triggered:
        rule.last_triggered_at = now
        await db.commit()
        dedup_key = f"alert:{rule.id}:{now.strftime('%Y%m%d%H')}"
        await dispatch_notification(
            db,
            user_id=rule.user_id,
            title=f"Alert Triggered: {rule.canonical_symbol}",
            message=f"{rule.alert_type} threshold {rule.threshold} met at price {current_price}",
            channels=rule.channels,
            dedup_key=dedup_key,
        )
        await ws_manager.broadcast(
            {
                "type": "alert_triggered",
                "symbol": rule.canonical_symbol,
                "alert_type": rule.alert_type,
                "price": current_price,
            }
        )
    return triggered
