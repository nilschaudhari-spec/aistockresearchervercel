"""Stochastic RSI."""

import numpy as np
import pandas as pd

from app.indicators.rsi import calculate_rsi


def calculate_stochastic_rsi(
    close: pd.Series,
    rsi_period: int = 14,
    stoch_period: int = 14,
    k_smooth: int = 3,
    d_smooth: int = 3,
) -> dict[str, pd.Series]:
    rsi = calculate_rsi(close, period=rsi_period)
    min_rsi = rsi.rolling(window=stoch_period, min_periods=stoch_period).min()
    max_rsi = rsi.rolling(window=stoch_period, min_periods=stoch_period).max()
    denom = (max_rsi - min_rsi).replace(0.0, np.nan)
    stoch_rsi = 100.0 * (rsi - min_rsi) / denom
    k = stoch_rsi.rolling(window=k_smooth, min_periods=k_smooth).mean()
    d = k.rolling(window=d_smooth, min_periods=d_smooth).mean()
    return {"stoch_rsi": stoch_rsi, "k": k, "d": d}
