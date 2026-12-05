# Risk Management (`app/risk/`)

- **Independent Engine**: Decoupled from LLM reasoning; deterministic checks only.
- **Calculations**: Fixed-risk & ATR-based position sizing (respecting F&O/MCX `lot_size`), Risk-to-Reward validation, daily turnover liquidity tiering, portfolio concentration (HHI), sector/instrument exposure limits, drawdown tracking, and return correlation matrix.
