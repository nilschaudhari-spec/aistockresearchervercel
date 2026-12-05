# Development Roadmap (P0–P20)

- **P0 (Architecture)**: System, agent, data, security docs, repo structure, persistent trackers.
- **P1 (Infrastructure)**: Docker Compose (`dev`, `prod`), Nginx, FastAPI/Next.js/Android skeletons, CI/CD.
- **P2 (Authentication)**: Users, JWT, refresh, RBAC, permissions, settings API & tests.
- **P3 (Market Data)**: SQLAlchemy models, Alembic migrations, instrument master (NSE/BSE/MCX), provider registry, validation, freshness.
- **P4 (Technical Analysis)**: 23+ indicators, multi-timeframe resampling, unit & API tests.
- **P5 (Pattern Recognition)**: 26+ candlestick patterns, chart patterns, breakout/breakdown & retest detection.
- **P6 (Scanner)**: Scan engine, profiles, multi-factor filters, ranking, pagination, saved scans.
- **P7 (News Intelligence)**: Ingestion adapters, dedup, entity/sector extraction, sentiment, impact, credibility.
- **P8 (Fundamental Analysis)**: Ratios, financial health, valuation, peer comparison, fundamental scoring.
- **P9 (Regime, Derivatives, Risk, Portfolio)**: Market regime, options/Greeks/IV/payoff, independent risk engine, portfolio analytics.
- **P10 (Backtesting)**: Historical simulator, Indian transaction costs/STT/slippage, walk-forward, Monte Carlo, bias controls.
- **P11 (Paper Trading & Journal)**: Virtual orders, positions, ledger, trade journal, behavioral analytics.
- **P12–P13 (AI Agents & Research)**: LLM provider abstraction, 11 specialist agents + supervisor, LangGraph workflow, 34-section reports.
- **P14 (Web Application)**: Next.js + Tailwind + interactive charts across all 22 routes + Vitest/Playwright tests.
- **P15 (Android Application)**: Kotlin + Jetpack Compose + Hilt + Room + Retrofit + unit tests & APK build.
- **P16–P20 (Operations, Security, Testing, Prod & Release)**: Celery schedules with Indian market calendar, alerts, security audit, full test run, Nginx/backup scripts, and verified release ZIP.
