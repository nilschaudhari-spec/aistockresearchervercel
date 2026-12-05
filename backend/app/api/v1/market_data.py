"""Market data API routes: provider health, ingestion, OHLCV history, and quotes."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, require_permission
from app.core.exceptions import NotFoundError
from app.database.session import get_db
from app.market_data.base import ProviderHealth, QuoteSnapshot
from app.market_regime.classifier import classify_market_regime
from app.models.user import User
from app.schemas.market_data import (
    CandleIngestRequest,
    CandleIngestResponse,
    HistoricalCandlesResponse,
)
from app.schemas.scanner import ScannerRunRequest
from app.services.market_data_service import (
    fetch_symbol_candles,
    fetch_symbol_quote,
    get_providers_health,
    ingest_symbol_candles,
    refresh_symbol_candles_from_live,
    sync_tracked_live_market_data,
)
from app.services.scanner_service import run_market_scan

router = APIRouter(prefix="/market-data", tags=["Market Data"])


@router.get("/providers/health", response_model=list[ProviderHealth])
async def providers_health(_: User = Depends(get_current_user)) -> list[ProviderHealth]:
    return await get_providers_health()


@router.post("/candles/ingest", response_model=CandleIngestResponse)
async def ingest_candles_endpoint(
    payload: CandleIngestRequest,
    _: User = Depends(require_permission("scanner:write")),
    db: AsyncSession = Depends(get_db),
) -> CandleIngestResponse:
    inserted, quality = await ingest_symbol_candles(
        db, payload.canonical_symbol, payload.timeframe, payload.bars
    )
    return CandleIngestResponse(
        canonical_symbol=payload.canonical_symbol,
        timeframe=payload.timeframe,
        inserted=inserted,
        quality=quality,
    )


@router.get("/candles/{symbol}", response_model=HistoricalCandlesResponse)
async def get_candles_endpoint(
    symbol: str,
    timeframe: str = Query(default="1D"),
    limit: int = Query(default=250, ge=1, le=2000),
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> HistoricalCandlesResponse:
    bars, freshness, quality = await fetch_symbol_candles(db, symbol, timeframe, limit)
    return HistoricalCandlesResponse(
        canonical_symbol=symbol,
        timeframe=timeframe,
        count=len(bars),
        freshness=freshness,
        quality=quality,
        candles=bars,
    )


@router.get("/quote/{symbol}", response_model=QuoteSnapshot)
async def get_quote_endpoint(
    symbol: str,
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> QuoteSnapshot:
    quote = await fetch_symbol_quote(db, symbol)
    if quote is None:
        raise NotFoundError(f"No quote or stored candles available for '{symbol}'")
    return quote


@router.post("/refresh-tracked")
async def refresh_tracked_market_data(
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Trigger immediate live price & historical OHLCV sync for tracked symbols."""
    return await sync_tracked_live_market_data(db)


@router.post("/refresh/{symbol}")
async def refresh_symbol_market_data(
    symbol: str,
    timeframe: str = Query(default="1D"),
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Force immediate live OHLCV & quote refresh for one canonical symbol."""
    inserted = await refresh_symbol_candles_from_live(db, symbol, timeframe=timeframe, force=True)
    quote = await fetch_symbol_quote(db, symbol, force_refresh=True)
    return {
        "canonical_symbol": symbol,
        "timeframe": timeframe,
        "inserted": inserted,
        "quote": quote.model_dump(mode="json") if quote else None,
    }


@router.get("/regime")
async def get_market_regime(
    exchange: str | None = Query(default=None),
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    scan = await run_market_scan(
        db,
        ScannerRunRequest(
            filters={"exchanges": [exchange] if exchange else [], "timeframe": "1D"},
            page=1,
            page_size=100,
        ),
    )
    items = scan.results
    sector_rets: dict[str, list[float]] = {}
    for it in items:
        sector_rets.setdefault(it.sector, []).append(it.change_pct)
    return classify_market_regime(
        index_closes=[it.price for it in items],
        constituent_changes_pct=[it.change_pct for it in items],
        sector_returns=sector_rets,
    )
