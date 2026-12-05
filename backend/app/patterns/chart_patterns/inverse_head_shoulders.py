"""Inverse Head and Shoulders chart pattern detector."""

from typing import Sequence

from app.market_data.base import CandleBar
from app.patterns.candlestick.base import PatternMatch
from app.patterns.chart_patterns.base import find_swing_troughs


def detect_inverse_head_shoulders(
    bars: Sequence[CandleBar], shoulder_tol: float = 0.035
) -> PatternMatch | None:
    if len(bars) < 25:
        return None
    slice_bars = bars[-80:]
    troughs = find_swing_troughs(slice_bars, window=2)
    if len(troughs) < 3:
        return None
    (i1, ls), (i2, head), (i3, rs) = troughs[-3], troughs[-2], troughs[-1]
    if not (head < ls * 0.985 and head < rs * 0.985):
        return None
    if abs(ls - rs) / max(1e-6, ls) > shoulder_tol:
        return None
    neckline = max(b.high for b in slice_bars[i1 : i3 + 1])
    confirmed = slice_bars[-1].close > neckline
    return PatternMatch(
        pattern_name="Inverse Head and Shoulders",
        category="chart",
        direction="bullish",
        confidence=84.0 if confirmed else 69.0,
        quality_score=80.0,
        reliability_weight=0.92,
        confirmation_required=f"Break above neckline {neckline:.2f}",
        confirmed=confirmed,
        invalidation_price=round(head, 4),
        timestamp=bars[-1].timestamp,
        evidence=f"LS={ls:.2f}, Head={head:.2f}, RS={rs:.2f}, Neckline={neckline:.2f}",
    )
