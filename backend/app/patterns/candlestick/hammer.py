"""Hammer candlestick pattern detector."""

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


def detect_hammer(
    bars: Sequence[CandleBar],
    idx: int,
    min_lower_wick_ratio: float = 2.0,
    max_upper_wick_ratio: float = 0.35,
) -> PatternMatch | None:
    bar = bars[idx]
    body = max(1e-6, body_size(bar))
    lw = lower_wick(bar)
    uw = upper_wick(bar)
    rng = total_range(bar)
    if lw < body * min_lower_wick_ratio or uw > body * max_upper_wick_ratio or body / rng > 0.4:
        return None
    trend = prior_trend(bars, idx)
    if trend != "downtrend":
        return None
    vol_ratio = bar.volume / max(1.0, avg_volume(bars, idx))
    geom = min(100.0, 60.0 + (lw / body) * 10.0)
    quality, conf = score_pattern(0.88, geom, True, vol_ratio)
    confirmed = idx + 1 < len(bars) and bars[idx + 1].close > bar.high
    return PatternMatch(
        pattern_name="Hammer",
        category="candlestick",
        direction="bullish",
        confidence=conf,
        quality_score=quality,
        reliability_weight=0.88,
        confirmation_required=f"Next close above {bar.high:.2f}",
        confirmed=confirmed,
        invalidation_price=round(bar.low, 4),
        timestamp=bar.timestamp,
        evidence=f"Lower wick {lw:.2f} >= {min_lower_wick_ratio}x body {body:.2f} after downtrend",
    )
