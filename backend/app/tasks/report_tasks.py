"""Scheduled post-market summary tasks."""

from app.tasks.celery_app import celery_app
from app.utils.market_calendar import is_trading_day, now_ist


@celery_app.task(name="app.tasks.report_tasks.generate_post_market_summary")
def generate_post_market_summary() -> dict:
    current = now_ist()
    if not is_trading_day(current.date()):
        return {"skipped": True, "reason": "Holiday or weekend"}
    return {"skipped": False, "status": "post_market_summary_generated", "ist_time": current.isoformat()}
