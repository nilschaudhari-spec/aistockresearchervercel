import { BacktestResponse } from "@/types/backtest";

export function BacktestResultsPanel({ data }: { data: BacktestResponse }) {
  const m = data.metrics;
  const stats = [
    ["Total Return", `${m.total_return_pct}%`],
    ["CAGR", `${m.cagr_pct}%`],
    ["Sharpe Ratio", String(m.sharpe_ratio)],
    ["Sortino Ratio", String(m.sortino_ratio)],
    ["Win Rate", `${m.win_rate_pct}%`],
    ["Profit Factor", String(m.profit_factor)],
    ["Max Drawdown", `${m.max_drawdown_pct}%`],
    ["Trades", String(m.total_trades)],
  ];
  return (
    <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
      {stats.map(([label, val]) => (
        <div key={label} className="rounded-xl border border-slate-800 bg-slate-900/60 p-3">
          <div className="text-xs text-slate-400">{label}</div>
          <div className="mt-1 text-base font-bold text-white">{val}</div>
        </div>
      ))}
    </div>
  );
}
