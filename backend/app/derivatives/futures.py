"""Futures basis, annualized carry, and OI buildup classifier."""


def analyze_futures(
    spot: float,
    futures_price: float,
    price_change_pct: float,
    oi_change_pct: float,
    days_to_expiry: int = 20,
) -> dict:
    basis = round(futures_price - spot, 2)
    basis_pct = round((basis / max(1e-6, spot)) * 100.0, 3)
    ann_carry = round(basis_pct * (365.0 / max(1, days_to_expiry)), 2)

    if price_change_pct > 0 and oi_change_pct > 0:
        buildup = "long_buildup"
    elif price_change_pct < 0 and oi_change_pct > 0:
        buildup = "short_buildup"
    elif price_change_pct > 0 and oi_change_pct < 0:
        buildup = "short_covering"
    elif price_change_pct < 0 and oi_change_pct < 0:
        buildup = "long_unwinding"
    else:
        buildup = "neutral"

    return {
        "spot": spot,
        "futures_price": futures_price,
        "basis": basis,
        "basis_pct": basis_pct,
        "annualized_carry_pct": ann_carry,
        "buildup": buildup,
    }
