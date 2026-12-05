"""Multi-leg option strategy payoff computation."""


def compute_strategy_payoff(legs: list[dict], spot_range: list[float]) -> list[dict]:
    """Compute expiry payoff curve for multi-leg CE/PE/FUT strategies."""
    curve: list[dict] = []
    for s in spot_range:
        total_pnl = 0.0
        for leg in legs:
            side = 1.0 if leg["side"].upper() == "BUY" else -1.0
            qty = float(leg.get("quantity", 1))
            premium = float(leg.get("premium", 0.0))
            strike = float(leg.get("strike", s))
            kind = leg["option_type"].upper()
            if kind in ("CE", "CALL"):
                intrinsic = max(0.0, s - strike)
                pnl = (intrinsic - premium) * side * qty
            elif kind in ("PE", "PUT"):
                intrinsic = max(0.0, strike - s)
                pnl = (intrinsic - premium) * side * qty
            else:  # FUT
                pnl = (s - strike) * side * qty
            total_pnl += pnl
        curve.append({"spot": round(s, 2), "pnl": round(total_pnl, 2)})
    return curve
