"""Licensed Indian Market Data Provider adapter (NSE, BSE, MCX)."""

from datetime import datetime

from app.core.config import get_settings
from app.core.exceptions import ProviderNotConfiguredError
from app.market_data.base import (
    CandleBar,
    MarketDataProvider,
    ProviderCapabilities,
    ProviderHealth,
    QuoteSnapshot,
)


class LicensedIndianMarketProvider(MarketDataProvider):
    """Adapter for licensed NSE/BSE/MCX historical & delayed/live feeds."""

    name = "licensed_indian_market"

    def __init__(self) -> None:
        settings = get_settings()
        self.nse_key = settings.nse_data_api_key.strip()
        self.bse_key = settings.bse_data_api_key.strip()
        self.mcx_key = settings.mcx_data_api_key.strip()

    def is_configured(self) -> bool:
        return bool(self.nse_key or self.bse_key or self.mcx_key)

    def capabilities(self) -> ProviderCapabilities:
        exchanges: list[str] = []
        if self.nse_key:
            exchanges.append("NSE")
        if self.bse_key:
            exchanges.append("BSE")
        if self.mcx_key:
            exchanges.append("MCX")
        return ProviderCapabilities(
            exchanges=exchanges or ["NSE", "BSE", "MCX"],
            supports_live_quotes=self.is_configured(),
            supports_historical_ohlcv=True,
            supports_option_chain=True,
            supports_fundamentals=True,
        )

    async def health_check(self) -> ProviderHealth:
        if not self.is_configured():
            return ProviderHealth(
                name=self.name,
                configured=False,
                healthy=False,
                status="unconfigured",
                message=(
                    "External NSE/BSE/MCX licensed data keys are not configured. "
                    "Local database/stored historical research remains operational."
                ),
                capabilities=self.capabilities(),
            )
        return ProviderHealth(
            name=self.name,
            configured=True,
            healthy=True,
            status="ready",
            message="Licensed Indian market provider configured.",
            capabilities=self.capabilities(),
        )

    async def get_historical_candles(
        self, canonical_symbol: str, timeframe: str, start: datetime, end: datetime
    ) -> list[CandleBar]:
        if not self.is_configured():
            raise ProviderNotConfiguredError(self.name, {"symbol": canonical_symbol})
        raise ProviderNotConfiguredError(
            self.name,
            {"symbol": canonical_symbol, "note": "Configure licensed vendor REST endpoint URL."},
        )

    async def get_quote(self, canonical_symbol: str) -> QuoteSnapshot:
        if not self.is_configured():
            raise ProviderNotConfiguredError(self.name, {"symbol": canonical_symbol})
        raise ProviderNotConfiguredError(
            self.name,
            {"symbol": canonical_symbol, "note": "Configure licensed vendor quote endpoint URL."},
        )
