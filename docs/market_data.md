# Market Data Infrastructure

- **Exchanges**: `NSE`, `BSE`, `MCX` normalized as `EXCHANGE:SYMBOL`.
- **Adapters (`app/market_data/providers/`)**: `LicensedIndianMarketProvider` and `BrokerProviderAdapter` (`zerodha`, `angelone`, `upstox`, `fyers`, `dhan`), plus `ProviderTemplate`.
- **Honesty & Freshness**: Unconfigured adapters report `status: "unconfigured"` and raise `ProviderNotConfiguredError` on live fetch attempts. Stored historical data is explicitly marked `is_delayed: true` and never labeled live.
- **Validation**: `validate_candles()` checks duplicates, monotonic timestamps, gaps, OHLC bounds, non-negative volume, price outliers, and staleness.
