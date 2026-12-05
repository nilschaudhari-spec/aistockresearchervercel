"""Portfolio, instrument, and sector exposure calculations."""


def compute_exposures(holdings: list[dict], total_equity: float) -> dict:
    denom = max(1e-6, total_equity)
    instrument_exp: dict[str, float] = {}
    sector_exp: dict[str, float] = {}
    gross_exposure = 0.0

    for h in holdings:
        val = abs(float(h.get("market_value", h.get("quantity", 0) * h.get("current_price", 0.0))))
        sym = str(h.get("canonical_symbol", "UNKNOWN"))
        sec = str(h.get("sector", "Diversified"))
        gross_exposure += val
        instrument_exp[sym] = round(instrument_exp.get(sym, 0.0) + val / denom * 100.0, 2)
        sector_exp[sec] = round(sector_exp.get(sec, 0.0) + val / denom * 100.0, 2)

    hhi = sum((pct / 100.0) ** 2 for pct in instrument_exp.values())
    return {
        "gross_exposure": round(gross_exposure, 2),
        "leverage": round(gross_exposure / denom, 3),
        "instrument_exposure_pct": instrument_exp,
        "sector_exposure_pct": sector_exp,
        "concentration_hhi": round(hhi, 4),
    }
