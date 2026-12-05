export function ExposureChart({ sectorAllocation }: { sectorAllocation: Record<string, number> }) {
  const entries = Object.entries(sectorAllocation);
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs">
      <h3 className="mb-3 text-sm font-semibold text-white">Sector Exposure (%)</h3>
      {entries.length === 0 ? (
        <p className="text-slate-400">No sector exposure yet.</p>
      ) : (
        <div className="space-y-2">
          {entries.map(([sec, pct]) => (
            <div key={sec}>
              <div className="flex justify-between text-slate-300">
                <span>{sec}</span>
                <span>{pct}%</span>
              </div>
              <div className="mt-1 h-2 rounded bg-slate-800">
                <div style={{ width: `${Math.min(100, pct)}%` }} className="h-2 rounded bg-blue-500" />
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
