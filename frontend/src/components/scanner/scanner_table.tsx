import { ScannerResultItem } from "@/types/scanner";

export function ScannerTable({ results }: { results: ScannerResultItem[] }) {
  return (
    <div className="overflow-x-auto rounded-xl border border-slate-800 bg-slate-900/60">
      <table className="w-full text-left text-xs">
        <thead className="border-b border-slate-800 bg-slate-950/70 text-slate-400">
          <tr>
            <th className="px-4 py-3">Symbol</th>
            <th className="px-4 py-3">Exchange</th>
            <th className="px-4 py-3">Price</th>
            <th className="px-4 py-3">Change%</th>
            <th className="px-4 py-3">RelVol</th>
            <th className="px-4 py-3">Trend</th>
            <th className="px-4 py-3">Pattern</th>
            <th className="px-4 py-3">Research</th>
            <th className="px-4 py-3">Risk</th>
            <th className="px-4 py-3">Trigger</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-800/70">
          {results.map((r) => (
            <tr key={r.canonical_symbol} className="hover:bg-slate-800/40">
              <td className="px-4 py-2.5 font-semibold text-white">{r.canonical_symbol}</td>
              <td className="px-4 py-2.5 text-slate-300">{r.exchange}</td>
              <td className="px-4 py-2.5 text-slate-200">₹{r.price.toFixed(2)}</td>
              <td className={`px-4 py-2.5 ${r.change_pct >= 0 ? "text-emerald-400" : "text-rose-400"}`}>
                {r.change_pct >= 0 ? "+" : ""}
                {r.change_pct.toFixed(2)}%
              </td>
              <td className="px-4 py-2.5 text-slate-300">{r.relative_volume.toFixed(2)}x</td>
              <td className="px-4 py-2.5 capitalize text-slate-200">{r.trend}</td>
              <td className="px-4 py-2.5 text-slate-300">{r.pattern}</td>
              <td className="px-4 py-2.5 font-semibold text-blue-400">{r.research_score}</td>
              <td className="px-4 py-2.5 text-amber-400">{r.risk_score}</td>
              <td className="px-4 py-2.5 text-slate-300">{r.trigger}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
