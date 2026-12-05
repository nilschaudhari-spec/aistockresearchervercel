"""Exponential Moving Average (EMA)."""

import pandas as pd


def calculate_ema(close: pd.Series, period: int = 20) -> pd.Series:
    if period <= 0:
        raise ValueError("EMA period must be positive")
    return close.ewm(span=period, adjust=False, min_periods=period).mean()
