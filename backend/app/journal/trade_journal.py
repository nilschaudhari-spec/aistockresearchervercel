"""Trade journal CRUD and analytics wrapper."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.journal.behavioral_analysis import analyze_behavioral_patterns
from app.journal.performance_analysis import analyze_journal_performance
from app.models.journal import TradeJournalEntry


async def create_journal_entry(
    db: AsyncSession,
    user_id: str,
    canonical_symbol: str,
    side: str,
    entry_price: float,
    exit_price: float | None,
    quantity: int,
    setup_tag: str = "breakout",
    emotion_tag: str = "disciplined",
    notes: str = "",
) -> TradeJournalEntry:
    pnl = 0.0
    if exit_price is not None:
        mult = 1.0 if side.upper() in ("BUY", "LONG", "LONG_EXIT") else -1.0
        pnl = round((exit_price - entry_price) * quantity * mult, 2)
    entry = TradeJournalEntry(
        user_id=user_id,
        canonical_symbol=canonical_symbol.upper(),
        side=side.upper(),
        entry_price=entry_price,
        exit_price=exit_price,
        quantity=quantity,
        pnl=pnl,
        setup_tag=setup_tag,
        emotion_tag=emotion_tag,
        notes=notes,
    )
    db.add(entry)
    await db.commit()
    await db.refresh(entry)
    return entry


async def get_journal_summary(db: AsyncSession, user_id: str) -> dict:
    entries = list(
        (
            await db.execute(
                select(TradeJournalEntry)
                .where(TradeJournalEntry.user_id == user_id)
                .order_by(TradeJournalEntry.created_at.desc())
            )
        )
        .scalars()
        .all()
    )
    return {
        "entries": entries,
        "performance": analyze_journal_performance(entries),
        "behavioral": analyze_behavioral_patterns(entries),
    }
