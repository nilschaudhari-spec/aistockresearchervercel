"""Portfolio and watchlist service."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.market_data.historical import load_candles
from app.models.portfolio import Portfolio, PortfolioHolding, PortfolioTransaction, Watchlist
from app.portfolio.portfolio_engine import analyze_portfolio_snapshot
from app.schemas.portfolio import HoldingInput, PortfolioCreate, WatchlistCreate
from app.services.instrument_service import ensure_default_instruments, get_instrument_by_symbol
from app.utils.date_time import now_utc


async def create_user_portfolio(db: AsyncSession, user_id: str, payload: PortfolioCreate) -> Portfolio:
    p = Portfolio(user_id=user_id, name=payload.name, cash_balance=payload.cash_balance)
    db.add(p)
    await db.commit()
    await db.refresh(p)
    return p


async def list_user_portfolios(db: AsyncSession, user_id: str) -> list[Portfolio]:
    rows = (
        await db.execute(select(Portfolio).where(Portfolio.user_id == user_id))
    ).scalars().all()
    return list(rows)


async def add_holding_to_portfolio(
    db: AsyncSession, user_id: str, portfolio_id: str, payload: HoldingInput
) -> dict:
    portfolio = (
        await db.execute(
            select(Portfolio).where(Portfolio.id == portfolio_id, Portfolio.user_id == user_id)
        )
    ).scalar_one_or_none()
    if portfolio is None:
        raise NotFoundError("Portfolio not found")

    existing = (
        await db.execute(
            select(PortfolioHolding).where(
                PortfolioHolding.portfolio_id == portfolio_id,
                PortfolioHolding.canonical_symbol == payload.canonical_symbol.upper(),
            )
        )
    ).scalar_one_or_none()

    if existing:
        total_qty = existing.quantity + payload.quantity
        existing.average_price = round(
            ((existing.quantity * existing.average_price) + (payload.quantity * payload.average_price))
            / total_qty,
            4,
        )
        existing.quantity = total_qty
    else:
        db.add(
            PortfolioHolding(
                portfolio_id=portfolio_id,
                canonical_symbol=payload.canonical_symbol.upper(),
                quantity=payload.quantity,
                average_price=payload.average_price,
                sector=payload.sector,
            )
        )

    db.add(
        PortfolioTransaction(
            portfolio_id=portfolio_id,
            canonical_symbol=payload.canonical_symbol.upper(),
            side="BUY",
            quantity=payload.quantity,
            price=payload.average_price,
            executed_at=now_utc(),
        )
    )
    await db.commit()
    return await get_portfolio_analysis(db, user_id, portfolio_id)


async def get_portfolio_analysis(db: AsyncSession, user_id: str, portfolio_id: str) -> dict:
    portfolio = (
        await db.execute(
            select(Portfolio).where(Portfolio.id == portfolio_id, Portfolio.user_id == user_id)
        )
    ).scalar_one_or_none()
    if portfolio is None:
        raise NotFoundError("Portfolio not found")

    holdings = (
        await db.execute(select(PortfolioHolding).where(PortfolioHolding.portfolio_id == portfolio_id))
    ).scalars().all()

    await ensure_default_instruments(db)
    latest_prices: dict[str, float] = {}
    h_dicts = []
    for h in holdings:
        try:
            inst = await get_instrument_by_symbol(db, h.canonical_symbol)
            bars = await load_candles(db, inst, "1D", limit=1)
            if bars:
                latest_prices[h.canonical_symbol] = bars[-1].close
        except NotFoundError:
            pass
        h_dicts.append(
            {
                "canonical_symbol": h.canonical_symbol,
                "quantity": h.quantity,
                "average_price": h.average_price,
                "sector": h.sector,
            }
        )

    snapshot = analyze_portfolio_snapshot(h_dicts, latest_prices, portfolio.cash_balance)
    return {"id": portfolio.id, "name": portfolio.name, **snapshot}


async def create_watchlist(db: AsyncSession, user_id: str, payload: WatchlistCreate) -> Watchlist:
    wl = Watchlist(user_id=user_id, name=payload.name, symbols=[s.upper() for s in payload.symbols])
    db.add(wl)
    await db.commit()
    await db.refresh(wl)
    return wl


async def list_watchlists(db: AsyncSession, user_id: str) -> list[Watchlist]:
    return list(
        (await db.execute(select(Watchlist).where(Watchlist.user_id == user_id))).scalars().all()
    )
