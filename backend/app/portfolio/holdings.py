"""Portfolio holdings valuation helpers."""


def valuate_holdings(holdings: list[dict], latest_prices: dict[str, float]) -> list[dict]:
    valued = []
    for h in holdings:
        sym = h["canonical_symbol"]
        qty = int(h["quantity"])
        avg = float(h["average_price"])
        cur = float(latest_prices.get(sym, avg))
        invested = qty * avg
        mv = qty * cur
        pnl = mv - invested
        pnl_pct = (pnl / invested * 100.0) if invested > 0 else 0.0
        valued.append(
            {
                "canonical_symbol": sym,
                "quantity": qty,
                "average_price": round(avg, 2),
                "current_price": round(cur, 2),
                "invested_value": round(invested, 2),
                "market_value": round(mv, 2),
                "unrealized_pnl": round(pnl, 2),
                "unrealized_pnl_pct": round(pnl_pct, 2),
                "sector": h.get("sector", "Diversified"),
            }
        )
    return valued
