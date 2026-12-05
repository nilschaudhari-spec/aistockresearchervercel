export function MarketBreadth({ advances, declines }: { advances: number; declines: number }) {
  const total = Math.max(1, advances + declines);
  const advPct = Math.round((advances / total) * 100);
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
      <h3 className="mb-2 text-sm font-semibold text-white">Market Breadth</h3>
      <div className="flex justify-between text-xs text-slate-300">
        <span className="text-emerald-400">Advances: {advances}</span>
        <span className="text-rose-400">Declines: {declines}</span>
      </div>
      <div className="mt-2 flex h-2.5 overflow-hidden rounded-full bg-rose-600/60">
        <div style={{ width: `${advPct}%` }} className="bg-emerald-500" />
      </div>
    </div>
  );
}
