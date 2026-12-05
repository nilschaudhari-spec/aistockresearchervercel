"""Market data service orchestrating live public feeds, ingestion, caching, and freshness."""

from datetime import datetime, timedelta, timezone
import json

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.market_data.base import CandleBar, DataFreshness, ProviderHealth, QuoteSnapshot
from app.market_data.cache import market_cache
from app.market_data.historical import ingest_candles, load_candles
from app.market_data.providers.yahoo_finance import YahooFinanceProvider
from app.market_data.realtime import get_quote_with_freshness
from app.market_data.registry import get_provider_registry
from app.market_data.validation import DataQualityReport, validate_candles
from app.models.candle import Candle
from app.models.instrument import Instrument
from app.services.instrument_service import ensure_default_instruments, get_instrument_by_symbol

DEFAULT_TRACKED_SYMBOLS: list[str] = [
    "NSE:NIFTY50",
    "NSE:BANKNIFTY",
    "BSE:SENSEX",
    "NSE:RELIANCE",
    "NSE:TCS",
    "NSE:HDFCBANK",
    "NSE:INFY",
    "NSE:ICICIBANK",
    "NSE:SBIN",
    "NSE:ITC",
    "MCX:GOLD",
    "MCX:SILVER",
    "MCX:CRUDEOIL",
]


def _extract_bse_scrip_id(instrument: Instrument) -> str | None:
    try:
        meta = json.loads(instrument.metadata_json or "{}")
        val = meta.get("bse_scrip_id")
        return str(val) if val else None
    except Exception:
        return None


async def get_providers_health() -> list[ProviderHealth]:
    registry = get_provider_registry()
    return await registry.health_summary()


async def ingest_symbol_candles(
    db: AsyncSession,
    canonical_symbol: str,
    timeframe: str,
    bars: list[CandleBar],
) -> tuple[int, DataQualityReport]:
    await ensure_default_instruments(db)
    inst = await get_instrument_by_symbol(db, canonical_symbol)
    return await ingest_candles(db, inst, timeframe, bars)


async def refresh_symbol_candles_from_live(
    db: AsyncSession,
    canonical_symbol: str,
    timeframe: str = "1D",
    force: bool = False,
) -> int:
    """Fetch real OHLCV candles from YahooFinanceProvider and persist/update DB."""
    settings = get_settings()
    if not (settings.live_public_feed_enabled and settings.app_env != "test"):
        return 0

    provider = YahooFinanceProvider()
    await ensure_default_instruments(db)
    inst = await get_instrument_by_symbol(db, canonical_symbol)

    cache_key = f"candle_sync:{inst.canonical_symbol}:{timeframe}"
    if not force:
        recently_synced = await market_cache.get(cache_key)
        if recently_synced:
            return 0

    try:
        bars = await provider.get_historical_candles(
            inst.canonical_symbol,
            timeframe=timeframe,
            bse_scrip_id=_extract_bse_scrip_id(inst),
        )
        if not bars:
            return 0
        inserted, _ = await ingest_candles(db, inst, timeframe, bars)
        await market_cache.set(cache_key, {"synced": True}, ttl_seconds=60)
        return inserted
    except Exception:
        return 0


async def fetch_symbol_candles(
    db: AsyncSession,
    canonical_symbol: str,
    timeframe: str = "1D",
    limit: int = 250,
) -> tuple[list[CandleBar], DataFreshness, DataQualityReport]:
    await ensure_default_instruments(db)
    inst = await get_instrument_by_symbol(db, canonical_symbol)
    bars = await load_candles(db, inst, timeframe=timeframe, limit=limit)

    settings = get_settings()
    if settings.live_public_feed_enabled and settings.app_env != "test":
        has_only_dummy = bool(bars) and all(b.provider == "local_historical_fixture" for b in bars)
        stale_threshold = timedelta(minutes=2) if timeframe in ("1m", "5m", "15m", "1h", "1H") else timedelta(minutes=15)
        now = datetime.now(timezone.utc)
        is_missing_or_stale = (not bars) or has_only_dummy or ((now - bars[-1].timestamp) > stale_threshold)
        if is_missing_or_stale:
            await refresh_symbol_candles_from_live(db, canonical_symbol, timeframe=timeframe, force=has_only_dummy)
            bars = await load_candles(db, inst, timeframe=timeframe, limit=limit)

    quality = validate_candles(bars)
    now = datetime.now(timezone.utc)
    if bars:
        last_ts = bars[-1].timestamp
        delay = max(0, int((now - last_ts).total_seconds()))
        freshness = DataFreshness(
            provider=bars[-1].provider,
            timestamp=last_ts,
            is_delayed=delay > 120,
            delay_seconds=delay,
            quality_score=quality.quality_score,
            status="live" if delay <= 120 else ("delayed" if delay <= 900 else "historical"),
            last_successful_update=last_ts,
        )
    else:
        freshness = DataFreshness(
            provider="none",
            timestamp=now,
            is_delayed=True,
            delay_seconds=0,
            quality_score=0.0,
            status="unconfigured",
            last_successful_update=now,
        )
    return bars, freshness, quality


async def fetch_symbol_quote(
    db: AsyncSession,
    canonical_symbol: str,
    force_refresh: bool = False,
) -> QuoteSnapshot | None:
    await ensure_default_instruments(db)
    inst = await get_instrument_by_symbol(db, canonical_symbol)
    return await get_quote_with_freshness(db, inst, force_refresh=force_refresh)


async def sync_tracked_live_market_data(
    db: AsyncSession,
    symbols: list[str] | None = None,
    timeframe: str = "1D",
) -> dict[str, int]:
    """Fetch real OHLCV & live quotes for tracked Indian instruments (or DB-tracked ones)."""
    await ensure_default_instruments(db)
    target_symbols = list(symbols or DEFAULT_TRACKED_SYMBOLS)

    # Also refresh any symbol that already has candles stored in DB
    existing_symbols = (
        await db.execute(
            select(Instrument.canonical_symbol)
            .where(Instrument.id.in_(select(Candle.instrument_id).distinct()))
            .limit(40)
        )
    ).scalars().all()
    for s in existing_symbols:
        if s not in target_symbols:
            target_symbols.append(s)

    synced_symbols = 0
    candles_inserted = 0
    for sym in target_symbols:
        try:
            inserted = await refresh_symbol_candles_from_live(db, sym, timeframe=timeframe, force=True)
            candles_inserted += inserted
            await fetch_symbol_quote(db, sym, force_refresh=True)
            synced_symbols += 1
        except Exception:
            continue
    return {"synced_symbols": synced_symbols, "candles_inserted": candles_inserted}


def generate_sample_ohlcv(
    symbol: str,
    days: int = 120,
    start_price: float = 2500.0,
    provider: str = "local_historical_fixture",
) -> list[CandleBar]:
    """Generate deterministic OHLCV dataset ONLY for offline unit/API tests."""
    import math

    base_dt = datetime(2026, 7, 1, 9, 15, tzinfo=timezone.utc)
    bars: list[CandleBar] = []
    price = start_price
    for i in range(days):
        wave = math.sin(i * 0.25) * 18.0 + math.cos(i * 0.11) * 10.0
        drift = 2.1
        open_p = round(price, 2)
        close_p = round(max(10.0, price + drift + wave * 0.35), 2)
        high_p = round(max(open_p, close_p) + abs(wave) * 0.4 + 4.0, 2)
        low_p = round(max(1.0, min(open_p, close_p) - abs(wave) * 0.35 - 3.5), 2)
        vol = round(1_200_000 + (i % 7) * 185_000 + abs(wave) * 25_000, 2)
        bars.append(
            CandleBar(
                timestamp=base_dt + timedelta(days=i),
                open=open_p,
                high=high_p,
                low=low_p,
                close=close_p,
                volume=vol,
                provider=provider,
            )
        )
        price = close_p
    return bars
