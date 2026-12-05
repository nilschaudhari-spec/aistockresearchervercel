"use client";

import { useState } from "react";
import { PageHeader } from "@/components/layout/page_header";
import { FundamentalAnalysisPanel } from "@/components/research/fundamental_analysis";
import { apiRequest } from "@/services/api_client";

export default function FundamentalsPage() {
  const [symbol, setSymbol] = useState("NSE:RELIANCE");
  const [revenue, setRevenue] = useState(900000);
  const [netProfit, setNetProfit] = useState(75000);
  const [eps, setEps] = useState(110);
  const [price, setPrice] = useState(2600);
  const [data, setData] = useState<Record<string, unknown> | null>(null);
  const [err, setErr] = useState<string | null>(null);

  async function load() {
    setErr(null);
    try {
      setData(await apiRequest<Record<string, unknown>>(`/fundamentals/${encodeURIComponent(symbol)}`));
    } catch (e) {
      setData(null);
      setErr(e instanceof Error ? e.message : "No fundamental data available");
    }
  }

  async function analyzeAndSave() {
    setErr(null);
    try {
      const res = await apiRequest<Record<string, unknown>>("/fundamentals/analyze", {
        method: "POST",
        body: JSON.stringify({
          canonical_symbol: symbol,
          metrics: {
            revenue,
            prev_revenue: revenue * 0.88,
            ebitda: revenue * 0.18,
            net_profit: netProfit,
            eps,
            prev_eps: eps * 0.86,
            equity: netProfit * 6,
            total_debt: netProfit * 1.5,
            operating_cash_flow: netProfit * 1.3,
            capex: netProfit * 0.4,
            price,
            shares: Math.round(netProfit / Math.max(1, eps)),
          },
        }),
      });
      setData(res);
    } catch (e) {
      setErr(e instanceof Error ? e.message : "Fundamental analysis failed");
    }
  }

  return (
    <div className="space-y-4">
      <PageHeader title="Fundamental Analysis" subtitle="Financial health, valuation, profitability, and peer comparison" />
      <div className="flex flex-wrap gap-2 rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs">
        <input value={symbol} onChange={(e) => setSymbol(e.target.value.toUpperCase())} className="rounded border border-slate-700 bg-slate-950 px-3 py-1.5 text-white" />
        <input type="number" value={revenue} onChange={(e) => setRevenue(Number(e.target.value))} placeholder="Revenue" className="w-28 rounded border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-white" />
        <input type="number" value={netProfit} onChange={(e) => setNetProfit(Number(e.target.value))} placeholder="Net Profit" className="w-28 rounded border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-white" />
        <input type="number" value={eps} onChange={(e) => setEps(Number(e.target.value))} placeholder="EPS" className="w-20 rounded border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-white" />
        <input type="number" value={price} onChange={(e) => setPrice(Number(e.target.value))} placeholder="Price" className="w-24 rounded border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-white" />
        <button onClick={load} className="rounded bg-slate-700 px-3 py-1.5 font-semibold text-white">Fetch Stored</button>
        <button onClick={analyzeAndSave} className="rounded bg-blue-600 px-4 py-1.5 font-semibold text-white">Compute & Store</button>
      </div>
      {err && <div className="text-xs text-amber-300">{err}</div>}
      {data && <FundamentalAnalysisPanel data={data} />}
    </div>
  );
}
