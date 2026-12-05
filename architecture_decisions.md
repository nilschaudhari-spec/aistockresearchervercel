# Architecture Decisions Record (ADR)

## ADR-001: Modular Monolith Backend with Provider & Agent Isolation
- **Date**: 2026-11-28
- **Decision**: Structure `backend/app/` as a modular domain-driven FastAPI application with clear boundaries between `api`, `services`, `database`, quantitative engines (`indicators`, `patterns`, `scanner`, `fundamentals`, `derivatives`, `risk`, `portfolio`, `backtesting`, `paper_trading`, `journal`), `market_data/providers`, and `ai/`.
- **Rationale**: Keeps deterministic financial calculations isolated from HTTP transport and LLM reasoning, enables independent unit testing, and allows future extraction of heavy workers (Celery) without rewriting domain logic.

## ADR-002: Database Compatibility (PostgreSQL/TimescaleDB in Prod, SQLite Async for Local/CI Verification)
- **Date**: 2026-11-28
- **Decision**: Use SQLAlchemy 2.x async ORM with dialect-agnostic column types (UUID string/UUID mapping, JSON, timezone-aware DateTime) and Alembic migrations supporting PostgreSQL/TimescaleDB in production and `sqlite+aiosqlite` in local test environments where Docker/PostgreSQL is unavailable.
- **Rationale**: Docker is not installed on the current host; dialect compatibility ensures every migration, repository, and API endpoint is genuinely executed and tested locally while remaining production-ready for PostgreSQL + TimescaleDB.

## ADR-003: Deterministic Calculations Independent of AI Models
- **Date**: 2026-11-28
- **Decision**: All technical indicators, candlestick/chart patterns, option Greeks, risk limits, position sizing, backtesting metrics, and composite numeric scores are computed deterministically in Python (`numpy`/`pandas`/pure math). LLMs are restricted to structured synthesis, explanation, and workflow routing via typed tools.
- **Rationale**: Eliminates hallucinated math, ensures reproducibility, and enforces hard risk controls independent of LLM behavior.

## ADR-004: Strict Isolation of Live Execution
- **Date**: 2026-11-28
- **Decision**: `LIVE_TRADING_ENABLED` defaults to `false`. Broker adapters implement explicit capability flags and reject live order calls unless explicitly enabled, authenticated, risk-checked, and confirmed by a human user. AI agents have zero access to live order tools.
- **Rationale**: Regulatory safety and prevention of autonomous financial loss.

## ADR-005: Multi-Provider LLM & Market Data Abstraction
- **Date**: 2026-11-28
- **Decision**: Implement `LLMProvider` (OpenAI, Anthropic, Gemini, Ollama) and `MarketDataProvider` (template + NSE/BSE/MCX + broker templates) registries with explicit configuration validation and unconfigured-status reporting.
- **Rationale**: Avoids vendor lock-in and prevents fake/simulated external integrations from masquerading as live data.

## ADR-006: LangGraph-Compatible Stateful Supervisor Workflow
- **Date**: 2026-11-28
- **Decision**: Implement a typed `ResearchWorkflowState` and deterministic/LangGraph-compatible state machine executing: Request Classification -> Plan -> Data Retrieval -> Validation -> Parallel Specialist Agents -> Risk -> Optional Backtest -> Evidence & Conflict Check -> Supervisor Review -> Report Persistence.
- **Rationale**: Works seamlessly with `langgraph` when installed and provides inspectable checkpoints, state transitions, and bounded state accumulation.
