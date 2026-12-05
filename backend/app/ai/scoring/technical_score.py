"""Configurable technical, fundamental, news, risk, and composite scoring."""

from app.utils.math_utils import clamp


def compute_technical_component_score(
    trend_score: float,
    pattern_score: float,
    volume_confirmed: bool,
) -> float:
    bonus = 5.0 if volume_confirmed else 0.0
    return round(clamp(trend_score * 0.7 + pattern_score * 0.3 + bonus, 0.0, 100.0), 2)
