"""Keltner Channels."""

import pandas as pd

from app.indicators.atr import calculate_atr
from app.indicators.ema import calculate_ema


def calculate_keltner(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    ema_period: int = 20,
    atr_period: int = 10,
    multiplier: float = 2.0,
) -> dict[str, pd.Series]:
    middle = calculate_ema(close, ema_period)
    atr = calculate_atr(high, low, close, period=atr_period)
    return {
        "upper": middle + multiplier * atr,
        "middle": middle,
        "lower": middle - multiplier * atr,
    }
