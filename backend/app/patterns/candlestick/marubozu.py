"""Bullish and Bearish Marubozu candlestick detectors."""

from typing import Sequence

from app.market_data.base import CandleBar
from app.patterns.candlestick.base import (
    PatternMatch,
    avg_volume,
    body_size,
    is_bullish,
    lower_wick,
    score_pattern,
    total_range,
    upper_wick,
)


def detect_marubozu(
    bars: Sequence[CandleBar], idx: int, min_body_ratio: float = 0.85
) -> PatternMatch | None:
    bar = bars[idx]
    rng = total_range(bar)
    body = body_size(bar)
    if body / rng < min_body_ratio or upper_wick(bar) > rng * 0.08 or lower_wick(bar) > rng * 0.08:
        return None
    bull = is_bullish(bar)
    vol_ratio = bar.volume / max(1.0, avg_volume(bars, idx))
    quality, conf = score_pattern(0.87, 76.0, True, vol_ratio)
    return PatternMatch(
        pattern_name="Bullish Marubozu" if bull else "Bearish Marubozu",
        category="candlestick",
        direction="bullish" if bull else "bearish",
        confidence=conf,
        quality_score=quality,
        reliability_weight=0.87,
        confirmation_required="Continuation in direction of Marubozu",
        confirmed=True,
        invalidation_price=round(bar.low if bull else bar.high, 4),
        timestamp=bar.timestamp,
        evidence=f"Full-bodied candle ({body / rng * 100:.1f}% of range) with minimal wicks",
    )
