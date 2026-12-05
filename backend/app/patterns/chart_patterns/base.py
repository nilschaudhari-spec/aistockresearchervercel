"""Chart pattern swing pivot utilities."""

from typing import Sequence

from app.market_data.base import CandleBar


def find_swing_peaks(bars: Sequence[CandleBar], window: int = 3) -> list[tuple[int, float]]:
    peaks: list[tuple[int, float]] = []
    for i in range(window, len(bars) - window):
        h = bars[i].high
        if all(h >= bars[j].high for j in range(i - window, i + window + 1) if j != i):
            peaks.append((i, h))
    return peaks


def find_swing_troughs(bars: Sequence[CandleBar], window: int = 3) -> list[tuple[int, float]]:
    troughs: list[tuple[int, float]] = []
    for i in range(window, len(bars) - window):
        l = bars[i].low
        if all(l <= bars[j].low for j in range(i - window, i + window + 1) if j != i):
            troughs.append((i, l))
    return troughs
