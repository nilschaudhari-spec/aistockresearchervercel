"""Inside Bar candlestick detector."""

from typing import Sequence

from app.market_data.base import CandleBar
from app.patterns.candlestick.base import PatternMatch, avg_volume, score_pattern


def detect_inside_bar(bars: Sequence[CandleBar], idx: int) -> PatternMatch | None:
    if idx < 1:
        return None
    mother, cur = bars[idx - 1], bars[idx]
    if not (cur.high <= mother.high and cur.low >= mother.low and (cur.high - cur.low) < (mother.high - mother.low)):
        return None
    vol_ratio = cur.volume / max(1.0, avg_volume(bars, idx))
    quality, conf = score_pattern(0.70, 64.0, True, vol_ratio)
    return PatternMatch(
        pattern_name="Inside Bar",
        category="candlestick",
        direction="neutral",
        confidence=conf,
        quality_score=quality,
        reliability_weight=0.70,
        confirmation_required=f"Breakout above {mother.high:.2f} or below {mother.low:.2f}",
        confirmed=False,
        invalidation_price=None,
        timestamp=cur.timestamp,
        evidence=f"Range [{cur.low:.2f}, {cur.high:.2f}] consolidated inside mother bar [{mother.low:.2f}, {mother.high:.2f}]",
    )
