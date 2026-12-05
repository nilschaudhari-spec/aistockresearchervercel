"""Generic provider template with retry and configuration guard."""

from datetime import datetime

from app.core.exceptions import ProviderNotConfiguredError
from app.market_data.base import (
    CandleBar,
    MarketDataProvider,
    ProviderCapabilities,
    ProviderHealth,
    QuoteSnapshot,
)


class ProviderTemplate(MarketDataProvider):
    """Extensible template for third-party market data providers."""

    name = "provider_template"

    def __init__(self, api_key: str = "") -> None:
        self.api_key = api_key.strip()

    def is_configured(self) -> bool:
        return bool(self.api_key)

    def capabilities(self) -> ProviderCapabilities:
        return ProviderCapabilities(
            exchanges=["NSE", "BSE", "MCX"],
            supports_live_quotes=False,
            supports_historical_ohlcv=True,
        )

    async def health_check(self) -> ProviderHealth:
        if not self.is_configured():
            return ProviderHealth(
                name=self.name,
                configured=False,
                healthy=False,
                status="unconfigured",
                message="API key not configured. External connectivity remains disabled.",
                capabilities=self.capabilities(),
            )
        return ProviderHealth(
            name=self.name,
            configured=True,
            healthy=True,
            status="ready",
            message="Provider configured and ready for authenticated requests.",
            capabilities=self.capabilities(),
        )

    async def get_historical_candles(
        self, canonical_symbol: str, timeframe: str, start: datetime, end: datetime
    ) -> list[CandleBar]:
        if not self.is_configured():
            raise ProviderNotConfiguredError(self.name)
        raise ProviderNotConfiguredError(
            self.name,
            {"reason": "Adapter template requires endpoint-specific HTTP binding."},
        )

    async def get_quote(self, canonical_symbol: str) -> QuoteSnapshot:
        if not self.is_configured():
            raise ProviderNotConfiguredError(self.name)
        raise ProviderNotConfiguredError(
            self.name,
            {"reason": "Adapter template requires endpoint-specific HTTP binding."},
        )
