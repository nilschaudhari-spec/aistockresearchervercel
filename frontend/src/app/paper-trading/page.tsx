"use client";

import { useEffect, useState } from "react";
import { PageHeader } from "@/components/layout/page_header";
import { StructuredDataCard } from "@/components/common/structured_data_card";
import { apiRequest } from "@/services/api_client";

export default function PaperTradingPage() {
  const [account, setAccount] = useState<Record<string, unknown> | null>(null);
  const [symbol, setSymbol] = useState("NSE:RELIANCE");
  const [side, setSide] = useState("BUY");
  const [quantity, setQuantity] = useState(10);
  const [price, setPrice] = useState(2500);

  function load() {
    apiRequest<Record<string, unknown>>("/paper-trading/account").then(setAccount).catch(() => {});
  }
  useEffect(load, []);

  async function placeOrder() {
    await apiRequest("/paper-trading/orders", {
      method: "POST",
      body: JSON.stringify({ canonical_symbol: symbol, side, quantity, price }),
    });
    load();
  }

  return (
    <div className="space-y-6">
      <PageHeader title="Paper Trading (Virtual Capital)" subtitle="Strictly isolated from live brokerage accounts" />
      <div className="flex flex-wrap gap-3 rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs">
        <input value={symbol} onChange={(e) => setSymbol(e.target.value.toUpperCase())} className="rounded border border-slate-700 bg-slate-950 px-3 py-1.5 text-white" />
        <select value={side} onChange={(e) => setSide(e.target.value)} className="rounded border border-slate-700 bg-slate-950 px-3 py-1.5 text-white">
          <option value="BUY">BUY</option>
          <option value="SELL">SELL</option>
        </select>
        <input type="number" value={quantity} onChange={(e) => setQuantity(Number(e.target.value))} className="w-24 rounded border border-slate-700 bg-slate-950 px-3 py-1.5 text-white" />
        <input type="number" value={price} onChange={(e) => setPrice(Number(e.target.value))} className="w-28 rounded border border-slate-700 bg-slate-950 px-3 py-1.5 text-white" />
        <button onClick={placeOrder} className="rounded bg-emerald-600 px-4 py-1.5 font-semibold text-white">Execute Virtual Order</button>
      </div>
      {account && <StructuredDataCard title="Virtual Capital Account & Positions" data={account} />}
    </div>
  );
}
