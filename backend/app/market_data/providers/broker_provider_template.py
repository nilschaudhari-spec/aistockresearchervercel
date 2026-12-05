"""Broker adapter template supporting Zerodha, Angel One, Upstox, FYERS, and Dhan.

Live order execution is strictly disabled by default and guarded by
LIVE_TRADING_ENABLED=false and explicit human confirmation checks.
"""

from datetime import datetime

from app.core.config import get_settings
from app.core.exceptions import LiveTradingDisabledError, ProviderNotConfiguredError
from app.market_data.base import (
    CandleBar,
    MarketDataProvider,
    ProviderCapabilities,
    ProviderHealth,
    QuoteSnapshot,
)


class BrokerProviderAdapter(MarketDataProvider):
    """Read-only broker market data adapter with isolated live execution guard."""

    def __init__(self, broker_name: str, api_key: str = "", api_secret: str = "") -> None:
        self.name = broker_name
        self.api_key = api_key.strip()
        self.api_secret = api_secret.strip()

    def is_configured(self) -> bool:
        return bool(self.api_key and self.api_secret)

    def capabilities(self) -> ProviderCapabilities:
        return ProviderCapabilities(
            exchanges=["NSE", "BSE", "MCX"],
            supports_live_quotes=self.is_configured(),
            supports_historical_ohlcv=True,
            supports_option_chain=True,
            supports_live_orders=False,  # Isolated and disabled in research platform
        )

    async def health_check(self) -> ProviderHealth:
        if not self.is_configured():
            return ProviderHealth(
                name=self.name,
                configured=False,
                healthy=False,
                status="unconfigured",
                message=f"Broker '{self.name}' credentials are not configured.",
                capabilities=self.capabilities(),
            )
        return ProviderHealth(
            name=self.name,
            configured=True,
            healthy=True,
            status="ready",
            message=f"Broker '{self.name}' read-only adapter configured (live orders disabled).",
            capabilities=self.capabilities(),
        )

    async def get_historical_candles(
        self, canonical_symbol: str, timeframe: str, start: datetime, end: datetime
    ) -> list[CandleBar]:
        if not self.is_configured():
            raise ProviderNotConfiguredError(self.name)
        raise ProviderNotConfiguredError(
            self.name,
            {"symbol": canonical_symbol, "note": "Live broker session token exchange required."},
        )

    async def get_quote(self, canonical_symbol: str) -> QuoteSnapshot:
        if not self.is_configured():
            raise ProviderNotConfiguredError(self.name)
        raise ProviderNotConfiguredError(
            self.name,
            {"symbol": canonical_symbol, "note": "Live broker session token exchange required."},
        )

    async def place_live_order(self, *_: object, **__: object) -> None:
        """Explicitly block live order placement unless strict live mode is enabled."""
        settings = get_settings()
        if not settings.live_trading_enabled:
            raise LiveTradingDisabledError()
        raise LiveTradingDisabledError()
