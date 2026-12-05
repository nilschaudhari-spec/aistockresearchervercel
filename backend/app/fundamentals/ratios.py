"""Fundamental financial ratios calculation."""

from app.utils.math_utils import safe_div


def compute_ratios(data: dict) -> dict[str, float]:
    revenue = float(data.get("revenue", 0.0))
    prev_revenue = float(data.get("prev_revenue", 0.0))
    ebitda = float(data.get("ebitda", 0.0))
    ebit = float(data.get("ebit", ebitda * 0.85))
    net_profit = float(data.get("net_profit", 0.0))
    eps = float(data.get("eps", 0.0))
    prev_eps = float(data.get("prev_eps", 0.0))
    equity = float(data.get("equity", 0.0))
    total_debt = float(data.get("total_debt", 0.0))
    total_assets = float(data.get("total_assets", equity + total_debt))
    current_assets = float(data.get("current_assets", 0.0))
    current_liabilities = float(data.get("current_liabilities", 0.0))
    interest_expense = float(data.get("interest_expense", 0.0))
    operating_cf = float(data.get("operating_cash_flow", 0.0))
    capex = float(data.get("capex", 0.0))
    fcf = float(data.get("free_cash_flow", operating_cf - capex))
    price = float(data.get("price", 0.0))
    shares = float(data.get("shares", 0.0))
    market_cap = float(data.get("market_cap", price * shares))
    cash = float(data.get("cash", 0.0))
    dividend_per_share = float(data.get("dividend_per_share", 0.0))

    ev = market_cap + total_debt - cash
    capital_employed = max(1e-6, equity + total_debt)

    return {
        "revenue_growth_pct": round(safe_div((revenue - prev_revenue) * 100.0, abs(prev_revenue)), 2),
        "ebitda_margin_pct": round(safe_div(ebitda * 100.0, revenue), 2),
        "net_margin_pct": round(safe_div(net_profit * 100.0, revenue), 2),
        "eps_growth_pct": round(safe_div((eps - prev_eps) * 100.0, abs(prev_eps)), 2),
        "roe_pct": round(safe_div(net_profit * 100.0, equity), 2),
        "roce_pct": round(safe_div(ebit * 100.0, capital_employed), 2),
        "roa_pct": round(safe_div(net_profit * 100.0, total_assets), 2),
        "debt_to_equity": round(safe_div(total_debt, equity), 2),
        "interest_coverage": round(safe_div(ebit, interest_expense, default=10.0), 2),
        "current_ratio": round(safe_div(current_assets, current_liabilities, default=1.5), 2),
        "free_cash_flow": round(fcf, 2),
        "pe_ratio": round(safe_div(price, eps), 2),
        "pb_ratio": round(safe_div(market_cap, equity), 2),
        "ev_ebitda": round(safe_div(ev, ebitda), 2),
        "dividend_yield_pct": round(safe_div(dividend_per_share * 100.0, price), 2),
        "promoter_holding_pct": round(float(data.get("promoter_holding_pct", 0.0)), 2),
        "promoter_pledge_pct": round(float(data.get("promoter_pledge_pct", 0.0)), 2),
        "institutional_holding_pct": round(float(data.get("institutional_holding_pct", 0.0)), 2),
    }
