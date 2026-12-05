"use client";

import { useEffect, useState } from "react";
import { PageHeader } from "@/components/layout/page_header";
import { StructuredDataCard } from "@/components/common/structured_data_card";
import { apiRequest } from "@/services/api_client";
import { syncNseBseInstruments } from "@/services/market_service";

export default function AdminPage() {
  const [overview, setOverview] = useState<Record<string, unknown> | null>(null);
  const [msg, setMsg] = useState<string | null>(null);
  const [syncing, setSyncing] = useState(false);

  function load() {
    apiRequest<Record<string, unknown>>("/admin/overview").then(setOverview).catch(() => {});
  }
  useEffect(load, []);

  async function seedData() {
    const res = await apiRequest<{ mode?: string; seeded_symbols: number; candles_inserted: number }>(
      "/admin/seed-sample-market-data",
      { method: "POST" }
    );
    setMsg(`Synced live market prices for ${res.seeded_symbols} symbols (${res.candles_inserted} candles updated).`);
    load();
  }

  async function syncUniverse() {
    setSyncing(true);
    try {
      const res = await syncNseBseInstruments();
      setMsg(
        `Synced NSE (${res.nse_fetched.toLocaleString()}) & BSE (${res.bse_fetched.toLocaleString()}): ` +
          `${res.inserted.toLocaleString()} inserted, ${res.updated.toLocaleString()} updated.`
      );
      load();
    } catch (e) {
      setMsg(e instanceof Error ? e.message : "Sync failed");
    } finally {
      setSyncing(false);
    }
  }

  return (
    <div className="space-y-4">
      <PageHeader
        title="Admin & System Health"
        subtitle="Audit visibility, safety lock verification, universe sync, and sample fixture seeding"
        actions={
          <div className="flex flex-wrap gap-2">
            <button
              onClick={syncUniverse}
              disabled={syncing}
              className="rounded bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white disabled:opacity-50"
            >
              {syncing ? "Syncing NSE & BSE..." : "Sync All NSE & BSE Stocks"}
            </button>
            <button onClick={seedData} className="rounded bg-blue-600 px-3 py-1.5 text-xs font-semibold text-white">
              Sync Live Market Prices
            </button>
          </div>
        }
      />
      {msg && <div className="rounded bg-emerald-950 p-2.5 text-xs text-emerald-200">{msg}</div>}
      {overview && <StructuredDataCard title="Platform Administration & System Health" data={overview} />}
    </div>
  );
}
