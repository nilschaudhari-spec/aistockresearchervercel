# Data Architecture

## 1. Market Data Abstraction (`app/market_data/`)
- **Base Contract (`MarketDataProvider`)**: Defines async methods for `health_check()`, `get_instruments()`, `get_historical_candles()`, `get_live_quote()`, `get_option_chain()`, and `get_fundamentals()`.
- **Provider Registry**: Tracks configured vs unconfigured providers (`licensed_indian_market`, `zerodha`, `angelone`, `upstox`, `fyers`, `dhan`, plus extensible templates). Never fabricates live connectivity when credentials are absent.
- **Normalization & Validation**:
  - Canonical symbol format (`EXCHANGE:SYMBOL`, e.g., `NSE:RELIANCE`, `BSE:500325`, `MCX:GOLDM`).
  - OHLC invariant checks (`high >= max(open, close)`, `low <= min(open, close)`, `volume >= 0`, monotonic UTC/IST timestamps, duplicate/gap detection, outlier flagging).
  - Explicit `DataFreshness` metadata (`provider`, `timestamp`, `is_delayed`, `delay_seconds`, `quality_score`). Delayed data is never labeled live.

## 2. Persistence & Time-Series Storage
- **Relational + Time-Series**: PostgreSQL 16 (with TimescaleDB hypertable migration hooks for `candles` and `market_snapshots`), SQLAlchemy 2.x async ORM, and Alembic migrations.
- **Idempotent Ingestion**: Unique constraints on `(instrument_id, timeframe, timestamp)` prevent duplicate candles.
- **Caching**: Redis (with deterministic in-memory TTL fallback in test/dev environments without Redis) for quotes, indicator caches, and rate limiting.
