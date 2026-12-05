"""Standard, Fibonacci, and Camarilla Pivot Points."""


def calculate_pivots(high: float, low: float, close: float) -> dict[str, float]:
    pp = (high + low + close) / 3.0
    rng = high - low
    return {
        "pivot": round(pp, 4),
        "r1": round(2.0 * pp - low, 4),
        "r2": round(pp + rng, 4),
        "r3": round(high + 2.0 * (pp - low), 4),
        "s1": round(2.0 * pp - high, 4),
        "s2": round(pp - rng, 4),
        "s3": round(low - 2.0 * (high - pp), 4),
        "fib_r1": round(pp + 0.382 * rng, 4),
        "fib_r2": round(pp + 0.618 * rng, 4),
        "fib_s1": round(pp - 0.382 * rng, 4),
        "fib_s2": round(pp - 0.618 * rng, 4),
    }
