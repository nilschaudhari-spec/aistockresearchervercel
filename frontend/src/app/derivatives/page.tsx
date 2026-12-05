"use client";

import { useState } from "react";
import { PageHeader } from "@/components/layout/page_header";
import { StructuredDataCard } from "@/components/common/structured_data_card";
import { apiRequest } from "@/services/api_client";

export default function DerivativesPage() {
  const [spot, setSpot] = useState(24500);
  const [strike, setStrike] = useState(24500);
  const [futuresPrice, setFuturesPrice] = useState(24580);
  const [optionType, setOptionType] = useState("CE");
  const [marketPrice, setMarketPrice] = useState(280);
  const [output, setOutput] = useState<Record<string, unknown> | null>(null);

  async function computeGreeks() {
    setOutput(
      await apiRequest<Record<string, unknown>>("/risk/derivatives/greeks", {
        method: "POST",
        body: JSON.stringify({ spot, strike, days_to_expiry: 14, iv: 0.16, option_type: optionType }),
      })
    );
  }

  async function solveIv() {
    setOutput(
      await apiRequest<Record<string, unknown>>("/risk/derivatives/iv", {
        method: "POST",
        body: JSON.stringify({ market_price: marketPrice, spot, strike, days_to_expiry: 14, option_type: optionType }),
      })
    );
  }

  async function analyzeFutures() {
    setOutput(
      await apiRequest<Record<string, unknown>>("/risk/derivatives/futures", {
        method: "POST",
        body: JSON.stringify({ spot, futures_price: futuresPrice, price_change_pct: 1.1, oi_change_pct: 3.4 }),
      })
    );
  }

  async function analyzePayoff() {
    setOutput(
      await apiRequest<Record<string, unknown>>("/risk/derivatives/payoff", {
        method: "POST",
        body: JSON.stringify({
          spot,
          legs: [{ side: "BUY", option_type: optionType, strike, premium: marketPrice, quantity: 75 }],
        }),
      })
    );
  }

  return (
    <div className="space-y-4">
      <PageHeader title="Derivatives & Options Lab" subtitle="Greeks, Implied Volatility solver, Futures basis/OI buildup & Strategy Payoff" />
      <div className="flex flex-wrap gap-3 rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs">
        <input type="number" value={spot} onChange={(e) => setSpot(Number(e.target.value))} placeholder="Spot" className="w-28 rounded border border-slate-700 bg-slate-950 px-3 py-1.5 text-white" />
        <input type="number" value={strike} onChange={(e) => setStrike(Number(e.target.value))} placeholder="Strike" className="w-28 rounded border border-slate-700 bg-slate-950 px-3 py-1.5 text-white" />
        <input type="number" value={futuresPrice} onChange={(e) => setFuturesPrice(Number(e.target.value))} placeholder="Futures" className="w-28 rounded border border-slate-700 bg-slate-950 px-3 py-1.5 text-white" />
        <input type="number" value={marketPrice} onChange={(e) => setMarketPrice(Number(e.target.value))} placeholder="Premium" className="w-28 rounded border border-slate-700 bg-slate-950 px-3 py-1.5 text-white" />
        <select value={optionType} onChange={(e) => setOptionType(e.target.value)} className="rounded border border-slate-700 bg-slate-950 px-3 py-1.5 text-white">
          <option value="CE">Call (CE)</option>
          <option value="PE">Put (PE)</option>
        </select>
        <button onClick={computeGreeks} className="rounded bg-blue-600 px-3 py-1.5 font-semibold text-white">Greeks</button>
        <button onClick={solveIv} className="rounded bg-indigo-600 px-3 py-1.5 font-semibold text-white">Solve IV</button>
        <button onClick={analyzeFutures} className="rounded bg-emerald-600 px-3 py-1.5 font-semibold text-white">Futures Basis</button>
        <button onClick={analyzePayoff} className="rounded bg-amber-600 px-3 py-1.5 font-semibold text-white">Payoff Curve</button>
      </div>
      {output && <StructuredDataCard title="Derivatives Analytics Output" data={output} />}
    </div>
  );
}
