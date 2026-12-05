"""Deterministic financial sentiment scoring for Indian market news."""

POSITIVE_TERMS = {
    "surge", "beat", "beats", "record", "growth", "profit", "upgrade", "bullish",
    "expansion", "dividend", "buyback", "order win", "approval", "outperform", "rally",
    "strong", "margin expansion", "rate cut",
}
NEGATIVE_TERMS = {
    "fall", "drop", "miss", "misses", "loss", "downgrade", "bearish", "probe",
    "penalty", "sebi notice", "default", "fraud", "cut", "slump", "weak",
    "margin pressure", "rate hike", "pledge", "layoff", "ban",
}


def analyze_sentiment(text: str) -> tuple[str, float]:
    lower = text.lower()
    pos = sum(1 for term in POSITIVE_TERMS if term in lower)
    neg = sum(1 for term in NEGATIVE_TERMS if term in lower)
    total = pos + neg
    if total == 0:
        return "neutral", 0.0
    score = (pos - neg) / total
    label = "positive" if score >= 0.2 else ("negative" if score <= -0.2 else "neutral")
    return label, round(score, 3)
