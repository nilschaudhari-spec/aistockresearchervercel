# Backtesting Engine (`app/backtesting/`)

- **Look-Ahead Bias Prevention**: Entry/exit signals evaluate bar `i-1` close and execute on bar `i` open with unfavorable slippage (`slippage_bps`).
- **Indian Statutory Costs**: Brokerage, STT, NSE/BSE exchange transaction charges, SEBI turnover fee, stamp duty, and 18% GST across `CASH_DELIVERY`, `CASH_INTRADAY`, and `FNO`.
- **Validation**: Walk-forward OOS splits, Monte Carlo resampling (`p5`, median, `p95` drawdown), Sharpe, Sortino, CAGR, Profit Factor, Expectancy, and Monthly Returns.
