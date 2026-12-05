"""Fundamental analysis service with DB persistence."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.fundamentals.financial_analysis import run_fundamental_analysis
from app.models.news import FundamentalRecord
from app.schemas.fundamental import FundamentalInputRequest
from app.services.instrument_service import ensure_default_instruments, get_instrument_by_symbol


async def upsert_and_analyze_fundamentals(
    db: AsyncSession, payload: FundamentalInputRequest
) -> dict:
    await ensure_default_instruments(db)
    inst = await get_instrument_by_symbol(db, payload.canonical_symbol)
    analysis = run_fundamental_analysis(inst.canonical_symbol, payload.metrics, payload.peers)

    record = FundamentalRecord(
        instrument_id=inst.id,
        period_label=payload.period_label,
        metrics={"raw": payload.metrics, "analysis": analysis},
        fundamental_score=analysis["fundamental_score"],
    )
    db.add(record)
    await db.commit()
    return analysis


async def get_latest_fundamentals(db: AsyncSession, canonical_symbol: str) -> dict | None:
    await ensure_default_instruments(db)
    inst = await get_instrument_by_symbol(db, canonical_symbol)
    row = (
        await db.execute(
            select(FundamentalRecord)
            .where(FundamentalRecord.instrument_id == inst.id)
            .order_by(FundamentalRecord.created_at.desc())
            .limit(1)
        )
    ).scalar_one_or_none()
    if row is None:
        return None
    return row.metrics.get("analysis")
