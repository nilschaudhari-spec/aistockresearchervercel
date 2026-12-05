"use client";

export function StrategyForm({
  symbol,
  fastEma,
  slowEma,
  stopLossPct,
  targetPct,
  onChange,
  onRun,
  loading,
}: {
  symbol: string;
  fastEma: number;
  slowEma: number;
  stopLossPct: number;
  targetPct: number;
  onChange: (field: string, value: string | number) => void;
  onRun: () => void;
  loading: boolean;
}) {
  return (
    <div className="grid grid-cols-2 gap-3 rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs sm:grid-cols-6">
      <div>
        <label className="mb-1 block text-slate-400">Symbol</label>
        <input
          value={symbol}
          onChange={(e) => onChange("symbol", e.target.value)}
          className="w-full rounded border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-white"
        />
      </div>
      <div>
        <label className="mb-1 block text-slate-400">Fast EMA</label>
        <input
          type="number"
          value={fastEma}
          onChange={(e) => onChange("fastEma", Number(e.target.value))}
          className="w-full rounded border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-white"
        />
      </div>
      <div>
        <label className="mb-1 block text-slate-400">Slow EMA</label>
        <input
          type="number"
          value={slowEma}
          onChange={(e) => onChange("slowEma", Number(e.target.value))}
          className="w-full rounded border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-white"
        />
      </div>
      <div>
        <label className="mb-1 block text-slate-400">Stop Loss %</label>
        <input
          type="number"
          value={stopLossPct}
          onChange={(e) => onChange("stopLossPct", Number(e.target.value))}
          className="w-full rounded border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-white"
        />
      </div>
      <div>
        <label className="mb-1 block text-slate-400">Target %</label>
        <input
          type="number"
          value={targetPct}
          onChange={(e) => onChange("targetPct", Number(e.target.value))}
          className="w-full rounded border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-white"
        />
      </div>
      <div className="flex items-end">
        <button
          disabled={loading}
          onClick={onRun}
          className="w-full rounded-lg bg-blue-600 py-2 font-semibold text-white hover:bg-blue-500 disabled:opacity-50"
        >
          {loading ? "Running..." : "Run Backtest"}
        </button>
      </div>
    </div>
  );
}
