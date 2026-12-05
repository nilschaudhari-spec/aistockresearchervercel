"""Breakout detection shared helpers."""

from typing import Sequence

from app.market_data.base import CandleBar


def volume_ratio(bars: Sequence[CandleBar], lookback: int = 20) -> float:
    if len(bars) < 2:
        return 1.0
    hist = bars[max(0, len(bars) - 1 - lookback) : -1]
    avg = sum(b.volume for b in hist) / max(1, len(hist))
    return bars[-1].volume / max(1.0, avg)
