"""Volume Weighted Average Price (VWAP)."""

import numpy as np
import pandas as pd


def calculate_vwap(
    high: pd.Series, low: pd.Series, close: pd.Series, volume: pd.Series
) -> pd.Series:
    typical_price = (high + low + close) / 3.0
    cum_vol = volume.cumsum().replace(0.0, np.nan)
    return (typical_price * volume).cumsum() / cum_vol
