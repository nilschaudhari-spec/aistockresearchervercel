"use client";

import { CandleBar } from "@/types/market";
import { minMaxPrices } from "@/utils/chart_utils";

export function CandlestickChart({ candles, height = 280 }: { candles: CandleBar[]; height?: number }) {
  if (!candles.length) {
    return (
      <div className="flex h-64 items-center justify-center rounded-xl border border-slate-800 bg-slate-900/50 text-xs text-slate-400">
        No candle data available for chart.
      </div>
    );
  }
  const view = candles.slice(-60);
  const { min, max } = minMaxPrices(view);
  const span = max - min;
  const width = 720;
  const step = width / view.length;
  const y = (price: number) => height - 20 - ((price - min) / span) * (height - 40);

  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
      <div className="mb-2 flex items-center justify-between text-xs text-slate-400">
        <span>OHLC Candlestick Chart ({view.length} bars)</span>
        <span>
          Low: ₹{min.toFixed(2)} · High: ₹{max.toFixed(2)}
        </span>
      </div>
      <svg viewBox={`0 0 ${width} ${height}`} className="w-full overflow-visible">
        {view.map((c, idx) => {
          const x = idx * step + step / 2;
          const up = c.close >= c.open;
          const color = up ? "#10b981" : "#f43f5e";
          const top = y(Math.max(c.open, c.close));
          const bot = y(Math.min(c.open, c.close));
          const bodyH = Math.max(2, bot - top);
          return (
            <g key={c.timestamp + idx}>
              <line x1={x} y1={y(c.high)} x2={x} y2={y(c.low)} stroke={color} strokeWidth={1.2} />
              <rect
                x={x - Math.max(2, step * 0.3)}
                y={top}
                width={Math.max(4, step * 0.6)}
                height={bodyH}
                fill={color}
                rx={1}
              />
            </g>
          );
        })}
      </svg>
    </div>
  );
}
