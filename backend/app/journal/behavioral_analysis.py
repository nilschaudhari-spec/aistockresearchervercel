"""Behavioral analytics over trade journal emotion tags."""

from collections import Counter

from app.models.journal import TradeJournalEntry


def analyze_behavioral_patterns(entries: list[TradeJournalEntry]) -> dict:
    if not entries:
        return {"emotion_counts": {}, "pnl_by_emotion": {}, "insight": "No journal entries recorded."}
    counts = Counter(e.emotion_tag for e in entries)
    pnl_by_emotion: dict[str, float] = {}
    for e in entries:
        pnl_by_emotion[e.emotion_tag] = round(pnl_by_emotion.get(e.emotion_tag, 0.0) + e.pnl, 2)
    best_emotion = max(pnl_by_emotion.items(), key=lambda x: x[1])[0]
    return {
        "emotion_counts": dict(counts),
        "pnl_by_emotion": pnl_by_emotion,
        "insight": f"Best historical outcomes occurred under '{best_emotion}' mindset.",
    }
