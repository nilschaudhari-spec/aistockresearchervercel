"""Permission-guarded news intelligence tool for NewsAgent."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AuthorizationError
from app.core.permissions import is_agent_tool_allowed
from app.services.news_service import query_news


async def tool_analyze_news(agent_name: str, db: AsyncSession, canonical_symbol: str) -> dict:
    if not is_agent_tool_allowed(agent_name, "news:analyze"):
        raise AuthorizationError(f"Agent '{agent_name}' not authorized for news:analyze")
    data = await query_news(db, symbol=canonical_symbol, limit=20)
    articles = [
        {
            "title": a.title,
            "source": a.source,
            "url": a.url,
            "published_at": a.published_at.isoformat(),
            "event_type": a.event_type,
            "sentiment_label": a.sentiment_label,
            "sentiment_score": a.sentiment_score,
            "credibility_score": a.credibility_score,
            "impact_score": a.impact_score,
        }
        for a in data["articles"]
    ]
    return {
        "count": data["count"],
        "avg_sentiment_score": data["avg_sentiment_score"],
        "contradictory_news": data["contradictory_news"],
        "provider_status": data["provider_status"],
        "articles": articles,
    }
