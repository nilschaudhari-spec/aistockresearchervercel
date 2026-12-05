"use client";

import { useEffect, useState } from "react";
import { PageHeader } from "@/components/layout/page_header";
import { apiRequest } from "@/services/api_client";

export default function AlertsPage() {
  const [alerts, setAlerts] = useState<Array<Record<string, unknown>>>([]);
  const [symbol, setSymbol] = useState("NSE:RELIANCE");
  const [threshold, setThreshold] = useState(2550);

  function load() {
    apiRequest<Array<Record<string, unknown>>>("/alerts").then(setAlerts).catch(() => {});
  }
  useEffect(load, []);

  async function addAlert() {
    await apiRequest("/alerts", {
      method: "POST",
      body: JSON.stringify({ canonical_symbol: symbol, alert_type: "price_above", threshold }),
    });
    load();
  }

  return (
    <div className="space-y-4">
      <PageHeader title="Alerts & Cooldown Rules" subtitle="Price, pattern, indicator, and risk alert triggers" />
      <div className="flex gap-2 text-xs">
        <input value={symbol} onChange={(e) => setSymbol(e.target.value.toUpperCase())} className="rounded border border-slate-700 bg-slate-900 px-3 py-1.5 text-white" />
        <input type="number" value={threshold} onChange={(e) => setThreshold(Number(e.target.value))} className="w-28 rounded border border-slate-700 bg-slate-900 px-3 py-1.5 text-white" />
        <button onClick={addAlert} className="rounded bg-blue-600 px-4 py-1.5 font-semibold text-white">Create Alert</button>
      </div>
      <div className="space-y-2 text-xs">
        {alerts.map((a) => (
          <div key={String(a.id)} className="flex justify-between rounded-xl border border-slate-800 bg-slate-900/60 p-3">
            <span className="font-semibold text-white">{String(a.canonical_symbol)}</span>
            <span className="text-slate-300">{String(a.alert_type)} @ {String(a.threshold)}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
