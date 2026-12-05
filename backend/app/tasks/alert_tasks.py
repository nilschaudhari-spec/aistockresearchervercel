"""Scheduled alert evaluation tasks."""

from app.tasks.celery_app import celery_app
from app.utils.market_calendar import is_trading_day, now_ist


@celery_app.task(name="app.tasks.alert_tasks.evaluate_active_alerts")
def evaluate_active_alerts() -> dict:
    current = now_ist()
    if not is_trading_day(current.date()):
        return {"skipped": True, "reason": "Holiday or weekend"}
    return {"skipped": False, "status": "alerts_checked"}
