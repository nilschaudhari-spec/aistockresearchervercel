# System Architecture — Agentic AI Stock Market Researcher

## 1. Architectural Overview
The platform is designed as a modular, safety-first intelligence system for Indian financial markets (**NSE**, **BSE**, **MCX**) covering Cash Equity, Indices, Equity Futures & Options, and Commodity Futures & Options.

```
+-----------------------+       +-------------------------+
|  Next.js Web Client   |       | Android Jetpack Compose |
|  (TS, React, Tailwind)|       | (Kotlin, Hilt, Room)    |
+-----------+-----------+       +------------+------------+
            | REST + WebSocket               | REST + WebSocket
            +----------------+---------------+
                             |
                   +---------v---------+
                   |   Nginx Gateway   |
                   +---------+---------+
                             |
            +----------------v----------------+
            |        FastAPI Backend          |
            |  Auth | Rate Limit | Audit      |
            +----------------+----------------+
                             |
      +----------------------+----------------------+
      |                                             |
+-----v-----------------+               +-----------v------------+
| Deterministic Engines |               | AI Agent Orchestrator  |
| - Technical (23+ ind) |<---tools----->| - Supervisor Agent     |
| - Patterns & Breakout |               | - 11 Specialist Agents |
| - Scanner & Regime    |               | - Checkpoints & Memory |
| - Fundamentals & News |               | - Evidence Validator   |
| - Derivatives & Risk  |               +------------------------+
| - Portfolio & Backtest|
| - Paper Trading       |
+-----+-----------------+
      |
+-----v-----------------+    +------------------+    +---------------+
| Market Data Registry  |    | PostgreSQL /     |    | Redis +       |
| - NSE/BSE/MCX Adapters|    | TimescaleDB      |    | Celery Workers|
| - Broker Read Adapters|    | (Alembic)        |    | (IST Schedule)|
+-----------------------+    +------------------+    +---------------+
```

## 2. Core Principles
1. **Deterministic Quantitative Core**: Indicators, patterns, Greeks, risk limits, backtests, and composite numerical scores are computed deterministically without LLM math.
2. **Safety & Execution Isolation**: `LIVE_TRADING_ENABLED=false` by default. AI agents can never invoke live order placement or alter real brokerage holdings.
3. **Provider Independence**: Both market data and LLM providers sit behind registry interfaces with explicit configuration checks and honest `unconfigured` health status.
4. **Evidence-Based AI**: Every agent finding must cite timestamps, numerical values, and source evidence, validated by a conflict-detection and supervisor review step.
