"""Market breadth computation (advance-decline ratio and percentage above moving averages)."""


def compute_market_breadth(changes_pct: list[float]) -> dict:
    if not changes_pct:
        return {"advances": 0, "declines": 0, "unchanged": 0, "ad_ratio": 1.0, "advance_pct": 50.0}
    advances = sum(1 for c in changes_pct if c > 0.05)
    declines = sum(1 for c in changes_pct if c < -0.05)
    unchanged = len(changes_pct) - advances - declines
    ad_ratio = round(advances / max(1, declines), 2)
    adv_pct = round(advances / len(changes_pct) * 100.0, 2)
    return {
        "advances": advances,
        "declines": declines,
        "unchanged": unchanged,
        "ad_ratio": ad_ratio,
        "advance_pct": adv_pct,
    }
