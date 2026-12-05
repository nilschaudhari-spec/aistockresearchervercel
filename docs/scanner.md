# Market Scanner (`app/scanner/`)

- **Built-in Profiles**: `intraday_momentum`, `swing_bullish`, `positional_breakout`, `long_term_leaders`, `futures_active`, `options_active`, `mcx_commodity_trend`.
- **Filters**: Exchange, instrument type, sector, price, volume, relative volume, RSI bounds, trend, Supertrend direction, ADX, technical score, pattern/breakout presence, and keyword search.
- **Features**: Multi-column ranking, pagination, saved user profiles, and CSV export (`POST /scanner/export/csv`).
