"use client";

import { useEffect, useState } from "react";
import { PageHeader } from "@/components/layout/page_header";
import { apiRequest } from "@/services/api_client";

export default function StrategiesPage() {
  const [strategies, setStrategies] = useState<Array<Record<string, unknown>>>([]);
  const [name, setName] = useState("");
  const [category, setCategory] = useState("swing");
  const [fastEma, setFastEma] = useState(9);
  const [slowEma, setSlowEma] = useState(21);

  function load() {
    apiRequest<Array<Record<string, unknown>>>("/strategies").then(setStrategies).catch(() => {});
  }
  useEffect(load, []);

  async function createStrategy(e: React.FormEvent) {
    e.preventDefault();
    if (!name.trim()) return;
    await apiRequest("/strategies", {
      method: "POST",
      body: JSON.stringify({
        name,
        category,
        parameters: { fast_ema: fastEma, slow_ema: slowEma },
      }),
    });
    setName("");
    load();
  }

  return (
    <div className="space-y-4">
      <PageHeader title="Research Strategies" subtitle="Create and manage quantitative rule sets for backtesting" />
      <form onSubmit={createStrategy} className="flex flex-wrap gap-3 rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs">
        <input
          required
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Strategy name (e.g. Nifty EMA Trend)"
          className="flex-1 min-w-[180px] rounded border border-slate-700 bg-slate-950 px-3 py-1.5 text-white"
        />
        <select value={category} onChange={(e) => setCategory(e.target.value)} className="rounded border border-slate-700 bg-slate-950 px-3 py-1.5 text-white">
          <option value="swing">Swing</option>
          <option value="intraday">Intraday</option>
          <option value="positional">Positional</option>
        </select>
        <input type="number" value={fastEma} onChange={(e) => setFastEma(Number(e.target.value))} className="w-20 rounded border border-slate-700 bg-slate-950 px-2 py-1.5 text-white" />
        <input type="number" value={slowEma} onChange={(e) => setSlowEma(Number(e.target.value))} className="w-20 rounded border border-slate-700 bg-slate-950 px-2 py-1.5 text-white" />
        <button className="rounded bg-blue-600 px-4 py-1.5 font-semibold text-white">Save Strategy</button>
      </form>
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
        {strategies.map((s) => (
          <div key={String(s.id)} className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs">
            <div className="font-semibold text-white">{String(s.name)}</div>
            <div className="mt-1 flex flex-wrap gap-1.5 text-slate-400">
              <span>{String(s.category)}</span>
              {typeof s.parameters === "object" && s.parameters !== null
                ? Object.entries(s.parameters as Record<string, unknown>).map(([k, v]) => (
                    <span key={k} className="rounded bg-slate-800 px-2 py-0.5 text-[11px] text-slate-300">
                      {k}: {String(v)}
                    </span>
                  ))
                : null}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
