# AI Agent Workflows (`app/ai/`)

- **Agents (12)**: `SupervisorAgent`, `MarketRegimeAgent`, `TechnicalAgent`, `PatternAgent`, `NewsAgent`, `FundamentalAgent`, `DerivativesAgent`, `RiskAgent`, `PortfolioAgent`, `BacktestingAgent`, `ScannerAgent`, `JournalAgent`.
- **Guardrails**: `AGENT_TOOL_PERMISSIONS` + `FORBIDDEN_AGENT_TOOLS` (`live_broker:place_order`, `db:raw_sql`, `system:exec`, `portfolio:mutate_live`).
- **Output**: Checkpointed `AgentWorkflowRun`, per-agent `AgentTaskLog`, and reproducible 34-section `ResearchReportRecord`.
