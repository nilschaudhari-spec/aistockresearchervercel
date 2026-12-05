"""Trade journal performance analytics."""

from app.models.journal import TradeJournalEntry


def analyze_journal_performance(entries: list[TradeJournalEntry]) -> dict:
    if not entries:
        return {"total_entries": 0, "win_rate_pct": 0.0, "net_pnl": 0.0, "avg_pnl": 0.0, "by_setup": {}}
    pnls = [e.pnl for e in entries]
    wins = [p for p in pnls if p > 0]
    by_setup: dict[str, dict] = {}
    for e in entries:
        bucket = by_setup.setdefault(e.setup_tag, {"count": 0, "pnl": 0.0, "wins": 0})
        bucket["count"] += 1
        bucket["pnl"] = round(bucket["pnl"] + e.pnl, 2)
        if e.pnl > 0:
            bucket["wins"] += 1

    return {
        "total_entries": len(entries),
        "win_rate_pct": round(len(wins) / len(entries) * 100.0, 2),
        "net_pnl": round(sum(pnls), 2),
        "avg_pnl": round(sum(pnls) / len(entries), 2),
        "by_setup": by_setup,
    }
