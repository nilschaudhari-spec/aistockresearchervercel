"""News intelligence service for ingestion, deduplication, and symbol/sector querying."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.news import NewsArticle
from app.news_intelligence.impact import detect_contradictory_news
from app.news_intelligence.ingestion import NewsProviderAdapter, process_raw_news
from app.news_intelligence.normalization import RawNewsItem


async def ingest_news_items(db: AsyncSession, items: list[RawNewsItem]) -> dict:
    existing_hashes = set((await db.execute(select(NewsArticle.content_hash))).scalars().all())
    inserted = 0
    deduplicated = 0
    for raw in items:
        processed = process_raw_news(raw)
        if processed["content_hash"] in existing_hashes:
            deduplicated += 1
            continue
        db.add(NewsArticle(**processed))
        existing_hashes.add(processed["content_hash"])
        inserted += 1
    if inserted:
        await db.commit()
    return {"inserted": inserted, "deduplicated": deduplicated, "provider_status": NewsProviderAdapter().status()}


async def query_news(
    db: AsyncSession,
    symbol: str | None = None,
    sector: str | None = None,
    limit: int = 50,
) -> dict:
    rows = (
        await db.execute(select(NewsArticle).order_by(NewsArticle.published_at.desc()).limit(limit * 3))
    ).scalars().all()
    filtered = []
    for art in rows:
        if symbol and symbol.upper() not in [s.upper() for s in (art.symbols or [])]:
            continue
        if sector and sector.lower() not in [s.lower() for s in (art.sectors or [])]:
            continue
        filtered.append(art)
        if len(filtered) >= limit:
            break

    sentiments = [a.sentiment_label for a in filtered]
    avg_sentiment = round(sum(a.sentiment_score for a in filtered) / len(filtered), 3) if filtered else 0.0
    return {
        "count": len(filtered),
        "avg_sentiment_score": avg_sentiment,
        "contradictory_news": detect_contradictory_news(sentiments),
        "provider_status": NewsProviderAdapter().status(),
        "articles": filtered,
    }
