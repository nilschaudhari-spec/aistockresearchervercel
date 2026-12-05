"""Volatility regime estimation (realized volatility and VIX-equivalent classification)."""

import math
from typing import Sequence


def compute_realized_volatility(closes: Sequence[float], annualization: int = 252) -> float:
    if len(closes) < 5:
        return 0.0
    returns = [
        math.log(closes[i] / closes[i - 1])
        for i in range(1, len(closes))
        if closes[i - 1] > 0 and closes[i] > 0
    ]
    if len(returns) < 2:
        return 0.0
    mean = sum(returns) / len(returns)
    var = sum((r - mean) ** 2 for r in returns) / (len(returns) - 1)
    return round(math.sqrt(var * annualization) * 100.0, 2)


def classify_volatility(vol_pct: float) -> str:
    if vol_pct < 14.0:
        return "low"
    if vol_pct < 24.0:
        return "normal"
    if vol_pct < 35.0:
        return "elevated"
    return "extreme"
