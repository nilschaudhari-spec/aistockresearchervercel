"""Instrument master API routes."""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, require_permission
from app.database.session import get_db
from app.models.instrument import Instrument
from app.models.user import User
from app.schemas.instrument import InstrumentCreate, InstrumentOut
from app.services.instrument_service import (
    create_instrument,
    ensure_default_instruments,
    get_instrument_by_symbol,
    search_instruments,
)
from app.services.instrument_sync import sync_all_nse_bse_instruments

router = APIRouter(prefix="/instruments", tags=["Instruments"])


@router.get("/stats")
async def instrument_stats(
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    await ensure_default_instruments(db)
    rows = (
        await db.execute(
            select(Instrument.exchange, func.count(Instrument.id)).group_by(Instrument.exchange)
        )
    ).all()
    by_exchange = {ex: cnt for ex, cnt in rows}
    return {"total": sum(by_exchange.values()), "by_exchange": by_exchange}


@router.post("/sync-nse-bse")
async def sync_nse_bse(
    _: User = Depends(require_permission("scanner:write")),
    db: AsyncSession = Depends(get_db),
) -> dict:
    await ensure_default_instruments(db)
    res = await sync_all_nse_bse_instruments(db)
    stats = await instrument_stats(_, db)
    return {**res, "total_instruments": stats["total"], "by_exchange": stats["by_exchange"]}


@router.get("", response_model=list[InstrumentOut])
async def list_instruments(
    q: str = Query(default=""),
    exchange: str | None = Query(default=None),
    instrument_type: str | None = Query(default=None),
    sector: str | None = Query(default=None),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=5000),
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list:
    return await search_instruments(db, q, exchange, instrument_type, sector, offset, limit)


@router.post("", response_model=InstrumentOut, status_code=status.HTTP_201_CREATED)
async def add_instrument(
    payload: InstrumentCreate,
    _: User = Depends(require_permission("scanner:write")),
    db: AsyncSession = Depends(get_db),
) -> object:
    return await create_instrument(db, payload)


@router.get("/{symbol}", response_model=InstrumentOut)
async def get_instrument(
    symbol: str,
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> object:
    return await get_instrument_by_symbol(db, symbol)
