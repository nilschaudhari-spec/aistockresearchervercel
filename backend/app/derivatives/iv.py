"""Implied Volatility (IV) Newton-Raphson / bisection solver."""

from app.derivatives.greeks import calculate_option_greeks


def solve_implied_volatility(
    market_price: float,
    spot: float,
    strike: float,
    time_to_expiry_years: float,
    rate: float = 0.065,
    option_type: str = "CE",
) -> float:
    low, high = 0.01, 3.0
    for _ in range(50):
        mid = 0.5 * (low + high)
        est = calculate_option_greeks(spot, strike, time_to_expiry_years, rate, mid, option_type)[
            "theoretical_price"
        ]
        if abs(est - market_price) < 1e-4:
            return round(mid * 100.0, 2)
        if est < market_price:
            low = mid
        else:
            high = mid
    return round(0.5 * (low + high) * 100.0, 2)
