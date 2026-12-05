"use client";

export function IndicatorChart({
  title,
  values,
  color = "#3b82f6",
}: {
  title: string;
  values: Array<number | null>;
  color?: string;
}) {
  const valid = values.filter((v): v is number => v !== null);
  if (!valid.length) return null;
  const min = Math.min(...valid);
  const max = Math.max(...valid);
  const span = max === min ? 1 : max - min;
  const points = values
    .map((v, i) => {
      if (v === null) return null;
      const x = (i / Math.max(1, values.length - 1)) * 400;
      const y = 90 - ((v - min) / span) * 80;
      return `${x.toFixed(1)},${y.toFixed(1)}`;
    })
    .filter(Boolean)
    .join(" ");

  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-3">
      <div className="mb-1 flex justify-between text-xs text-slate-400">
        <span>{title}</span>
        <span>Latest: {valid[valid.length - 1].toFixed(2)}</span>
      </div>
      <svg viewBox="0 0 400 100" className="h-20 w-full">
        <polyline fill="none" stroke={color} strokeWidth={2} points={points} />
      </svg>
    </div>
  );
}
