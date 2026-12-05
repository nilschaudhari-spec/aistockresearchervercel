"""Scheduled news ingestion tasks."""

from app.news_intelligence.ingestion import NewsProviderAdapter
from app.tasks.celery_app import celery_app


@celery_app.task(name="app.tasks.news_tasks.poll_news_feeds")
def poll_news_feeds() -> dict:
    adapter = NewsProviderAdapter()
    if not adapter.is_configured():
        return {"skipped": True, "reason": "news_api_key unconfigured"}
    return {"skipped": False, "status": "polled"}
