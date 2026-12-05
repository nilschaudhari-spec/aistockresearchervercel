"use client";

const TIMEFRAMES = ["1m", "5m", "15m", "1h", "1D", "1W", "1M"];

export function ChartToolbar({
  symbol,
  timeframe,
  onTimeframeChange,
}: {
  symbol: string;
  timeframe: string;
  onTimeframeChange: (tf: string) => void;
}) {
  return (
    <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-slate-800 bg-slate-900/70 px-4 py-2">
      <span className="text-sm font-semibold text-white">{symbol}</span>
      <div className="flex flex-wrap gap-1">
        {TIMEFRAMES.map((tf) => (
          <button
            key={tf}
            onClick={() => onTimeframeChange(tf)}
            className={`rounded px-2.5 py-1 text-xs font-medium ${
              tf === timeframe ? "bg-blue-600 text-white" : "bg-slate-800 text-slate-300 hover:bg-slate-700"
            }`}
          >
            {tf}
          </button>
        ))}
      </div>
    </div>
  );
}
