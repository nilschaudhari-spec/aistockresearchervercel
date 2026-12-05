export interface BacktestMetrics {
  total_return_pct: number;
  cagr_pct: number;
  win_rate_pct: number;
  profit_factor: number;
  expectancy: number;
  avg_win: number;
  avg_loss: number;
  max_drawdown_pct: number;
  sharpe_ratio: number;
  sortino_ratio: number;
  exposure_pct: number;
  total_trades: number;
}

export interface BacktestResponse {
  id: string;
  canonical_symbol: string;
  timeframe: string;
  initial_capital: number;
  final_equity: number;
  metrics: BacktestMetrics;
  trades: Array<Record<string, unknown>>;
  equity_curve: Array<{ timestamp: string; equity: number }>;
  walk_forward?: Record<string, unknown>;
  monte_carlo?: Record<string, unknown>;
}
