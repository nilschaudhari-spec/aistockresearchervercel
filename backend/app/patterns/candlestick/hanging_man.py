"""Hanging Man candlestick pattern detector."""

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


def detect_hanging_man(
    bars: Sequence[CandleBar], idx: int, min_lower_wick_ratio: float = 2.0
) -> PatternMatch | None:
    bar = bars[idx]
    body = max(1e-6, body_size(bar))
    lw = lower_wick(bar)
    uw = upper_wick(bar)
    if lw < body * min_lower_wick_ratio or uw > body * 0.35 or body / total_range(bar) > 0.4:
        return None
    if prior_trend(bars, idx) != "uptrend":
        return None
    vol_ratio = bar.volume / max(1.0, avg_volume(bars, idx))
    quality, conf = score_pattern(0.74, min(100.0, 58.0 + (lw / body) * 8.0), True, vol_ratio)
    confirmed = idx + 1 < len(bars) and bars[idx + 1].close < bar.low
    return PatternMatch(
        pattern_name="Hanging Man",
        category="candlestick",
        direction="bearish",
        confidence=conf,
        quality_score=quality,
        reliability_weight=0.74,
        confirmation_required=f"Next close below {bar.low:.2f}",
        confirmed=confirmed,
        invalidation_price=round(bar.high, 4),
        timestamp=bar.timestamp,
        evidence=f"Lower wick {lw:.2f} >= {min_lower_wick_ratio}x body after uptrend",
    )
