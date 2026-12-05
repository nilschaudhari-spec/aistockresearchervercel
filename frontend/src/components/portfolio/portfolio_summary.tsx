import { PortfolioAnalysis } from "@/types/portfolio";
import { formatINR } from "@/utils/formatters";

export function PortfolioSummaryCards({ data }: { data: PortfolioAnalysis }) {
  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-4">
      <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
        <div className="text-xs text-slate-400">Total Equity</div>
        <div className="mt-1 text-lg font-bold text-white">{formatINR(data.performance.total_equity)}</div>
      </div>
      <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
        <div className="text-xs text-slate-400">Cash Balance</div>
        <div className="mt-1 text-lg font-bold text-white">{formatINR(data.performance.cash_balance)}</div>
      </div>
      <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
        <div className="text-xs text-slate-400">Unrealized P&L</div>
        <div className={`mt-1 text-lg font-bold ${data.performance.unrealized_pnl >= 0 ? "text-emerald-400" : "text-rose-400"}`}>
          {formatINR(data.performance.unrealized_pnl)}
        </div>
      </div>
      <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
        <div className="text-xs text-slate-400">Diversification</div>
        <div className="mt-1 text-lg font-bold text-blue-400">{data.allocation.diversification_score} / 100</div>
      </div>
    </div>
  );
}
