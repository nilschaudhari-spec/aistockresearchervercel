"""Portfolio P&L and return performance summary."""


def summarize_performance(valued_holdings: list[dict], cash_balance: float) -> dict:
    invested = sum(h["invested_value"] for h in valued_holdings)
    market_val = sum(h["market_value"] for h in valued_holdings)
    unrealized = market_val - invested
    total_equity = cash_balance + market_val
    return {
        "total_invested": round(invested, 2),
        "holdings_market_value": round(market_val, 2),
        "cash_balance": round(cash_balance, 2),
        "total_equity": round(total_equity, 2),
        "unrealized_pnl": round(unrealized, 2),
        "unrealized_pnl_pct": round((unrealized / invested * 100.0) if invested > 0 else 0.0, 2),
    }
