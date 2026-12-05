"use client";

export function ScannerFilters({
  exchange,
  timeframe,
  trend,
  query,
  onChange,
  onRun,
}: {
  exchange: string;
  timeframe: string;
  trend: string;
  query: string;
  onChange: (field: string, value: string) => void;
  onRun: () => void;
}) {
  return (
    <div className="flex flex-wrap items-end gap-3 rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs">
      <div>
        <label className="mb-1 block text-slate-400">Exchange</label>
        <select
          value={exchange}
          onChange={(e) => onChange("exchange", e.target.value)}
          className="rounded border border-slate-700 bg-slate-950 px-3 py-1.5 text-white"
        >
          <option value="">All (NSE/BSE/MCX)</option>
          <option value="NSE">NSE</option>
          <option value="BSE">BSE</option>
          <option value="MCX">MCX</option>
        </select>
      </div>
      <div>
        <label className="mb-1 block text-slate-400">Timeframe</label>
        <select
          value={timeframe}
          onChange={(e) => onChange("timeframe", e.target.value)}
          className="rounded border border-slate-700 bg-slate-950 px-3 py-1.5 text-white"
        >
          <option value="1D">1D</option>
          <option value="15m">15m</option>
          <option value="1h">1h</option>
          <option value="1W">1W</option>
        </select>
      </div>
      <div>
        <label className="mb-1 block text-slate-400">Trend</label>
        <select
          value={trend}
          onChange={(e) => onChange("trend", e.target.value)}
          className="rounded border border-slate-700 bg-slate-950 px-3 py-1.5 text-white"
        >
          <option value="">Any</option>
          <option value="bullish">Bullish</option>
          <option value="bearish">Bearish</option>
          <option value="neutral">Neutral</option>
        </select>
      </div>
      <div className="flex-1 min-w-[160px]">
        <label className="mb-1 block text-slate-400">Search Symbol / Name</label>
        <input
          value={query}
          onChange={(e) => onChange("query", e.target.value)}
          placeholder="RELIANCE, TCS, GOLD..."
          className="w-full rounded border border-slate-700 bg-slate-950 px-3 py-1.5 text-white"
        />
      </div>
      <button
        onClick={onRun}
        className="rounded-lg bg-blue-600 px-4 py-2 font-semibold text-white hover:bg-blue-500"
      >
        Run Scan
      </button>
    </div>
  );
}
