"""Scanner rule evaluation and trigger extraction."""

from app.schemas.pattern import PatternAnalysisResponse
from app.schemas.technical import TechnicalAnalysisResponse


def evaluate_triggers_and_evidence(
    tech: TechnicalAnalysisResponse,
    patterns: PatternAnalysisResponse,
    rel_vol: float,
) -> tuple[str, list[str]]:
    triggers: list[str] = []
    evidence = list(tech.evidence)

    if patterns.breakouts:
        bo = patterns.breakouts[0]
        triggers.append(bo.pattern_name)
        evidence.append(bo.evidence)
    if patterns.chart_patterns:
        cp = patterns.chart_patterns[0]
        triggers.append(cp.pattern_name)
        evidence.append(cp.evidence)
    if patterns.candlestick_patterns:
        cs = patterns.candlestick_patterns[-1]
        triggers.append(cs.pattern_name)
        evidence.append(cs.evidence)
    if rel_vol >= 1.5:
        triggers.append(f"High Relative Volume ({rel_vol:.2f}x)")
        evidence.append(f"Volume spike {rel_vol:.2f}x 20-bar average")

    if not triggers:
        triggers.append(f"{tech.trend.title()} Technical Bias")
    return " | ".join(triggers[:3]), evidence[:8]
