"""Shooting Star candlestick pattern detector."""

from typing import Sequence

from app.market_data.base import CandleBar
from app.patterns.candlestick.base import (
    PatternMatch,
    avg_volume,
    body_size,
    lower_wick,
    prior_trend,
    score_pattern,
    total_range,
    upper_wick,
)


def detect_shooting_star(
    bars: Sequence[CandleBar], idx: int, min_upper_wick_ratio: float = 2.0
) -> PatternMatch | None:
    bar = bars[idx]
    body = max(1e-6, body_size(bar))
    uw = upper_wick(bar)
    lw = lower_wick(bar)
    if uw < body * min_upper_wick_ratio or lw > body * 0.35 or body / total_range(bar) > 0.4:
        return None
    if prior_trend(bars, idx) != "uptrend":
        return None
    vol_ratio = bar.volume / max(1.0, avg_volume(bars, idx))
    quality, conf = score_pattern(0.86, min(100.0, 62.0 + (uw / body) * 9.0), True, vol_ratio)
    confirmed = idx + 1 < len(bars) and bars[idx + 1].close < bar.low
    return PatternMatch(
        pattern_name="Shooting Star",
        category="candlestick",
        direction="bearish",
        confidence=conf,
        quality_score=quality,
        reliability_weight=0.86,
        confirmation_required=f"Next close below {bar.low:.2f}",
        confirmed=confirmed,
        invalidation_price=round(bar.high, 4),
        timestamp=bar.timestamp,
        evidence=f"Upper wick {uw:.2f} >= {min_upper_wick_ratio}x body after uptrend",
    )
