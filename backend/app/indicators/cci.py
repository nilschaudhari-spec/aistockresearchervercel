"""Commodity Channel Index (CCI)."""

import numpy as np
import pandas as pd


def calculate_cci(
    high: pd.Series, low: pd.Series, close: pd.Series, period: int = 20
) -> pd.Series:
    tp = (high + low + close) / 3.0
    sma_tp = tp.rolling(window=period, min_periods=period).mean()
    mean_dev = tp.rolling(window=period, min_periods=period).apply(
        lambda x: float(np.mean(np.abs(x - np.mean(x)))), raw=True
    )
    return (tp - sma_tp) / (0.015 * mean_dev.replace(0.0, np.nan))
