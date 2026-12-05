"use client";

import { useEffect, useState } from "react";
import { PageHeader } from "@/components/layout/page_header";
import { DataStatusBadge } from "@/components/common/data_status";
import {
  fetchInstruments,
  fetchInstrumentStats,
  InstrumentStats,
  syncNseBseInstruments,
} from "@/services/market_service";
import { apiRequest } from "@/services/api_client";
import { Instrument } from "@/types/market";

const PAGE_SIZE = 100;

export default function MarketPage() {
  const [exchange, setExchange] = useState("");
  const [query, setQuery] = useState("");
  const [debouncedQuery, setDebouncedQuery] = useState("");
  const [offset, setOffset] = useState(0);
  const [instruments, setInstruments] = useState<Instrument[]>([]);
  const [stats, setStats] = useState<InstrumentStats | null>(null);
  const [providers, setProviders] = useState<Array<Record<string, unknown>>>([]);
  const [syncing, setSyncing] = useState(false);
  const [syncMsg, setSyncMsg] = useState<string | null>(null);
  const [syncErr, setSyncErr] = useState<string | null>(null);

  useEffect(() => {
    const timer = setTimeout(() => {
      setDebouncedQuery(query.trim());
      setOffset(0);
    }, 250);
    return () => clearTimeout(timer);
  }, [query]);

  function loadInstrumentsAndStats() {
    fetchInstruments(exchange || undefined, debouncedQuery, offset, PAGE_SIZE)
      .then(setInstruments)
      .catch(() => {});
    fetchInstrumentStats().then(setStats).catch(() => {});
  }

  useEffect(() => {
    loadInstrumentsAndStats();
  }, [exchange, debouncedQuery, offset]);

  useEffect(() => {
    apiRequest<Array<Record<string, unknown>>>("/market-data/providers/health")
      .then(setProviders)
      .catch(() => {});
  }, []);

  async function handleSyncAll() {
    setSyncing(true);
    setSyncMsg(null);
    setSyncErr(null);
    try {
      const res = await syncNseBseInstruments();
      setSyncMsg(
        `Synced NSE (${res.nse_fetched.toLocaleString()}) & BSE (${res.bse_fetched.toLocaleString()}): ` +
          `${res.inserted.toLocaleString()} new, ${res.updated.toLocaleString()} updated.` +
          (res.errors.length > 0 ? ` Warnings: ${res.errors.join("; ")}` : "")
      );
      setOffset(0);
      loadInstrumentsAndStats();
    } catch (e) {
      setSyncErr(e instanceof Error ? e.message : "Failed to sync NSE/BSE instruments");
    } finally {
      setSyncing(false);
    }
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title="Market & Instrument Master"
        subtitle="NSE, BSE, and MCX universe with provider health and freshness transparency"
        actions={
          <div className="flex flex-wrap items-center gap-2">
            <button
              onClick={handleSyncAll}
              disabled={syncing}
              className="rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-500 disabled:opacity-50"
            >
              {syncing ? "Syncing NSE & BSE..." : "Sync All NSE & BSE Stocks"}
            </button>
            <DataStatusBadge />
          </div>
        }
      />

      {syncMsg && (
        <div className="rounded-xl border border-emerald-800/60 bg-emerald-950/40 px-4 py-2.5 text-xs text-emerald-200">
          {syncMsg}
        </div>
      )}
      {syncErr && (
        <div className="rounded-xl border border-rose-800/60 bg-rose-950/40 px-4 py-2.5 text-xs text-rose-200">
          {syncErr}
        </div>
      )}

      {stats && (
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-4 text-xs">
          <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-3">
            <div className="text-slate-400">Total Listed Instruments</div>
            <div className="mt-1 text-lg font-bold text-white">{stats.total.toLocaleString("en-IN")}</div>
          </div>
          {["NSE", "BSE", "MCX"].map((ex) => (
            <div key={ex} className="rounded-xl border border-slate-800 bg-slate-900/60 p-3">
              <div className="text-slate-400">{ex} Universe</div>
              <div className="mt-1 text-lg font-bold text-indigo-300">
                {(stats.by_exchange[ex] ?? 0).toLocaleString("en-IN")}
              </div>
            </div>
          ))}
        </div>
      )}

      <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
        {providers.map((p) => (
          <div key={String(p.name)} className="rounded-xl border border-slate-800 bg-slate-900/60 p-3 text-xs">
            <div className="font-semibold text-white">{String(p.name)}</div>
            <div className="mt-1 text-amber-300">Status: {String(p.status)}</div>
            <div className="mt-1 text-slate-400">{String(p.message)}</div>
          </div>
        ))}
      </div>

      <div className="flex flex-wrap items-center justify-between gap-3 text-xs">
        <div className="flex flex-wrap gap-2">
          {["", "NSE", "BSE", "MCX"].map((ex) => (
            <button
              key={ex || "ALL"}
              onClick={() => {
                setExchange(ex);
                setOffset(0);
              }}
              className={`rounded-lg px-3 py-1.5 ${
                exchange === ex ? "bg-blue-600 text-white" : "bg-slate-900 text-slate-300 border border-slate-800"
              }`}
            >
              {ex || "All Exchanges"}
            </button>
          ))}
        </div>
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Search symbol or company name (e.g., RELIANCE, TCS, HDFCBANK)..."
          className="w-full max-w-sm rounded-lg border border-slate-700 bg-slate-950 px-3 py-1.5 text-white placeholder-slate-500"
        />
      </div>

      <div className="overflow-x-auto rounded-xl border border-slate-800 bg-slate-900/60">
        <table className="w-full text-left text-xs">
          <thead className="border-b border-slate-800 text-slate-400">
            <tr>
              <th className="px-4 py-3">Canonical</th>
              <th className="px-4 py-3">Name</th>
              <th className="px-4 py-3">Exchange</th>
              <th className="px-4 py-3">Type</th>
              <th className="px-4 py-3">Sector</th>
              <th className="px-4 py-3">Lot Size</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/70">
            {instruments.map((inst) => (
              <tr key={inst.id}>
                <td className="px-4 py-2.5 font-semibold text-white">{inst.canonical_symbol}</td>
                <td className="px-4 py-2.5 text-slate-300">{inst.name}</td>
                <td className="px-4 py-2.5">{inst.exchange}</td>
                <td className="px-4 py-2.5">{inst.instrument_type}</td>
                <td className="px-4 py-2.5">{inst.sector}</td>
                <td className="px-4 py-2.5">{inst.lot_size}</td>
              </tr>
            ))}
            {instruments.length === 0 && (
              <tr>
                <td colSpan={6} className="px-4 py-6 text-center text-slate-400">
                  No instruments matched this filter.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      <div className="flex items-center justify-between text-xs text-slate-400">
        <span>
          Showing {instruments.length > 0 ? offset + 1 : 0} – {offset + instruments.length}
        </span>
        <div className="flex gap-2">
          <button
            onClick={() => setOffset((o) => Math.max(0, o - PAGE_SIZE))}
            disabled={offset === 0}
            className="rounded-lg border border-slate-800 bg-slate-900 px-3 py-1.5 text-slate-200 disabled:opacity-40"
          >
            Previous
          </button>
          <button
            onClick={() => setOffset((o) => o + PAGE_SIZE)}
            disabled={instruments.length < PAGE_SIZE}
            className="rounded-lg border border-slate-800 bg-slate-900 px-3 py-1.5 text-slate-200 disabled:opacity-40"
          >
            Next
          </button>
        </div>
      </div>
    </div>
  );
}
