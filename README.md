# Agentic AI Stock Market Researcher (India: NSE | BSE | MCX)

An evidence-based, multi-agent AI research and quantitative intelligence platform for Indian financial markets covering **NSE**, **BSE**, **MCX**, Cash Equity, Indices, Futures, Options, and Commodity Derivatives.

> **Important Safety & Compliance Notice**:
> This platform is a **research and intelligence tool**. Live order execution is **disabled by default** (`LIVE_TRADING_ENABLED=false`) and strictly isolated from AI research workflows. Research scores are deterministic/model-assisted analytics and are **not** investment advice or guaranteed probabilities of profit.

## Key Capabilities

- **Indian Market Coverage**: NSE, BSE, MCX instrument master, market calendar (trading holidays, pre-open/intraday/post-market sessions), and provider-abstracted OHLCV & derivatives feeds.
- **Deterministic Technical & Pattern Engines**: 23+ technical indicators (SMA, EMA, RSI, MACD, Supertrend, Bollinger Bands, ATR, ADX, DMI, VWAP, Stochastic, Stochastic RSI, CCI, OBV, MFI, ROC, Williams %R, Pivots, Fibonacci, Ichimoku, Parabolic SAR, Keltner, Donchian), 26+ candlestick patterns, chart patterns, and breakout/breakdown detection.
- **Market Scanner**: Configurable scan profiles (Intraday, Swing, Positional, Long-term, Futures, Options, Commodity) with multi-factor filters, ranking, and CSV/JSON export.
- **News, Fundamentals & Market Regime**: News ingestion, entity-to-instrument mapping, deduplication, sentiment/credibility scoring, fundamental ratio/valuation/peer analysis, and market regime classification.
- **Derivatives, Risk, Portfolio, Backtesting & Paper Trading**: Options chain & Greeks/IV/payoff analytics, independent risk limits & position sizing, portfolio exposure/correlation, bias-controlled backtesting (walk-forward, Monte Carlo, Indian STT/brokerage/slippage), virtual paper trading ledger, and trade journal.
- **Agentic AI Orchestration**: LangGraph-compatible stateful supervisor + 11 specialist agents (Scanner, Technical, Pattern, News, Fundamental, Market Regime, Derivatives, Risk, Portfolio, Backtesting, Journal) with strict tool permission boundaries, conflict detection, evidence validation, and reproducible 34-section research reports.
- **Clients**: Next.js + TypeScript + Tailwind CSS Web App and Kotlin + Jetpack Compose + Hilt + Room Android App.

## Quick Start

See [docs/installation.md](docs/installation.md) and [docs/development.md](docs/development.md), or run:

- Windows PowerShell: `./scripts/setup_dev.ps1` then `./scripts/start_dev.ps1`
- Linux/macOS Bash: `./scripts/setup_dev.sh` then `./scripts/start_dev.sh`
- Docker Compose: `docker compose -f docker-compose.dev.yml up --build`
