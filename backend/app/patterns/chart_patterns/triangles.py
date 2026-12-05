"""Ascending, Descending, and Symmetrical Triangle chart pattern detectors."""

from typing import Sequence

import numpy as np

from app.market_data.base import CandleBar
from app.patterns.candlestick.base import PatternMatch


def detect_triangle(bars: Sequence[CandleBar], lookback: int = 30) -> PatternMatch | None:
    if len(bars) < lookback:
        return None
    window = bars[-lookback:]
    x = np.arange(lookback, dtype=float)
    highs = np.array([b.high for b in window], dtype=float)
    lows = np.array([b.low for b in window], dtype=float)

    slope_high = float(np.polyfit(x, highs, 1)[0])
    slope_low = float(np.polyfit(x, lows, 1)[0])
    mean_p = float(np.mean([b.close for b in window]))
    norm_h = slope_high / max(1e-6, mean_p)
    norm_l = slope_low / max(1e-6, mean_p)

    # Converging upper/lower boundaries
    if norm_h - norm_l >= -0.0002:
        return None

    if abs(norm_h) < 0.0005 and norm_l > 0.0005:
        name, direction = "Ascending Triangle", "bullish"
    elif norm_h < -0.0005 and abs(norm_l) < 0.0005:
        name, direction = "Descending Triangle", "bearish"
    elif norm_h < -0.0003 and norm_l > 0.0003:
        name, direction = "Symmetrical Triangle", "neutral"
    else:
        return None

    res_level = float(np.max(highs[-5:]))
    sup_level = float(np.min(lows[-5:]))
    confirmed = (
        (direction == "bullish" and window[-1].close > res_level * 0.998)
        or (direction == "bearish" and window[-1].close < sup_level * 1.002)
    )
    return PatternMatch(
        pattern_name=name,
        category="chart",
        direction=direction,
        confidence=74.0 if confirmed else 62.0,
        quality_score=72.0,
        reliability_weight=0.82,
        confirmation_required=f"Break beyond [{sup_level:.2f}, {res_level:.2f}]",
        confirmed=confirmed,
        invalidation_price=round(sup_level if direction == "bullish" else res_level, 4),
        timestamp=bars[-1].timestamp,
        evidence=f"Converging trendlines (upper slope={norm_h:.5f}, lower slope={norm_l:.5f})",
    )
