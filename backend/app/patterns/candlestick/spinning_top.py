"""Spinning Top candlestick detector."""

from typing import Sequence

from app.market_data.base import CandleBar
from app.patterns.candlestick.base import (
    PatternMatch,
    avg_volume,
    body_size,
    lower_wick,
    score_pattern,
    total_range,
    upper_wick,
)


def detect_spinning_top(bars: Sequence[CandleBar], idx: int) -> PatternMatch | None:
    bar = bars[idx]
    rng = total_range(bar)
    body = body_size(bar)
    uw = upper_wick(bar)
    lw = lower_wick(bar)
    if not (0.10 < body / rng <= 0.30 and uw > body and lw > body):
        return None
    vol_ratio = bar.volume / max(1.0, avg_volume(bars, idx))
    quality, conf = score_pattern(0.55, 55.0, True, vol_ratio)
    return PatternMatch(
        pattern_name="Spinning Top",
        category="candlestick",
        direction="neutral",
        confidence=conf,
        quality_score=quality,
        reliability_weight=0.55,
        confirmation_required="Breakout above high or below low",
        confirmed=False,
        invalidation_price=None,
        timestamp=bar.timestamp,
        evidence="Small body centered between balanced upper and lower wicks",
    )
