"use client";

import { useState } from "react";
import { PageHeader } from "@/components/layout/page_header";
import { RiskAnalysisPanel } from "@/components/research/risk_analysis";
import { apiRequest } from "@/services/api_client";

export default function RiskPage() {
  const [symbol, setSymbol] = useState("NSE:RELIANCE");
  const [entry, setEntry] = useState(2500);
  const [stop, setStop] = useState(2425);
  const [target, setTarget] = useState(2700);
  const [result, setResult] = useState<Record<string, unknown> | null>(null);

  async function evaluate() {
    const res = await apiRequest<Record<string, unknown>>("/risk/evaluate-trade", {
      method: "POST",
      body: JSON.stringify({ canonical_symbol: symbol, entry_price: entry, stop_loss: stop, target_price: target }),
    });
    setResult(res);
  }

  return (
    <div className="space-y-4">
      <PageHeader title="Independent Risk Engine" subtitle="Position sizing, R:R checks, liquidity & risk limit enforcement" />
      <div className="flex flex-wrap gap-3 rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs">
        <input value={symbol} onChange={(e) => setSymbol(e.target.value)} className="rounded border border-slate-700 bg-slate-950 px-3 py-1.5 text-white" />
        <input type="number" value={entry} onChange={(e) => setEntry(Number(e.target.value))} className="w-28 rounded border border-slate-700 bg-slate-950 px-3 py-1.5 text-white" />
        <input type="number" value={stop} onChange={(e) => setStop(Number(e.target.value))} className="w-28 rounded border border-slate-700 bg-slate-950 px-3 py-1.5 text-white" />
        <input type="number" value={target} onChange={(e) => setTarget(Number(e.target.value))} className="w-28 rounded border border-slate-700 bg-slate-950 px-3 py-1.5 text-white" />
        <button onClick={evaluate} className="rounded bg-blue-600 px-4 py-1.5 font-semibold text-white">Evaluate Risk</button>
      </div>
      {result && <RiskAnalysisPanel data={result} />}
    </div>
  );
}
