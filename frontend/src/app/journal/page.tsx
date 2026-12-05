"use client";

import { useEffect, useState } from "react";
import { PageHeader } from "@/components/layout/page_header";
import { StructuredDataCard } from "@/components/common/structured_data_card";
import { apiRequest } from "@/services/api_client";

export default function JournalPage() {
  const [summary, setSummary] = useState<Record<string, unknown> | null>(null);
  const [symbol, setSymbol] = useState("NSE:RELIANCE");
  const [entryPrice, setEntryPrice] = useState(2500);
  const [exitPrice, setExitPrice] = useState(2600);
  const [quantity, setQuantity] = useState(10);
  const [setupTag, setSetupTag] = useState("breakout");
  const [emotionTag, setEmotionTag] = useState("disciplined");

  function load() {
    apiRequest<Record<string, unknown>>("/trade-journal").then(setSummary).catch(() => {});
  }
  useEffect(load, []);

  async function addEntry(e: React.FormEvent) {
    e.preventDefault();
    await apiRequest("/trade-journal", {
      method: "POST",
      body: JSON.stringify({
        canonical_symbol: symbol,
        side: "BUY",
        entry_price: entryPrice,
        exit_price: exitPrice,
        quantity,
        setup_tag: setupTag,
        emotion_tag: emotionTag,
      }),
    });
    load();
  }

  return (
    <div className="space-y-4">
      <PageHeader title="Trade Journal & Behavioral Analytics" subtitle="Log trades, setups, and emotional discipline" />
      <form onSubmit={addEntry} className="flex flex-wrap gap-2 rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs">
        <input value={symbol} onChange={(e) => setSymbol(e.target.value.toUpperCase())} className="w-36 rounded border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-white" />
        <input type="number" value={entryPrice} onChange={(e) => setEntryPrice(Number(e.target.value))} className="w-24 rounded border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-white" />
        <input type="number" value={exitPrice} onChange={(e) => setExitPrice(Number(e.target.value))} className="w-24 rounded border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-white" />
        <input type="number" value={quantity} onChange={(e) => setQuantity(Number(e.target.value))} className="w-20 rounded border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-white" />
        <input value={setupTag} onChange={(e) => setSetupTag(e.target.value)} className="w-28 rounded border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-white" />
        <select value={emotionTag} onChange={(e) => setEmotionTag(e.target.value)} className="rounded border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-white">
          <option value="disciplined">Disciplined</option>
          <option value="confident">Confident</option>
          <option value="fomo">FOMO</option>
          <option value="hesitant">Hesitant</option>
        </select>
        <button className="rounded bg-blue-600 px-4 py-1.5 font-semibold text-white">Log Entry</button>
      </form>
      {summary && <StructuredDataCard title="Trade Journal Summary & Entries" data={summary} />}
    </div>
  );
}
