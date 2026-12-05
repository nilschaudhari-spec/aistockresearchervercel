"""Scheduled market scanner tasks."""

from app.tasks.celery_app import celery_app
from app.utils.market_calendar import is_trading_day, now_ist


@celery_app.task(name="app.tasks.scanner_tasks.run_scheduled_scan")
def run_scheduled_scan() -> dict:
    current = now_ist()
    if not is_trading_day(current.date()):
        return {"skipped": True, "reason": "Holiday or weekend"}
    return {"skipped": False, "status": "scan_dispatched", "timestamp": current.isoformat()}
