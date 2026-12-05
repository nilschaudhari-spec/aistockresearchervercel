"""Instrument master management and NSE/BSE/MCX default catalog seeding."""

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.market_data.normalization import normalize_canonical_symbol
from app.models.instrument import Instrument
from app.schemas.instrument import InstrumentCreate

DEFAULT_INDIAN_INSTRUMENTS: list[dict] = [
    # NSE Cash Equity
    {"exchange": "NSE", "symbol": "RELIANCE", "name": "Reliance Industries Ltd", "isin": "INE002A01018", "instrument_type": "EQ", "segment": "CASH", "sector": "Energy"},
    {"exchange": "NSE", "symbol": "TCS", "name": "Tata Consultancy Services Ltd", "isin": "INE467B01029", "instrument_type": "EQ", "segment": "CASH", "sector": "IT"},
    {"exchange": "NSE", "symbol": "HDFCBANK", "name": "HDFC Bank Ltd", "isin": "INE040A01034", "instrument_type": "EQ", "segment": "CASH", "sector": "Banking"},
    {"exchange": "NSE", "symbol": "INFY", "name": "Infosys Ltd", "isin": "INE009A01021", "instrument_type": "EQ", "segment": "CASH", "sector": "IT"},
    {"exchange": "NSE", "symbol": "ICICIBANK", "name": "ICICI Bank Ltd", "isin": "INE090A01021", "instrument_type": "EQ", "segment": "CASH", "sector": "Banking"},
    {"exchange": "NSE", "symbol": "SBIN", "name": "State Bank of India", "isin": "INE062A01020", "instrument_type": "EQ", "segment": "CASH", "sector": "Banking"},
    {"exchange": "NSE", "symbol": "BHARTIARTL", "name": "Bharti Airtel Ltd", "isin": "INE397D01024", "instrument_type": "EQ", "segment": "CASH", "sector": "Telecom"},
    {"exchange": "NSE", "symbol": "LT", "name": "Larsen & Toubro Ltd", "isin": "INE018A01030", "instrument_type": "EQ", "segment": "CASH", "sector": "Infrastructure"},
    # NSE Indices & Derivatives
    {"exchange": "NSE", "symbol": "NIFTY50", "name": "Nifty 50 Index", "instrument_type": "INDEX", "segment": "INDEX", "sector": "Broad Market"},
    {"exchange": "NSE", "symbol": "BANKNIFTY", "name": "Nifty Bank Index", "instrument_type": "INDEX", "segment": "INDEX", "sector": "Banking"},
    {"exchange": "NSE", "symbol": "NIFTY_FUT", "name": "Nifty 50 Near Month Futures", "instrument_type": "FUT", "segment": "FNO", "sector": "Broad Market", "lot_size": 75, "underlying_symbol": "NIFTY50"},
    {"exchange": "NSE", "symbol": "NIFTY_24500_CE", "name": "Nifty 24500 Call Option", "instrument_type": "OPT", "segment": "FNO", "sector": "Broad Market", "lot_size": 75, "underlying_symbol": "NIFTY50", "strike_price": 24500.0, "option_type": "CE"},
    # BSE Equity & Index
    {"exchange": "BSE", "symbol": "SENSEX", "name": "S&P BSE Sensex", "instrument_type": "INDEX", "segment": "INDEX", "sector": "Broad Market"},
    {"exchange": "BSE", "symbol": "500325", "name": "Reliance Industries Ltd (BSE)", "isin": "INE002A01018", "instrument_type": "EQ", "segment": "CASH", "sector": "Energy"},
    {"exchange": "BSE", "symbol": "532540", "name": "Tata Consultancy Services Ltd (BSE)", "isin": "INE467B01029", "instrument_type": "EQ", "segment": "CASH", "sector": "IT"},
    # MCX Commodities
    {"exchange": "MCX", "symbol": "GOLD", "name": "MCX Gold Futures", "instrument_type": "COMMODITY_FUT", "segment": "COMMODITY", "sector": "Precious Metals", "lot_size": 100, "tick_size": 1.0},
    {"exchange": "MCX", "symbol": "SILVER", "name": "MCX Silver Futures", "instrument_type": "COMMODITY_FUT", "segment": "COMMODITY", "sector": "Precious Metals", "lot_size": 30, "tick_size": 1.0},
    {"exchange": "MCX", "symbol": "CRUDEOIL", "name": "MCX Crude Oil Futures", "instrument_type": "COMMODITY_FUT", "segment": "COMMODITY", "sector": "Energy", "lot_size": 100, "tick_size": 1.0},
    {"exchange": "MCX", "symbol": "NATURALGAS", "name": "MCX Natural Gas Futures", "instrument_type": "COMMODITY_FUT", "segment": "COMMODITY", "sector": "Energy", "lot_size": 1250, "tick_size": 0.1},
    {"exchange": "MCX", "symbol": "GOLD_OPT", "name": "MCX Gold Commodity Option", "instrument_type": "COMMODITY_OPT", "segment": "COMMODITY", "sector": "Precious Metals", "lot_size": 100, "tick_size": 0.5, "underlying_symbol": "GOLD", "option_type": "CE"},
]


async def ensure_default_instruments(db: AsyncSession) -> int:
    """Idempotently seed core NSE, BSE, and MCX instrument master entries."""
    existing = set(
        (await db.execute(select(Instrument.canonical_symbol))).scalars().all()
    )
    created = 0
    for item in DEFAULT_INDIAN_INSTRUMENTS:
        canon = normalize_canonical_symbol(item["symbol"], item["exchange"])
        if canon in existing:
            continue
        db.add(Instrument(canonical_symbol=canon, **item))
        existing.add(canon)
        created += 1
    if created:
        await db.commit()
    return created


async def create_instrument(db: AsyncSession, payload: InstrumentCreate) -> Instrument:
    canon = normalize_canonical_symbol(payload.symbol, payload.exchange)
    existing = (
        await db.execute(select(Instrument).where(Instrument.canonical_symbol == canon))
    ).scalar_one_or_none()
    if existing:
        return existing
    inst = Instrument(canonical_symbol=canon, **payload.model_dump())
    db.add(inst)
    await db.commit()
    await db.refresh(inst)
    return inst


async def get_instrument_by_symbol(db: AsyncSession, symbol: str) -> Instrument:
    canon = normalize_canonical_symbol(symbol)
    inst = (
        await db.execute(select(Instrument).where(Instrument.canonical_symbol == canon))
    ).scalar_one_or_none()
    if inst is None:
        raise NotFoundError(f"Instrument '{canon}' not found")
    return inst


async def search_instruments(
    db: AsyncSession,
    query: str = "",
    exchange: str | None = None,
    instrument_type: str | None = None,
    sector: str | None = None,
    offset: int = 0,
    limit: int = 50,
) -> list[Instrument]:
    await ensure_default_instruments(db)
    stmt = select(Instrument).where(Instrument.is_active.is_(True))
    if exchange:
        stmt = stmt.where(Instrument.exchange == exchange.upper())
    if instrument_type:
        stmt = stmt.where(Instrument.instrument_type == instrument_type.upper())
    if sector:
        stmt = stmt.where(Instrument.sector == sector)
    if query:
        q = f"%{query.strip()}%"
        stmt = stmt.where(
            or_(
                Instrument.symbol.ilike(q),
                Instrument.name.ilike(q),
                Instrument.canonical_symbol.ilike(q),
            )
        )
    stmt = stmt.order_by(Instrument.canonical_symbol.asc()).offset(offset).limit(limit)
    return list((await db.execute(stmt)).scalars().all())
