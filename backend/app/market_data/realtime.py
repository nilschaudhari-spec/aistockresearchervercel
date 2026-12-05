"""Quote snapshot retrieval with explicit freshness and live market refresh."""

from datetime import datetime, timezone
import json

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.market_data.base import DataFreshness, QuoteSnapshot
from app.market_data.cache import market_cache
from app.market_data.historical import load_candles
from app.market_data.providers.yahoo_finance import YahooFinanceProvider
from app.market_data.registry import get_provider_registry
from app.models.instrument import Instrument


def _extract_bse_scrip_id(instrument: Instrument) -> str | None:
    try:
        meta = json.loads(instrument.metadata_json or "{}")
        val = meta.get("bse_scrip_id")
        return str(val) if val else None
    except Exception:
        return None


async def get_quote_with_freshness(
    db: AsyncSession,
    instrument: Instrument,
    provider_name: str | None = None,
    force_refresh: bool = False,
) -> QuoteSnapshot | None:
    """Return live quote from configured/public provider or latest stored real candle."""
    cache_key = f"quote:{instrument.canonical_symbol}"
    if not force_refresh:
        cached = await market_cache.get(cache_key)
        if cached:
            return QuoteSnapshot(**cached)

    settings = get_settings()
    registry = get_provider_registry()
    target_provider = provider_name or (
        settings.market_data_default_provider
        if settings.live_public_feed_enabled and settings.app_env != "test"
        else None
    )

    if target_provider:
        provider = registry.get(target_provider)
        if provider and provider.is_configured():
            try:
                if isinstance(provider, YahooFinanceProvider):
                    quote = await provider.get_quote(
                        instrument.canonical_symbol,
                        bse_scrip_id=_extract_bse_scrip_id(instrument),
                    )
                else:
                    quote = await provider.get_quote(instrument.canonical_symbol)
                await market_cache.set(cache_key, quote.model_dump(mode="json"), ttl_seconds=15)
                return quote
            except Exception:
                pass

    bars = await load_candles(db, instrument, timeframe="1D", limit=2)
    if not bars:
        return None

    latest = bars[-1]
    prev_close = bars[-2].close if len(bars) >= 2 else latest.open
    change = round(latest.close - prev_close, 4)
    change_pct = round((change / prev_close) * 100.0, 2) if prev_close else 0.0
    now = datetime.now(timezone.utc)
    delay = max(0, int((now - latest.timestamp).total_seconds()))

    snapshot = QuoteSnapshot(
        canonical_symbol=instrument.canonical_symbol,
        last_price=latest.close,
        prev_close=prev_close,
        change=change,
        change_pct=change_pct,
        volume=latest.volume,
        freshness=DataFreshness(
            provider=latest.provider,
            timestamp=latest.timestamp,
            is_delayed=True,
            delay_seconds=delay,
            quality_score=100.0,
            status="historical" if delay > 900 else "delayed",
            last_successful_update=latest.timestamp,
        ),
    )
    await market_cache.set(cache_key, snapshot.model_dump(mode="json"), ttl_seconds=15)
    return snapshot
