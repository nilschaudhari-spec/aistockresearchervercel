"""Portfolio and Watchlist API routes."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.reports.portfolio_report import build_portfolio_report
from app.api.deps import require_permission
from app.database.session import get_db
from app.models.user import User
from app.schemas.portfolio import (
    HoldingInput,
    PortfolioCreate,
    PortfolioOut,
    WatchlistCreate,
    WatchlistOut,
)
from app.services.portfolio_service import (
    add_holding_to_portfolio,
    create_user_portfolio,
    create_watchlist,
    get_portfolio_analysis,
    list_user_portfolios,
    list_watchlists,
)

router = APIRouter(prefix="/portfolio", tags=["Portfolio"])
watchlists_router = APIRouter(prefix="/watchlists", tags=["Watchlists"])


@router.post("", response_model=PortfolioOut, status_code=status.HTTP_201_CREATED)
async def create_portfolio(
    payload: PortfolioCreate,
    current_user: User = Depends(require_permission("portfolio:write")),
    db: AsyncSession = Depends(get_db),
) -> object:
    return await create_user_portfolio(db, current_user.id, payload)


@router.get("", response_model=list[PortfolioOut])
async def list_portfolios(
    current_user: User = Depends(require_permission("portfolio:read")),
    db: AsyncSession = Depends(get_db),
) -> list:
    return await list_user_portfolios(db, current_user.id)


@router.post("/{portfolio_id}/holdings")
async def add_holding(
    portfolio_id: str,
    payload: HoldingInput,
    current_user: User = Depends(require_permission("portfolio:write")),
    db: AsyncSession = Depends(get_db),
) -> dict:
    return await add_holding_to_portfolio(db, current_user.id, portfolio_id, payload)


@router.get("/{portfolio_id}/analysis")
async def portfolio_analysis(
    portfolio_id: str,
    current_user: User = Depends(require_permission("portfolio:read")),
    db: AsyncSession = Depends(get_db),
) -> dict:
    return await get_portfolio_analysis(db, current_user.id, portfolio_id)


@router.get("/{portfolio_id}/report")
async def portfolio_report(
    portfolio_id: str,
    current_user: User = Depends(require_permission("portfolio:read")),
    db: AsyncSession = Depends(get_db),
) -> dict:
    analysis = await get_portfolio_analysis(db, current_user.id, portfolio_id)
    return build_portfolio_report(analysis)


@watchlists_router.post("", response_model=WatchlistOut, status_code=status.HTTP_201_CREATED)
async def create_user_watchlist(
    payload: WatchlistCreate,
    current_user: User = Depends(require_permission("market:read")),
    db: AsyncSession = Depends(get_db),
) -> object:
    return await create_watchlist(db, current_user.id, payload)


@watchlists_router.get("", response_model=list[WatchlistOut])
async def get_user_watchlists(
    current_user: User = Depends(require_permission("market:read")),
    db: AsyncSession = Depends(get_db),
) -> list:
    return await list_watchlists(db, current_user.id)
