"""Bullish and Bearish Flag chart pattern detectors."""

from typing import Sequence

from app.market_data.base import CandleBar
from app.patterns.candlestick.base import PatternMatch


def detect_flag(bars: Sequence[CandleBar], pole_len: int = 10, flag_len: int = 8) -> PatternMatch | None:
    if len(bars) < pole_len + flag_len:
        return None
    pole = bars[-(pole_len + flag_len) : -flag_len]
    flag = bars[-flag_len:]
    pole_move = (pole[-1].close - pole[0].open) / max(1e-6, pole[0].open)
    flag_high = max(b.high for b in flag)
    flag_low = min(b.low for b in flag)
    flag_range = (flag_high - flag_low) / max(1e-6, flag_low)

    if pole_move >= 0.06 and flag_range <= 0.045 and flag[-1].close >= pole[-1].close * 0.95:
        confirmed = bars[-1].close >= flag_high * 0.998
        return PatternMatch(
            pattern_name="Bullish Flag",
            category="chart",
            direction="bullish",
            confidence=78.0 if confirmed else 65.0,
            quality_score=76.0,
            reliability_weight=0.85,
            confirmation_required=f"Breakout above flag high {flag_high:.2f}",
            confirmed=confirmed,
            invalidation_price=round(flag_low, 4),
            timestamp=bars[-1].timestamp,
            evidence=f"Sharp +{pole_move*100:.1f}% pole followed by tight {flag_range*100:.1f}% consolidation",
        )
    if pole_move <= -0.06 and flag_range <= 0.045 and flag[-1].close <= pole[-1].close * 1.05:
        confirmed = bars[-1].close <= flag_low * 1.002
        return PatternMatch(
            pattern_name="Bearish Flag",
            category="chart",
            direction="bearish",
            confidence=78.0 if confirmed else 65.0,
            quality_score=76.0,
            reliability_weight=0.85,
            confirmation_required=f"Breakdown below flag low {flag_low:.2f}",
            confirmed=confirmed,
            invalidation_price=round(flag_high, 4),
            timestamp=bars[-1].timestamp,
            evidence=f"Sharp {pole_move*100:.1f}% drop followed by tight consolidation",
        )
    return None
