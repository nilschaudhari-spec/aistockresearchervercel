"""Rising and Falling Wedge chart pattern detectors."""

from typing import Sequence

import numpy as np

from app.market_data.base import CandleBar
from app.patterns.candlestick.base import PatternMatch


def detect_wedge(bars: Sequence[CandleBar], lookback: int = 25) -> PatternMatch | None:
    if len(bars) < lookback:
        return None
    window = bars[-lookback:]
    x = np.arange(lookback, dtype=float)
    highs = np.array([b.high for b in window], dtype=float)
    lows = np.array([b.low for b in window], dtype=float)
    mean_p = float(np.mean([b.close for b in window]))
    sh = float(np.polyfit(x, highs, 1)[0]) / max(1e-6, mean_p)
    sl = float(np.polyfit(x, lows, 1)[0]) / max(1e-6, mean_p)

    if sh > 0.0003 and sl > sh * 1.15:
        return PatternMatch(
            pattern_name="Rising Wedge",
            category="chart",
            direction="bearish",
            confidence=70.0,
            quality_score=71.0,
            reliability_weight=0.78,
            confirmation_required=f"Breakdown below {lows[-1]:.2f}",
            confirmed=window[-1].close < float(np.min(lows[-4:-1])),
            invalidation_price=round(float(np.max(highs[-3:])), 4),
            timestamp=bars[-1].timestamp,
            evidence="Both boundaries slope upward while narrowing",
        )
    if sl < -0.0003 and sh < sl * 1.15:
        return PatternMatch(
            pattern_name="Falling Wedge",
            category="chart",
            direction="bullish",
            confidence=72.0,
            quality_score=73.0,
            reliability_weight=0.80,
            confirmation_required=f"Breakout above {highs[-1]:.2f}",
            confirmed=window[-1].close > float(np.max(highs[-4:-1])),
            invalidation_price=round(float(np.min(lows[-3:])), 4),
            timestamp=bars[-1].timestamp,
            evidence="Both boundaries slope downward while narrowing",
        )
    return None
