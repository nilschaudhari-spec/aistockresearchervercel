"""Fibonacci retracement and extension levels."""


def calculate_fibonacci_levels(swing_high: float, swing_low: float) -> dict[str, float]:
    diff = swing_high - swing_low
    return {
        "high": round(swing_high, 4),
        "low": round(swing_low, 4),
        "retracement_23_6": round(swing_high - 0.236 * diff, 4),
        "retracement_38_2": round(swing_high - 0.382 * diff, 4),
        "retracement_50_0": round(swing_high - 0.500 * diff, 4),
        "retracement_61_8": round(swing_high - 0.618 * diff, 4),
        "retracement_78_6": round(swing_high - 0.786 * diff, 4),
        "extension_127_2": round(swing_high + 0.272 * diff, 4),
        "extension_161_8": round(swing_high + 0.618 * diff, 4),
    }
