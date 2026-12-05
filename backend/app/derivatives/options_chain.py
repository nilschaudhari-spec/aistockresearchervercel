"""Options chain builder and Greeks enrichment."""

from app.derivatives.greeks import calculate_option_greeks
from app.derivatives.open_interest import analyze_open_interest


def build_option_chain_summary(
    spot: float,
    strikes: list[dict],
    days_to_expiry: int = 14,
    risk_free_rate: float = 0.065,
    default_iv: float = 0.16,
) -> dict:
    t = max(1, days_to_expiry) / 365.0
    enriched = []
    for row in strikes:
        k = float(row["strike"])
        iv_ce = float(row.get("ce_iv", default_iv))
        iv_pe = float(row.get("pe_iv", default_iv))
        ce_g = calculate_option_greeks(spot, k, t, risk_free_rate, iv_ce, "CE")
        pe_g = calculate_option_greeks(spot, k, t, risk_free_rate, iv_pe, "PE")
        enriched.append(
            {
                "strike": k,
                "ce_oi": float(row.get("ce_oi", 0.0)),
                "pe_oi": float(row.get("pe_oi", 0.0)),
                "ce_ltp": row.get("ce_ltp", ce_g["theoretical_price"]),
                "pe_ltp": row.get("pe_ltp", pe_g["theoretical_price"]),
                "ce_greeks": ce_g,
                "pe_greeks": pe_g,
            }
        )
    oi_stats = analyze_open_interest(enriched, spot)
    return {"spot": spot, "days_to_expiry": days_to_expiry, "oi_summary": oi_stats, "chain": enriched}
