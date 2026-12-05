"""Live public market data provider using Yahoo Finance NSE/BSE/commodity feeds."""

from __future__ import annotations

from datetime import datetime, timezone
import re
from typing import Any

import httpx

from app.core.config import get_settings
from app.market_data.base import (
    CandleBar,
    DataFreshness,
    MarketDataProvider,
    ProviderCapabilities,
    ProviderHealth,
    QuoteSnapshot,
)

_YAHOO_CHART_URL = "https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json",
}

_INDEX_MAP: dict[str, str] = {
    "NSE:NIFTY50": "^NSEI",
    "NSE:NIFTY": "^NSEI",
    "NSE:BANKNIFTY": "^NSEBANK",
    "BSE:SENSEX": "^BSESN",
    "BSE:500325": "RELIANCE.BO",
    "BSE:532540": "TCS.BO",
    "BSE:500180": "HDFCBANK.BO",
    "BSE:500209": "INFY.BO",
}

# Commodity parity formula: (commodity_futures_usd_price, inr_multiplier_given_usdinr)
# Note: Silver/Gold converted from troy oz (31.1034768 g) to INR/10g and INR/1kg.
_MCX_PARITY_MAP: dict[str, tuple[str, float]] = {
    "MCX:GOLD": ("GC=F", 10.0 / 31.1034768),
    "MCX:SILVER": ("SI=F", 1000.0 / 31.1034768),
    "MCX:CRUDEOIL": ("CL=F", 1.0),
    "MCX:NATURALGAS": ("NG=F", 1.0),
    "MCX:COPPER": ("HG=F", 2.20462262),
}

_TIMEFRAME_MAP: dict[str, tuple[str, str]] = {
    "1m": ("1m", "1d"),
    "5m": ("5m", "5d"),
    "15m": ("15m", "1mo"),
    "1h": ("60m", "1mo"),
    "1H": ("60m", "1mo"),
    "1D": ("1d", "6mo"),
    "1W": ("1wk", "2y"),
    "1M": ("1mo", "5y"),
}


def resolve_yahoo_ticker(canonical_symbol: str, bse_scrip_id: str | None = None) -> tuple[str, float | None, str]:
    """Resolve canonical symbol to (yahoo_ticker, mcx_unit_multiplier_or_none, provider_label)."""
    sym = canonical_symbol.strip().upper()
    if sym in _INDEX_MAP:
        return _INDEX_MAP[sym], None, "yahoo_finance"
    if sym in _MCX_PARITY_MAP:
        ticker, mult = _MCX_PARITY_MAP[sym]
        return ticker, mult, "yahoo_finance_mcx_parity"

    if ":" in sym:
        ex, raw = sym.split(":", 1)
    else:
        ex, raw = "NSE", sym

    if ex == "BSE":
        clean_bse = (bse_scrip_id or raw).strip().upper()
        clean_bse = re.sub(r"[^A-Z0-9&-]", "", clean_bse)
        return f"{clean_bse}.BO", None, "yahoo_finance"

    clean = re.sub(r"[^A-Z0-9&-]", "", raw)
    return f"{clean}.NS", None, "yahoo_finance"


async def _fetch_chart_json(ticker: str, interval: str, range_str: str) -> dict[str, Any]:
    url = _YAHOO_CHART_URL.format(ticker=ticker)
    async with httpx.AsyncClient(headers=_HEADERS, timeout=15.0, follow_redirects=True) as client:
        resp = await client.get(url, params={"interval": interval, "range": range_str})
        resp.raise_for_status()
        data = resp.json()
    results = (data.get("chart") or {}).get("result") or []
    if not results:
        raise ValueError(f"Yahoo Finance returned empty chart data for {ticker}")
    return results[0]


def _extract_bars(
    chart_result: dict[str, Any],
    provider_label: str,
    fx_series: dict[datetime, float] | None = None,
    unit_mult: float | None = None,
    fallback_fx: float = 85.0,
) -> list[CandleBar]:
    timestamps = chart_result.get("timestamp") or []
    quote_list = ((chart_result.get("indicators") or {}).get("quote") or [{}])
    quote = quote_list[0] if quote_list else {}
    opens = quote.get("open") or []
    highs = quote.get("high") or []
    lows = quote.get("low") or []
    closes = quote.get("close") or []
    volumes = quote.get("volume") or []

    bars: list[CandleBar] = []
    for idx, ts_val in enumerate(timestamps):
        if ts_val is None or idx >= len(closes):
            continue
        o = opens[idx] if idx < len(opens) else None
        h = highs[idx] if idx < len(highs) else None
        l = lows[idx] if idx < len(lows) else None
        c = closes[idx]
        if c is None:
            continue
        o = c if o is None else o
        h = max(o, c) if h is None else max(h, o, c)
        l = min(o, c) if l is None else min(l, o, c)
        v = float(volumes[idx]) if idx < len(volumes) and volumes[idx] is not None else 0.0
        dt = datetime.fromtimestamp(int(ts_val), tz=timezone.utc)

        if unit_mult is not None:
            fx = fallback_fx
            if fx_series:
                day_dt = dt.replace(hour=0, minute=0, second=0, microsecond=0)
                if day_dt in fx_series:
                    fx = fx_series[day_dt]
            scale = fx * unit_mult
            o *= scale
            h *= scale
            l *= scale
            c *= scale

        bars.append(
            CandleBar(
                timestamp=dt,
                open=round(float(o), 2),
                high=round(float(h), 2),
                low=round(float(l), 2),
                close=round(float(c), 2),
                volume=max(0.0, round(v, 2)),
                provider=provider_label,
            )
        )
    return bars


class YahooFinanceProvider(MarketDataProvider):
    """Real NSE, BSE & commodity market data provider backed by Yahoo Finance public endpoints."""

    name = "yahoo_finance"

    def is_configured(self) -> bool:
        settings = get_settings()
        return bool(settings.live_public_feed_enabled and settings.app_env != "test")

    def capabilities(self) -> ProviderCapabilities:
        return ProviderCapabilities(
            exchanges=["NSE", "BSE", "MCX"],
            supports_live_quotes=True,
            supports_historical_ohlcv=True,
            supports_option_chain=False,
            supports_fundamentals=False,
            supported_timeframes=["1m", "5m", "15m", "1h", "1D", "1W", "1M"],
            supports_live_orders=False,
        )

    async def health_check(self) -> ProviderHealth:
        configured = self.is_configured()
        if not configured:
            return ProviderHealth(
                name=self.name,
                configured=False,
                healthy=False,
                status="unconfigured",
                message="Disabled in test mode or by LIVE_PUBLIC_FEED_ENABLED=false.",
                capabilities=self.capabilities(),
            )
        return ProviderHealth(
            name=self.name,
            configured=True,
            healthy=True,
            status="ready",
            message="Yahoo Finance public NSE/BSE/commodity feed active (quotes refreshed every 15-30s).",
            capabilities=self.capabilities(),
        )

    async def get_historical_candles(
        self,
        canonical_symbol: str,
        timeframe: str = "1D",
        start: datetime | None = None,
        end: datetime | None = None,
        bse_scrip_id: str | None = None,
    ) -> list[CandleBar]:
        ticker, unit_mult, provider_label = resolve_yahoo_ticker(canonical_symbol, bse_scrip_id)
        interval, range_str = _TIMEFRAME_MAP.get(timeframe, ("1d", "6mo"))
        result = await _fetch_chart_json(ticker, interval, range_str)

        fx_series: dict[datetime, float] | None = None
        fallback_fx = 85.0
        if unit_mult is not None:
            fx_chart = await _fetch_chart_json("USDINR=X", "1d", range_str if interval in ("1d", "1wk", "1mo") else "1mo")
            fx_bars = _extract_bars(fx_chart, "yahoo_finance")
            if fx_bars:
                fallback_fx = fx_bars[-1].close
                fx_series = {b.timestamp.replace(hour=0, minute=0, second=0, microsecond=0): b.close for b in fx_bars}

        bars = _extract_bars(result, provider_label, fx_series=fx_series, unit_mult=unit_mult, fallback_fx=fallback_fx)
        if start:
            bars = [b for b in bars if b.timestamp >= start]
        if end:
            bars = [b for b in bars if b.timestamp <= end]
        return bars

    async def get_quote(
        self,
        canonical_symbol: str,
        bse_scrip_id: str | None = None,
    ) -> QuoteSnapshot:
        ticker, unit_mult, provider_label = resolve_yahoo_ticker(canonical_symbol, bse_scrip_id)
        result = await _fetch_chart_json(ticker, "1m", "1d")
        meta = result.get("meta") or {}

        raw_price = meta.get("regularMarketPrice")
        raw_prev = meta.get("chartPreviousClose") or meta.get("previousClose") or raw_price
        raw_vol = meta.get("regularMarketVolume") or 0.0
        market_ts = meta.get("regularMarketTime")
        ts = (
            datetime.fromtimestamp(int(market_ts), tz=timezone.utc)
            if market_ts
            else datetime.now(timezone.utc)
        )

        if raw_price is None:
            bars = _extract_bars(result, provider_label)
            if not bars:
                raise ValueError(f"No live quote available for {canonical_symbol}")
            raw_price = bars[-1].close
            raw_prev = raw_prev or bars[0].open
            raw_vol = raw_vol or bars[-1].volume

        scale = 1.0
        if unit_mult is not None:
            fx_chart = await _fetch_chart_json("USDINR=X", "1d", "5d")
            fx_price = (fx_chart.get("meta") or {}).get("regularMarketPrice") or 85.0
            scale = float(fx_price) * unit_mult

        last_price = round(float(raw_price) * scale, 2)
        prev_close = round(float(raw_prev) * scale, 2)
        change = round(last_price - prev_close, 2)
        change_pct = round((change / prev_close) * 100.0, 2) if prev_close else 0.0
        now = datetime.now(timezone.utc)
        delay = max(0, int((now - ts).total_seconds()))

        return QuoteSnapshot(
            canonical_symbol=canonical_symbol,
            last_price=last_price,
            prev_close=prev_close,
            change=change,
            change_pct=change_pct,
            volume=float(raw_vol),
            freshness=DataFreshness(
                provider=provider_label,
                timestamp=ts,
                is_delayed=delay > 120,
                delay_seconds=delay,
                quality_score=100.0,
                status="live" if delay <= 120 else "delayed",
                last_successful_update=now,
            ),
        )
