"""Provider registry managing licensed, public live, and broker read-only adapters."""

from app.core.config import get_settings
from app.market_data.base import MarketDataProvider, ProviderHealth
from app.market_data.providers import (
    BrokerProviderAdapter,
    LicensedIndianMarketProvider,
    YahooFinanceProvider,
)


class ProviderRegistry:
    """Registry of market data providers without hardcoding provider logic downstream."""

    def __init__(self) -> None:
        settings = get_settings()
        self._providers: dict[str, MarketDataProvider] = {
            "yahoo_finance": YahooFinanceProvider(),
            "licensed_indian_market": LicensedIndianMarketProvider(),
            "zerodha": BrokerProviderAdapter(
                "zerodha", settings.zerodha_api_key, settings.zerodha_api_secret
            ),
            "angelone": BrokerProviderAdapter(
                "angelone", settings.angelone_api_key, settings.angelone_client_code
            ),
            "upstox": BrokerProviderAdapter(
                "upstox", settings.upstox_api_key, settings.upstox_api_secret
            ),
            "fyers": BrokerProviderAdapter(
                "fyers", settings.fyers_app_id, settings.fyers_secret_key
            ),
            "dhan": BrokerProviderAdapter(
                "dhan", settings.dhan_client_id, settings.dhan_access_token
            ),
        }

    def get(self, name: str) -> MarketDataProvider | None:
        return self._providers.get(name)

    def register(self, provider: MarketDataProvider) -> None:
        self._providers[provider.name] = provider

    async def health_summary(self) -> list[ProviderHealth]:
        return [await p.health_check() for p in self._providers.values()]


def get_provider_registry() -> ProviderRegistry:
    return ProviderRegistry()
