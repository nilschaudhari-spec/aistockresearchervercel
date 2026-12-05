"""Celery application and Indian Market IST schedule configuration."""

from celery import Celery
from celery.schedules import crontab

from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "stock_researcher",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)

celery_app.conf.update(
    timezone="Asia/Kolkata",
    enable_utc=True,
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    beat_schedule={
        "pre-market-brief": {
            "task": "app.tasks.market_tasks.pre_market_check",
            "schedule": crontab(hour=8, minute=45, day_of_week="1-5"),
        },
        "intraday-scanner-sweep": {
            "task": "app.tasks.scanner_tasks.run_scheduled_scan",
            "schedule": crontab(minute="*/15", hour="9-15", day_of_week="1-5"),
        },
        "post-market-report": {
            "task": "app.tasks.report_tasks.generate_post_market_summary",
            "schedule": crontab(hour=16, minute=0, day_of_week="1-5"),
        },
    },
)
