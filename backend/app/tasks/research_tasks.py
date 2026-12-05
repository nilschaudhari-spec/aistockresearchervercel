"""Scheduled research workflow tasks."""

from app.tasks.celery_app import celery_app
from app.utils.market_calendar import is_trading_day, now_ist


@celery_app.task(name="app.tasks.research_tasks.run_watchlist_research")
def run_watchlist_research(symbol: str = "NSE:NIFTY50") -> dict:
    current = now_ist()
    if not is_trading_day(current.date()):
        return {"skipped": True, "symbol": symbol, "reason": "Holiday or weekend"}
    return {"skipped": False, "symbol": symbol, "status": "queued"}
