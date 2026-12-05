"""Financial news event classification."""

EVENT_RULES: list[tuple[str, tuple[str, ...]]] = [
    ("earnings", ("q1", "q2", "q3", "q4", "results", "ebitda", "net profit", "revenue", "eps")),
    ("regulatory", ("sebi", "rbi", "penalty", "compliance", "inspection", "circular")),
    ("corporate_action", ("dividend", "bonus", "split", "buyback", "merger", "demerger")),
    ("macro", ("gdp", "cpi", "inflation", "interest rate", "repo", "currency", "fed", "crude")),
    ("order_or_capex", ("order win", "contract", "capex", "expansion", "plant")),
]


def classify_event(text: str) -> str:
    lower = text.lower()
    for event_type, keywords in EVENT_RULES:
        if any(k in lower for k in keywords):
            return event_type
    return "general"
