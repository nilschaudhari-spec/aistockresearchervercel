"""Doji, Dragonfly Doji, and Gravestone Doji candlestick detectors."""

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


def detect_doji(
    bars: Sequence[CandleBar], idx: int, max_body_ratio: float = 0.1
) -> PatternMatch | None:
    bar = bars[idx]
    rng = total_range(bar)
    body = body_size(bar)
    if body / rng > max_body_ratio:
        return None
    uw = upper_wick(bar)
    lw = lower_wick(bar)
    vol_ratio = bar.volume / max(1.0, avg_volume(bars, idx))

    if lw >= rng * 0.65 and uw <= rng * 0.15:
        name, direction, weight = "Dragonfly Doji", "bullish", 0.78
    elif uw >= rng * 0.65 and lw <= rng * 0.15:
        name, direction, weight = "Gravestone Doji", "bearish", 0.78
    else:
        name, direction, weight = "Doji", "neutral", 0.62

    quality, conf = score_pattern(weight, 62.0, True, vol_ratio)
    return PatternMatch(
        pattern_name=name,
        category="candlestick",
        direction=direction,
        confidence=conf,
        quality_score=quality,
        reliability_weight=weight,
        confirmation_required="Directional close beyond Doji range",
        confirmed=False,
        invalidation_price=round(bar.low if direction == "bullish" else bar.high, 4),
        timestamp=bar.timestamp,
        evidence=f"Tiny body ({body:.2f}) relative to range ({rng:.2f})",
    )
