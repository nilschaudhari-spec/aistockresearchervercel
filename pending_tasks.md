# Pending Tasks

## Remaining External / Environment-Gated Items
- [ ] Configure licensed NSE / BSE / MCX market data vendor endpoints & keys (`NSE_DATA_API_KEY`, `BSE_DATA_API_KEY`, `MCX_DATA_API_KEY`)
- [ ] Configure optional broker OAuth/session credentials (`ZERODHA_*`, `ANGELONE_*`, `UPSTOX_*`, `FYERS_*`, `DHAN_*`) — live order execution remains disabled by default
- [ ] Configure LLM provider API keys (`OPENAI_API_KEY` / `ANTHROPIC_API_KEY` / `GEMINI_API_KEY`) or local Ollama daemon
- [ ] Configure external News API & notification delivery credentials (`NEWS_API_KEY`, `SMTP_*`, `TELEGRAM_*`, `FCM_SERVER_KEY`)
- [ ] Provision Docker host + TLS certificates to execute live container stack (`docker compose -f docker-compose.prod.yml up -d`), TimescaleDB hypertables, and Celery workers
- [ ] Run Playwright E2E (`npm run test:e2e`) against running dev servers and Android Compose UI instrumentation tests (`connectedDebugAndroidTest`) on a connected emulator/device

## Verified Completed Tasks
- [x] P0–P11: Core backend, auth, DB migrations (`0001_initial`, `0002_timescaledb_hypertables`), market data, 24 indicators, 26+ candlestick & chart/breakout patterns, scanner, news, fundamentals, regime, derivatives (Greeks/IV/OI/futures/payoff), independent risk engine, portfolio, backtesting (corporate actions, rollover, benchmark alpha, walk-forward, Monte Carlo), paper trading & journal
- [x] P12–P13: LangGraph `StateGraph` + `MemorySaver` multi-agent orchestration, human approval workflow, 12 permission-scoped agents, 34-section research reports, market summary & portfolio reports
- [x] P14: Next.js 15 Web App (22 routes, live dashboard quotes/regime, composite stock charts/overlays, interactive CRUD forms, Vitest + Playwright config/spec)
- [x] P15: Kotlin + Jetpack Compose Android App (all 18 feature packages wired with Hilt ViewModels & Retrofit repository, notification channel, unit tests & debug APK built)
- [x] P16–P20: WebSocket broadcasts, Prometheus `/metrics`, Nginx TLS template, security tests, operational scripts, documentation, and verified release ZIP
