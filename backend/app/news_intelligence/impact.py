"""News impact and recency scoring plus contradictory-news detection."""

from datetime import datetime, timezone


def compute_impact_score(
    event_type: str,
    sentiment_score: float,
    credibility: float,
    published_at: datetime,
) -> float:
    event_weights = {
        "earnings": 0.90,
        "regulatory": 0.92,
        "corporate_action": 0.80,
        "macro": 0.78,
        "order_or_capex": 0.72,
        "general": 0.50,
    }
    base = event_weights.get(event_type, 0.50)
    age_hours = max(0.0, (datetime.now(timezone.utc) - published_at).total_seconds() / 3600.0)
    recency = max(0.25, 1.0 - (age_hours / 168.0))  # decays over 7 days
    impact = (base * 0.45 + credibility * 0.30 + abs(sentiment_score) * 0.25) * recency
    return round(min(1.0, impact), 3)


def detect_contradictory_news(sentiments: list[str]) -> bool:
    return "positive" in sentiments and "negative" in sentiments
