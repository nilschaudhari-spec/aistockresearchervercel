export function SectorHeatmap({ sectors }: { sectors: Array<{ sector: string; changePct: number }> }) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
      <h3 className="mb-3 text-sm font-semibold text-white">Sector Performance</h3>
      <div className="grid grid-cols-2 gap-2 sm:grid-cols-3">
        {sectors.map((s) => (
          <div
            key={s.sector}
            className={`rounded-lg p-3 text-xs ${
              s.changePct >= 0 ? "bg-emerald-950/60 text-emerald-200" : "bg-rose-950/60 text-rose-200"
            }`}
          >
            <div className="font-medium">{s.sector}</div>
            <div className="mt-1 font-bold">
              {s.changePct >= 0 ? "+" : ""}
              {s.changePct.toFixed(2)}%
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
