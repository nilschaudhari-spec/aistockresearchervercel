"""Simple Moving Average (SMA)."""

import pandas as pd


def calculate_sma(close: pd.Series, period: int = 20) -> pd.Series:
    if period <= 0:
        raise ValueError("SMA period must be positive")
    return close.rolling(window=period, min_periods=period).mean()
