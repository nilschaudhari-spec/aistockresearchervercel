"""Black-Scholes option pricing and Greeks calculations."""

import math


def _norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def _norm_pdf(x: float) -> float:
    return math.exp(-0.5 * x * x) / math.sqrt(2.0 * math.pi)


def calculate_option_greeks(
    spot: float,
    strike: float,
    time_to_expiry_years: float,
    rate: float,
    iv: float,
    option_type: str = "CE",
) -> dict[str, float]:
    t = max(1e-5, time_to_expiry_years)
    sigma = max(1e-4, iv)
    sqrt_t = math.sqrt(t)
    d1 = (math.log(max(1e-6, spot) / max(1e-6, strike)) + (rate + 0.5 * sigma * sigma) * t) / (sigma * sqrt_t)
    d2 = d1 - sigma * sqrt_t

    is_call = option_type.upper() in ("CE", "CALL", "C")
    if is_call:
        price = spot * _norm_cdf(d1) - strike * math.exp(-rate * t) * _norm_cdf(d2)
        delta = _norm_cdf(d1)
        theta = (
            -(spot * _norm_pdf(d1) * sigma) / (2.0 * sqrt_t)
            - rate * strike * math.exp(-rate * t) * _norm_cdf(d2)
        ) / 365.0
        rho = strike * t * math.exp(-rate * t) * _norm_cdf(d2) / 100.0
    else:
        price = strike * math.exp(-rate * t) * _norm_cdf(-d2) - spot * _norm_cdf(-d1)
        delta = _norm_cdf(d1) - 1.0
        theta = (
            -(spot * _norm_pdf(d1) * sigma) / (2.0 * sqrt_t)
            + rate * strike * math.exp(-rate * t) * _norm_cdf(-d2)
        ) / 365.0
        rho = -strike * t * math.exp(-rate * t) * _norm_cdf(-d2) / 100.0

    gamma = _norm_pdf(d1) / (spot * sigma * sqrt_t)
    vega = spot * _norm_pdf(d1) * sqrt_t / 100.0

    return {
        "theoretical_price": round(max(0.0, price), 4),
        "delta": round(delta, 4),
        "gamma": round(gamma, 6),
        "theta_daily": round(theta, 4),
        "vega": round(vega, 4),
        "rho": round(rho, 4),
    }
