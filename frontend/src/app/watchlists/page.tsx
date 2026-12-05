"use client";

import { useEffect, useState } from "react";
import { PageHeader } from "@/components/layout/page_header";
import { apiRequest } from "@/services/api_client";

export default function WatchlistsPage() {
  const [watchlists, setWatchlists] = useState<Array<{ id: string; name: string; symbols: string[] }>>([]);
  const [name, setName] = useState("");
  const [symbolsText, setSymbolsText] = useState("NSE:RELIANCE, NSE:TCS, MCX:GOLD");

  function load() {
    apiRequest<Array<{ id: string; name: string; symbols: string[] }>>("/watchlists")
      .then(setWatchlists)
      .catch(() => {});
  }
  useEffect(load, []);

  async function createWatchlist(e: React.FormEvent) {
    e.preventDefault();
    if (!name.trim()) return;
    const symbols = symbolsText.split(",").map((s) => s.trim().toUpperCase()).filter(Boolean);
    await apiRequest("/watchlists", {
      method: "POST",
      body: JSON.stringify({ name, symbols }),
    });
    setName("");
    load();
  }

  return (
    <div className="space-y-4">
      <PageHeader title="Watchlists" subtitle="Create and track NSE, BSE, and MCX focus lists" />
      <form onSubmit={createWatchlist} className="flex flex-wrap gap-3 rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs">
        <input
          required
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Watchlist name"
          className="w-48 rounded border border-slate-700 bg-slate-950 px-3 py-1.5 text-white"
        />
        <input
          value={symbolsText}
          onChange={(e) => setSymbolsText(e.target.value)}
          placeholder="Comma-separated symbols"
          className="flex-1 min-w-[220px] rounded border border-slate-700 bg-slate-950 px-3 py-1.5 text-white"
        />
        <button className="rounded bg-blue-600 px-4 py-1.5 font-semibold text-white">Create Watchlist</button>
      </form>
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        {watchlists.map((w) => (
          <div key={w.id} className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs">
            <div className="font-semibold text-white">{w.name}</div>
            <div className="mt-2 flex flex-wrap gap-1.5">
              {w.symbols.map((s) => (
                <span key={s} className="rounded bg-slate-800 px-2 py-0.5 text-slate-200">{s}</span>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
