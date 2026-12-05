"""Evening Star and Evening Doji Star candlestick detectors."""

from typing import Sequence

from app.market_data.base import CandleBar
from app.patterns.candlestick.base import (
    PatternMatch,
    avg_volume,
    body_size,
    is_bearish,
    is_bullish,
    prior_trend,
    score_pattern,
    total_range,
)


def detect_evening_star(bars: Sequence[CandleBar], idx: int) -> PatternMatch | None:
    if idx < 2:
        return None
    b1, b2, b3 = bars[idx - 2], bars[idx - 1], bars[idx]
    if not (is_bullish(b1) and is_bearish(b3)):
        return None
    if body_size(b2) > body_size(b1) * 0.45:
        return None
    midpoint_b1 = (b1.open + b1.close) / 2.0
    if b3.close >= midpoint_b1:
        return None
    is_doji_star = body_size(b2) <= total_range(b2) * 0.12
    name = "Evening Doji Star" if is_doji_star else "Evening Star"
    weight = 0.98 if is_doji_star else 0.94
    trend_ok = prior_trend(bars, idx - 2) == "uptrend"
    vol_ratio = b3.volume / max(1.0, avg_volume(bars, idx))
    quality, conf = score_pattern(weight, 78.0, trend_ok, vol_ratio)
    return PatternMatch(
        pattern_name=name,
        category="candlestick",
        direction="bearish",
        confidence=conf,
        quality_score=quality,
        reliability_weight=weight,
        confirmation_required=f"Stay below star high {max(b1.high, b2.high, b3.high):.2f}",
        confirmed=True,
        invalidation_price=round(max(b1.high, b2.high, b3.high), 4),
        timestamp=b3.timestamp,
        evidence=f"3-bar reversal closing below midpoint {midpoint_b1:.2f} of first bullish candle",
    )
