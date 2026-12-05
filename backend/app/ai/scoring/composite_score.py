"""Configurable weighted composite research score (not a probability of profit)."""

from app.ai.scoring.fundamental_score import compute_fundamental_component_score
from app.ai.scoring.news_score import compute_news_component_score
from app.ai.scoring.risk_score import compute_risk_component_score
from app.ai.scoring.technical_score import compute_technical_component_score


def compute_composite_research_score(
    technical_score: float,
    fundamental_data: dict | None,
    news_summary: dict | None,
    risk_summary: dict | None,
    weights: dict[str, float] | None = None,
) -> dict:
    w = weights or {
        "technical": 0.40,
        "fundamental": 0.30,
        "news": 0.15,
        "risk_safety": 0.15,
    }
    f_score = compute_fundamental_component_score(fundamental_data)
    n_score = compute_news_component_score(news_summary)
    r_score = compute_risk_component_score(risk_summary)
    safety_score = max(0.0, 100.0 - r_score)

    composite = (
        technical_score * w.get("technical", 0.40)
        + f_score * w.get("fundamental", 0.30)
        + n_score * w.get("news", 0.15)
        + safety_score * w.get("risk_safety", 0.15)
    )
    return {
        "composite_research_score": round(composite, 2),
        "risk_score": r_score,
        "components": {
            "technical": round(technical_score, 2),
            "fundamental": f_score,
            "news": n_score,
            "risk_safety": round(safety_score, 2),
        },
        "weights": w,
        "methodology": "Deterministic weighted composite of technical, fundamental, news, and risk-safety analytics. Not a guaranteed probability of profit.",
    }
