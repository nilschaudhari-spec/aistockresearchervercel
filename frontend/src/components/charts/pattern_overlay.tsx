export function PatternOverlay({ patterns }: { patterns: Array<Record<string, unknown>> }) {
  if (!patterns.length) return null;
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-3">
      <div className="mb-2 text-xs font-semibold text-slate-300">Detected Patterns & Breakouts</div>
      <div className="flex flex-wrap gap-2">
        {patterns.map((p, idx) => (
          <span
            key={idx}
            className={`rounded-lg border px-2.5 py-1 text-xs ${
              p.direction === "bullish"
                ? "border-emerald-700 bg-emerald-950/60 text-emerald-300"
                : p.direction === "bearish"
                  ? "border-rose-700 bg-rose-950/60 text-rose-300"
                  : "border-slate-700 bg-slate-800 text-slate-300"
            }`}
          >
            {String(p.pattern_name)} ({String(p.confidence)}%)
          </span>
        ))}
      </div>
    </div>
  );
}
