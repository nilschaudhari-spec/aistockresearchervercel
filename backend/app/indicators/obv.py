"""On-Balance Volume (OBV)."""

import numpy as np
import pandas as pd


def calculate_obv(close: pd.Series, volume: pd.Series) -> pd.Series:
    direction = np.sign(close.diff()).fillna(0.0)
    return (direction * volume).cumsum()
