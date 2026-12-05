"""News intelligence component scoring."""

from app.utils.math_utils import clamp


def compute_news_component_score(news_summary: dict | None) -> float:
    if not news_summary or news_summary.get("count", 0) == 0:
        return 50.0
    avg_sent = float(news_summary.get("avg_sentiment_score", 0.0))  # -1..1
    contradiction_penalty = 8.0 if news_summary.get("contradictory_news") else 0.0
    return round(clamp(50.0 + avg_sent * 35.0 - contradiction_penalty, 0.0, 100.0), 2)
