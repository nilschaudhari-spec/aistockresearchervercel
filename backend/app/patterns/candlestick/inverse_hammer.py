"""Inverse Hammer candlestick pattern detector."""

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


def detect_inverse_hammer(
    bars: Sequence[CandleBar], idx: int, min_upper_wick_ratio: float = 2.0
) -> PatternMatch | None:
    bar = bars[idx]
    body = max(1e-6, body_size(bar))
    uw = upper_wick(bar)
    lw = lower_wick(bar)
    rng = total_range(bar)
    if uw < body * min_upper_wick_ratio or lw > body * 0.35 or body / rng > 0.4:
        return None
    if prior_trend(bars, idx) != "downtrend":
        return None
    vol_ratio = bar.volume / max(1.0, avg_volume(bars, idx))
    quality, conf = score_pattern(0.76, min(100.0, 58.0 + (uw / body) * 8.0), True, vol_ratio)
    confirmed = idx + 1 < len(bars) and bars[idx + 1].close > bar.high
    return PatternMatch(
        pattern_name="Inverse Hammer",
        category="candlestick",
        direction="bullish",
        confidence=conf,
        quality_score=quality,
        reliability_weight=0.76,
        confirmation_required=f"Next close above {bar.high:.2f}",
        confirmed=confirmed,
        invalidation_price=round(bar.low, 4),
        timestamp=bar.timestamp,
        evidence=f"Upper wick {uw:.2f} >= {min_upper_wick_ratio}x body after downtrend",
    )
