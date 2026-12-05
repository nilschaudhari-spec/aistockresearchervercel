"""Scheduled market monitoring tasks guarded by Indian trading calendar."""

from app.tasks.celery_app import celery_app
from app.utils.market_calendar import get_market_session, is_trading_day, now_ist


@celery_app.task(name="app.tasks.market_tasks.pre_market_check")
def pre_market_check() -> dict:
    current = now_ist()
    if not is_trading_day(current.date()):
        return {"skipped": True, "reason": "Indian market holiday or weekend"}
    return {
        "skipped": False,
        "ist_time": current.isoformat(),
        "nse_session": get_market_session(current, "NSE"),
        "mcx_session": get_market_session(current, "MCX"),
    }
