"""Morning Star and Morning Doji Star candlestick detectors."""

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


def detect_morning_star(bars: Sequence[CandleBar], idx: int) -> PatternMatch | None:
    if idx < 2:
        return None
    b1, b2, b3 = bars[idx - 2], bars[idx - 1], bars[idx]
    if not (is_bearish(b1) and is_bullish(b3)):
        return None
    if body_size(b2) > body_size(b1) * 0.45:
        return None
    midpoint_b1 = (b1.open + b1.close) / 2.0
    if b3.close <= midpoint_b1:
        return None
    is_doji_star = body_size(b2) <= total_range(b2) * 0.12
    name = "Morning Doji Star" if is_doji_star else "Morning Star"
    weight = 0.98 if is_doji_star else 0.94
    trend_ok = prior_trend(bars, idx - 2) == "downtrend"
    vol_ratio = b3.volume / max(1.0, avg_volume(bars, idx))
    quality, conf = score_pattern(weight, 78.0, trend_ok, vol_ratio)
    return PatternMatch(
        pattern_name=name,
        category="candlestick",
        direction="bullish",
        confidence=conf,
        quality_score=quality,
        reliability_weight=weight,
        confirmation_required=f"Hold above star low {min(b1.low, b2.low, b3.low):.2f}",
        confirmed=True,
        invalidation_price=round(min(b1.low, b2.low, b3.low), 4),
        timestamp=b3.timestamp,
        evidence=f"3-bar reversal closing above midpoint {midpoint_b1:.2f} of first bearish candle",
    )
