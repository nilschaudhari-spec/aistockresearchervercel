# Agent Architecture

## 1. Orchestration Graph (LangGraph-Compatible State Machine)
The research workflow runs as a typed stateful graph (`ResearchWorkflowState`) with bounded state fields:

1. **Request Classification**: Maps user query into `full_research`, `technical_scan`, `derivatives_check`, `portfolio_review`, or `quick_brief`.
2. **Research Plan**: Determines required specialist agents and timeframes.
3. **Data Retrieval & Validation**: Fetches OHLCV, instrument metadata, fundamentals, news, and checks freshness/OHLC integrity.
4. **Parallel Specialist Execution**:
   - `MarketRegimeAgent` (breadth, India VIX/volatility, sector strength)
   - `TechnicalAgent` (23+ indicators, multi-timeframe trend & momentum)
   - `PatternAgent` (26+ candlesticks, chart patterns, breakouts/retests)
   - `NewsAgent` (deduped news, sentiment, credibility, regulatory/macro events)
   - `FundamentalAgent` (valuation, growth, profitability, debt, shareholding)
   - `DerivativesAgent` (option chain, PCR, max pain, OI buildup, IV/Greeks)
   - `PortfolioAgent` (when portfolio context is provided)
5. **Independent Risk Analysis**: `RiskAgent` runs deterministic position sizing, R:R, liquidity, and exposure limit checks.
6. **Optional Backtest Validation**: `BacktestingAgent` validates historical strategy rules when requested.
7. **Evidence Validation & Conflict Detection**: Flags missing data, stale feeds, and contradictory signals (e.g. bullish technicals vs bearish fundamentals/news).
8. **Supervisor Review & 34-Section Report Generation**: Consolidates verified outputs into a reproducible `ResearchReport` with explicit limitations and disclaimers.

## 2. Tool Permission Matrix
- Agents receive scoped read/analyze tools only.
- Arbitrary SQL execution, arbitrary Python `exec`, and live broker order tools are strictly prohibited.
- All tool calls and state transitions are logged via `AuditService` and checkpointed per `workflow_id`.
