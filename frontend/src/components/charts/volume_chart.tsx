"use client";

import { CandleBar } from "@/types/market";

export function VolumeChart({ candles }: { candles: CandleBar[] }) {
  const view = candles.slice(-60);
  if (!view.length) return null;
  const maxVol = Math.max(...view.map((c) => c.volume), 1);

  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-3">
      <div className="mb-1 text-xs text-slate-400">Volume Histogram</div>
      <div className="flex h-16 items-end gap-0.5">
        {view.map((c, idx) => (
          <div
            key={c.timestamp + idx}
            style={{ height: `${Math.max(4, (c.volume / maxVol) * 100)}%` }}
            className={`flex-1 rounded-t ${c.close >= c.open ? "bg-emerald-500/60" : "bg-rose-500/60"}`}
          />
        ))}
      </div>
    </div>
  );
}
