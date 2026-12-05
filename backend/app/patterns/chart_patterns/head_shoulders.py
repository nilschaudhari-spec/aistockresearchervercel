"""Head and Shoulders chart pattern detector."""

from typing import Sequence

from app.market_data.base import CandleBar
from app.patterns.candlestick.base import PatternMatch
from app.patterns.chart_patterns.base import find_swing_peaks


def detect_head_shoulders(bars: Sequence[CandleBar], shoulder_tol: float = 0.035) -> PatternMatch | None:
    if len(bars) < 25:
        return None
    slice_bars = bars[-80:]
    peaks = find_swing_peaks(slice_bars, window=2)
    if len(peaks) < 3:
        return None
    (i1, ls), (i2, head), (i3, rs) = peaks[-3], peaks[-2], peaks[-1]
    if not (head > ls * 1.015 and head > rs * 1.015):
        return None
    if abs(ls - rs) / max(1e-6, ls) > shoulder_tol:
        return None
    neckline = min(b.low for b in slice_bars[i1 : i3 + 1])
    confirmed = slice_bars[-1].close < neckline
    return PatternMatch(
        pattern_name="Head and Shoulders",
        category="chart",
        direction="bearish",
        confidence=84.0 if confirmed else 68.0,
        quality_score=80.0,
        reliability_weight=0.92,
        confirmation_required=f"Break below neckline {neckline:.2f}",
        confirmed=confirmed,
        invalidation_price=round(head, 4),
        timestamp=bars[-1].timestamp,
        evidence=f"LS={ls:.2f}, Head={head:.2f}, RS={rs:.2f}, Neckline={neckline:.2f}",
    )
