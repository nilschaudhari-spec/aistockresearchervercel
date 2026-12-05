"""Consolidation range breakout detector."""

from typing import Sequence

from app.market_data.base import CandleBar
from app.patterns.breakout.base import volume_ratio
from app.patterns.candlestick.base import PatternMatch


def detect_range_breakout(
    bars: Sequence[CandleBar], lookback: int = 15, max_range_pct: float = 0.06
) -> PatternMatch | None:
    if len(bars) < lookback + 1:
        return None
    base = bars[-(lookback + 1) : -1]
    hi = max(b.high for b in base)
    lo = min(b.low for b in base)
    if (hi - lo) / max(1e-6, lo) > max_range_pct:
        return None
    cur = bars[-1]
    vr = volume_ratio(bars, lookback)
    if cur.close > hi:
        return PatternMatch(
            pattern_name="Range Breakout (Up)",
            category="breakout",
            direction="bullish",
            confidence=round(min(94.0, 68.0 + vr * 10.0), 2),
            quality_score=78.0,
            reliability_weight=0.88,
            confirmation_required=f"Hold above {hi:.2f}",
            confirmed=vr >= 1.1,
            invalidation_price=round(lo, 4),
            timestamp=cur.timestamp,
            evidence=f"Expanded upward out of tight {lookback}-bar box [{lo:.2f}, {hi:.2f}]",
        )
    if cur.close < lo:
        return PatternMatch(
            pattern_name="Range Breakout (Down)",
            category="breakout",
            direction="bearish",
            confidence=round(min(94.0, 68.0 + vr * 10.0), 2),
            quality_score=78.0,
            reliability_weight=0.88,
            confirmation_required=f"Stay below {lo:.2f}",
            confirmed=vr >= 1.1,
            invalidation_price=round(hi, 4),
            timestamp=cur.timestamp,
            evidence=f"Expanded downward out of tight {lookback}-bar box [{lo:.2f}, {hi:.2f}]",
        )
    return None
