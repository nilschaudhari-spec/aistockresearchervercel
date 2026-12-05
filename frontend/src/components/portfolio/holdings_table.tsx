import { PortfolioAnalysis } from "@/types/portfolio";

export function HoldingsTable({ holdings }: { holdings: PortfolioAnalysis["holdings"] }) {
  return (
    <div className="overflow-x-auto rounded-xl border border-slate-800 bg-slate-900/60">
      <table className="w-full text-left text-xs">
        <thead className="border-b border-slate-800 text-slate-400">
          <tr>
            <th className="px-4 py-3">Symbol</th>
            <th className="px-4 py-3">Sector</th>
            <th className="px-4 py-3">Qty</th>
            <th className="px-4 py-3">Avg Price</th>
            <th className="px-4 py-3">Current</th>
            <th className="px-4 py-3">Market Value</th>
            <th className="px-4 py-3">Unrealized P&L</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-800/70">
          {holdings.map((h) => (
            <tr key={h.canonical_symbol}>
              <td className="px-4 py-2.5 font-semibold text-white">{h.canonical_symbol}</td>
              <td className="px-4 py-2.5 text-slate-300">{h.sector}</td>
              <td className="px-4 py-2.5">{h.quantity}</td>
              <td className="px-4 py-2.5">₹{h.average_price.toFixed(2)}</td>
              <td className="px-4 py-2.5">₹{h.current_price.toFixed(2)}</td>
              <td className="px-4 py-2.5">₹{h.market_value.toFixed(2)}</td>
              <td className={`px-4 py-2.5 ${h.unrealized_pnl >= 0 ? "text-emerald-400" : "text-rose-400"}`}>
                ₹{h.unrealized_pnl.toFixed(2)} ({h.unrealized_pnl_pct.toFixed(2)}%)
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
