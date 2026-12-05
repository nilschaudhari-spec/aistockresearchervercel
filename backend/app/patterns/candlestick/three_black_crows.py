"""Three Black Crows candlestick detector."""

from typing import Sequence

from app.market_data.base import CandleBar
from app.patterns.candlestick.base import (
    PatternMatch,
    avg_volume,
    body_size,
    is_bearish,
    prior_trend,
    score_pattern,
    total_range,
)


def detect_three_black_crows(bars: Sequence[CandleBar], idx: int) -> PatternMatch | None:
    if idx < 2:
        return None
    b1, b2, b3 = bars[idx - 2], bars[idx - 1], bars[idx]
    if not (is_bearish(b1) and is_bearish(b2) and is_bearish(b3)):
        return None
    if not (b2.close < b1.close and b3.close < b2.close):
        return None
    if not (b1.close <= b2.open <= b1.open and b2.close <= b3.open <= b2.open):
        return None
    if any(body_size(b) / total_range(b) < 0.55 for b in (b1, b2, b3)):
        return None
    trend_ok = prior_trend(bars, idx - 2) in ("uptrend", "neutral")
    vol_ratio = b3.volume / max(1.0, avg_volume(bars, idx))
    quality, conf = score_pattern(0.93, 80.0, trend_ok, vol_ratio)
    return PatternMatch(
        pattern_name="Three Black Crows",
        category="candlestick",
        direction="bearish",
        confidence=conf,
        quality_score=quality,
        reliability_weight=0.93,
        confirmation_required=f"Stay below {b2.open:.2f}",
        confirmed=True,
        invalidation_price=round(b1.high, 4),
        timestamp=b3.timestamp,
        evidence="Three consecutive strong bearish closes opening within prior bodies",
    )
