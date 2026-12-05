"""Tweezer Top candlestick detector."""

from typing import Sequence

from app.market_data.base import CandleBar
from app.patterns.candlestick.base import (
    PatternMatch,
    avg_volume,
    is_bearish,
    is_bullish,
    prior_trend,
    score_pattern,
)


def detect_tweezer_top(
    bars: Sequence[CandleBar], idx: int, tolerance_pct: float = 0.002
) -> PatternMatch | None:
    if idx < 1:
        return None
    prev, cur = bars[idx - 1], bars[idx]
    if not (is_bullish(prev) and is_bearish(cur)):
        return None
    if abs(prev.high - cur.high) / max(1e-6, prev.high) > tolerance_pct:
        return None
    trend_ok = prior_trend(bars, idx - 1) == "uptrend"
    vol_ratio = cur.volume / max(1.0, avg_volume(bars, idx))
    quality, conf = score_pattern(0.79, 68.0, trend_ok, vol_ratio)
    return PatternMatch(
        pattern_name="Tweezer Top",
        category="candlestick",
        direction="bearish",
        confidence=conf,
        quality_score=quality,
        reliability_weight=0.79,
        confirmation_required=f"Close below {cur.low:.2f}",
        confirmed=idx + 1 < len(bars) and bars[idx + 1].close < cur.low,
        invalidation_price=round(max(prev.high, cur.high), 4),
        timestamp=cur.timestamp,
        evidence=f"Matching resistance highs ({prev.high:.2f} / {cur.high:.2f}) with bearish reversal",
    )
