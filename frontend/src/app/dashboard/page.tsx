"use client";

import { useCallback, useEffect, useState } from "react";
import { AgentActivity } from "@/components/dashboard/agent_activity";
import { MarketBreadth } from "@/components/dashboard/market_breadth";
import { MarketOverview } from "@/components/dashboard/market_overview";
import { NewsSummary } from "@/components/dashboard/news_summary";
import { ScannerSummary } from "@/components/dashboard/scanner_summary";
import { SectorHeatmap } from "@/components/dashboard/sector_heatmap";
import { PageHeader } from "@/components/layout/page_header";
import { apiRequest } from "@/services/api_client";
import { runScanner } from "@/services/scanner_service";
import { ScannerResultItem } from "@/types/scanner";

interface QuoteResp {
  canonical_symbol: string;
  last_price: number;
  change_pct: number;
}

const TRACKED_QUOTES: Array<[string, string]> = [
  ["Nifty 50", "NSE:NIFTY50"],
  ["Bank Nifty", "NSE:BANKNIFTY"],
  ["Sensex", "BSE:SENSEX"],
  ["Reliance", "NSE:RELIANCE"],
  ["TCS", "NSE:TCS"],
  ["HDFC Bank", "NSE:HDFCBANK"],
  ["Infosys", "NSE:INFY"],
  ["MCX Gold", "MCX:GOLD"],
];

export default function DashboardPage() {
  const [indices, setIndices] = useState<Array<{ name: string; symbol: string; price: number; changePct: number }>>([]);
  const [sectors, setSectors] = useState<Array<{ sector: string; changePct: number }>>([]);
  const [regimeLabel, setRegimeLabel] = useState<string>("Not computed");
  const [advances, setAdvances] = useState(0);
  const [declines, setDeclines] = useState(0);
  const [scanItems, setScanItems] = useState<ScannerResultItem[]>([]);
  const [news, setNews] = useState<Array<Record<string, unknown>>>([]);
  const [workflows, setWorkflows] = useState<Array<Record<string, unknown>>>([]);
  const [lastUpdated, setLastUpdated] = useState<string | null>(null);
  const [syncing, setSyncing] = useState(false);

  const loadQuotes = useCallback(() => {
    Promise.allSettled(
      TRACKED_QUOTES.map(async ([name, symbol]) => {
        const q = await apiRequest<QuoteResp>(`/market-data/quote/${encodeURIComponent(symbol)}`);
        return { name, symbol, price: q.last_price, changePct: q.change_pct };
      })
    ).then((results) => {
      const loaded = results
        .filter(
          (r): r is PromiseFulfilledResult<{ name: string; symbol: string; price: number; changePct: number }> =>
            r.status === "fulfilled"
        )
        .map((r) => r.value);
      if (loaded.length > 0) {
        setIndices(loaded);
        setLastUpdated(new Date().toLocaleTimeString("en-IN"));
      }
    });
  }, []);

  useEffect(() => {
    loadQuotes();

    apiRequest<{
      regime: string;
      breadth: { advances: number; declines: number };
      top_sectors: Array<{ sector: string; avg_return_pct: number }>;
    }>("/market-data/regime")
      .then((reg) => {
        setRegimeLabel(reg.regime);
        setAdvances(reg.breadth.advances);
        setDeclines(reg.breadth.declines);
        setSectors(reg.top_sectors.map((s) => ({ sector: s.sector, changePct: s.avg_return_pct })));
      })
      .catch(() => {});

    runScanner({ filters: { timeframe: "1D" }, page: 1, page_size: 10 })
      .then((res) => setScanItems(res.results))
      .catch(() => {});
    apiRequest<{ articles: Array<Record<string, unknown>> }>("/news")
      .then((res) => setNews(res.articles))
      .catch(() => {});
    apiRequest<Array<Record<string, unknown>>>("/agents/workflows")
      .then(setWorkflows)
      .catch(() => {});

    // Auto-refresh live quotes every 15s + listen to WebSocket stream
    const interval = setInterval(loadQuotes, 15000);
    const wsBase = process.env.NEXT_PUBLIC_WS_URL || "ws://localhost:8000/ws";
    let ws: WebSocket | null = null;
    try {
      ws = new WebSocket(`${wsBase}/market`);
      ws.onmessage = (evt) => {
        try {
          const msg = JSON.parse(evt.data) as { type?: string; quotes?: QuoteResp[] };
          if (msg.type === "quote_update" && Array.isArray(msg.quotes)) {
            const bySym = new Map(msg.quotes.map((q) => [q.canonical_symbol, q]));
            setIndices((prev) => {
              if (prev.length === 0) return prev;
              return prev.map((item) => {
                const upd = bySym.get(item.symbol);
                return upd ? { ...item, price: upd.last_price, changePct: upd.change_pct } : item;
              });
            });
            setLastUpdated(new Date().toLocaleTimeString("en-IN"));
          }
        } catch {
          // ignore malformed ws message
        }
      };
    } catch {
      // WebSocket optional
    }

    return () => {
      clearInterval(interval);
      if (ws && ws.readyState === WebSocket.OPEN) ws.close();
    };
  }, [loadQuotes]);

  async function refreshTrackedNow() {
    setSyncing(true);
    try {
      await apiRequest("/market-data/refresh-tracked", { method: "POST" });
      loadQuotes();
    } catch {
      loadQuotes();
    } finally {
      setSyncing(false);
    }
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title="Indian Market Intelligence Dashboard"
        subtitle={`NSE · BSE · MCX real-time quotes, regime (${regimeLabel}), breadth, scanner & AI workflows${lastUpdated ? ` · Updated ${lastUpdated}` : ""}`}
        actions={
          <button
            onClick={refreshTrackedNow}
            disabled={syncing}
            className="rounded-lg bg-emerald-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-emerald-500 disabled:opacity-50"
          >
            {syncing ? "Refreshing..." : "Refresh Live Prices"}
          </button>
        }
      />
      {indices.length > 0 ? (
        <MarketOverview indices={indices} />
      ) : (
        <div className="rounded-xl border border-dashed border-slate-800 bg-slate-900/40 p-4 text-xs text-slate-400">
          Sign in at /login to load real-time NSE, BSE & MCX quotes and market regime telemetry.
        </div>
      )}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <MarketBreadth advances={advances} declines={declines} />
        <SectorHeatmap sectors={sectors} />
        <ScannerSummary items={scanItems} />
        <NewsSummary articles={news} />
      </div>
      <AgentActivity workflows={workflows} />
    </div>
  );
}
