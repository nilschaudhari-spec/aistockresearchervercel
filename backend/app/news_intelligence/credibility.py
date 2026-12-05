"""Source credibility scoring."""

SOURCE_CREDIBILITY: dict[str, float] = {
    "nse": 0.98,
    "bse": 0.98,
    "sebi": 0.99,
    "rbi": 0.99,
    "mcx": 0.96,
    "reuters": 0.92,
    "bloomberg": 0.92,
    "economic times": 0.85,
    "mint": 0.85,
    "business standard": 0.85,
    "moneycontrol": 0.78,
}


def score_source_credibility(source: str) -> float:
    lower = source.lower()
    for key, val in SOURCE_CREDIBILITY.items():
        if key in lower:
            return val
    return 0.60
