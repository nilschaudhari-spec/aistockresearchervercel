export function PerformanceChart({ curve }: { curve: Array<{ timestamp: string; equity: number }> }) {
  if (!curve.length) return null;
  const vals = curve.map((p) => p.equity);
  const min = Math.min(...vals);
  const max = Math.max(...vals);
  const span = max === min ? 1 : max - min;
  const pts = curve
    .map((p, i) => {
      const x = (i / Math.max(1, curve.length - 1)) * 600;
      const y = 130 - ((p.equity - min) / span) * 110;
      return `${x.toFixed(1)},${y.toFixed(1)}`;
    })
    .join(" ");

  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
      <div className="mb-2 flex justify-between text-xs text-slate-400">
        <span>Equity Curve</span>
        <span>Final: ₹{vals[vals.length - 1].toLocaleString("en-IN")}</span>
      </div>
      <svg viewBox="0 0 600 140" className="h-36 w-full">
        <polyline fill="none" stroke="#10b981" strokeWidth={2.2} points={pts} />
      </svg>
    </div>
  );
}
