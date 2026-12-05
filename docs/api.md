# REST, WebSocket & Monitoring API Reference

Base URL: `/api/v1` (plus `/health`, `/metrics`, and `/ws/market`).

- **Auth**: `POST /auth/register`, `POST /auth/login`, `POST /auth/refresh`, `POST /auth/logout`, `GET /auth/me`
- **Users & Settings**: `GET/PATCH /users/me/preferences`, `GET /users`, `PATCH /users/{id}/role`, `GET /settings`
- **Instruments & Market Data**: `GET/POST /instruments`, `GET /instruments/{symbol}`, `GET /market-data/providers/health`, `POST /market-data/candles/ingest`, `GET /market-data/candles/{symbol}`, `GET /market-data/quote/{symbol}`, `GET /market-data/regime`
- **Technical & Patterns**: `GET /technical-analysis/{symbol}`, `GET /patterns/{symbol}`
- **Scanner**: `GET /scanner/profiles`, `POST /scanner/run`, `POST /scanner/export/csv`, `GET/POST /scanner/saved`
- **News & Fundamentals**: `POST /news/ingest`, `GET /news`, `POST /fundamentals/analyze`, `GET /fundamentals/{symbol}`
- **Portfolio & Watchlists**: `GET/POST /portfolio`, `POST /portfolio/{id}/holdings`, `GET /portfolio/{id}/analysis`, `GET /portfolio/{id}/report`, `GET/POST /watchlists`
- **Risk & Derivatives**: `POST /risk/evaluate-trade`, `POST /risk/derivatives/greeks`, `POST /risk/derivatives/option-chain`, `POST /risk/derivatives/futures`, `POST /risk/derivatives/iv`, `POST /risk/derivatives/payoff`
- **Backtesting & Strategies**: `GET/POST /strategies`, `POST /backtesting/run`, `GET /backtesting/history`
- **Paper Trading & Journal**: `GET /paper-trading/account`, `POST /paper-trading/orders`, `GET/POST /trade-journal`
- **AI Research & Agents**: `POST /research/run`, `POST /research/workflows/{workflow_id}/approve`, `GET /research/market-summary`, `GET /research/reports`, `GET /research/reports/{id}`, `GET /agents`, `GET /agents/workflows`, `GET /agents/workflows/{id}/logs`
- **Alerts, Notifications & Admin**: `GET/POST /alerts`, `POST /alerts/evaluate-sample`, `GET /notifications`, `GET /notifications/channels/status`, `PATCH /notifications/{id}/read`, `GET /admin/overview`, `GET /admin/audit-logs`, `POST /admin/seed-sample-market-data`
