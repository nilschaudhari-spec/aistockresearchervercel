"""Request classification and specialist agent routing."""


def classify_research_request(request_text: str, explicit_type: str | None = None) -> tuple[str, list[str]]:
    if explicit_type:
        rtype = explicit_type
    else:
        lower = request_text.lower()
        if "backtest" in lower:
            rtype = "backtest_validation"
        elif "option" in lower or "future" in lower or "oi" in lower:
            rtype = "derivatives_research"
        elif "portfolio" in lower:
            rtype = "portfolio_review"
        else:
            rtype = "full_research"

    base_agents = [
        "market_regime_agent",
        "technical_agent",
        "pattern_agent",
        "news_agent",
        "fundamental_agent",
        "derivatives_agent",
    ]
    if rtype in ("full_research", "portfolio_review"):
        base_agents.append("portfolio_agent")
    return rtype, base_agents
