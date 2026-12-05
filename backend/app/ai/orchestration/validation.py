"""Evidence validation and cross-agent conflict detection."""

from app.ai.agents.base_agent import AgentOutput


def validate_evidence_and_detect_conflicts(
    outputs: dict[str, AgentOutput],
    freshness: dict,
    quality: dict,
) -> dict:
    contradictions: list[str] = []
    missing_data: list[str] = []
    evidence: list[str] = []

    if not quality.get("valid", True):
        missing_data.append("OHLCV dataset failed integrity validation")
    if freshness.get("status") == "unconfigured":
        missing_data.append("Live market data feed is unconfigured")

    for name, out in outputs.items():
        evidence.extend(out.evidence)
        missing_data.extend(out.limitations)
        contradictions.extend(out.contradictions)
        if out.status in ("partial", "failed"):
            missing_data.append(f"{name}: {out.summary}")

    tech = outputs.get("technical_agent")
    fund = outputs.get("fundamental_agent")
    news = outputs.get("news_agent")

    if tech and fund and tech.status == "completed" and fund.status == "completed":
        t_trend = tech.findings.get("trend")
        f_score = fund.findings.get("fundamental_score", 50.0)
        if t_trend == "bullish" and f_score < 40.0:
            contradictions.append("Conflict: Technical trend is bullish while fundamentals are weak (<40)")
        elif t_trend == "bearish" and f_score > 70.0:
            contradictions.append("Conflict: Technical trend is bearish while fundamentals are strong (>70)")

    if tech and news and tech.status == "completed" and news.status == "completed":
        t_trend = tech.findings.get("trend")
        n_sent = news.findings.get("avg_sentiment_score", 0.0)
        if t_trend == "bullish" and n_sent <= -0.3:
            contradictions.append("Conflict: Bullish technicals vs negative news sentiment")
        elif t_trend == "bearish" and n_sent >= 0.3:
            contradictions.append("Conflict: Bearish technicals vs positive news sentiment")

    return {
        "evidence": list(dict.fromkeys(evidence)),
        "contradictions": list(dict.fromkeys(contradictions)),
        "missing_data": list(dict.fromkeys(missing_data)),
        "passed": len(outputs) > 0,
    }
