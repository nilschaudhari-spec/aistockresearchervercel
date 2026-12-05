"""News ingestion provider interface and deterministic article pipeline."""

from app.core.config import get_settings
from app.news_intelligence.credibility import score_source_credibility
from app.news_intelligence.deduplication import compute_content_hash
from app.news_intelligence.entity_extraction import extract_entities
from app.news_intelligence.event_classification import classify_event
from app.news_intelligence.impact import compute_impact_score
from app.news_intelligence.normalization import RawNewsItem, normalize_news_item
from app.news_intelligence.sentiment import analyze_sentiment


class NewsProviderAdapter:
    """Adapter checking configured external news provider credentials."""

    def __init__(self) -> None:
        self.api_key = get_settings().news_api_key.strip()

    def is_configured(self) -> bool:
        return bool(self.api_key)

    def status(self) -> dict:
        return {
            "provider": "configured_news_api",
            "configured": self.is_configured(),
            "status": "ready" if self.is_configured() else "unconfigured",
        }


def process_raw_news(raw: RawNewsItem) -> dict:
    item = normalize_news_item(raw)
    full_text = f"{item.title}. {item.summary}"
    symbols, sectors = extract_entities(full_text, item.symbols)
    sentiment_label, sentiment_score = analyze_sentiment(full_text)
    credibility = score_source_credibility(item.source)
    event_type = classify_event(full_text)
    impact = compute_impact_score(event_type, sentiment_score, credibility, item.published_at)  # type: ignore[arg-type]
    return {
        "content_hash": compute_content_hash(item.title, item.source),
        "title": item.title,
        "summary": item.summary,
        "source": item.source,
        "url": item.url,
        "published_at": item.published_at,
        "event_type": event_type,
        "sentiment_label": sentiment_label,
        "sentiment_score": sentiment_score,
        "credibility_score": credibility,
        "impact_score": impact,
        "symbols": symbols,
        "sectors": sectors,
    }
