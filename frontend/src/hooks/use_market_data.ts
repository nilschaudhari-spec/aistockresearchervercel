import { useCallback, useEffect, useState } from "react";
import { apiRequest } from "@/services/api_client";
import { fetchCandles, fetchTechnicals } from "@/services/market_service";
import { CandleBar, DataFreshness } from "@/types/market";

export interface LiveQuote {
  canonical_symbol: string;
  last_price: number;
  prev_close: number;
  change: number;
  change_pct: number;
  volume: number;
  freshness: DataFreshness;
}

export function useMarketData(symbol: string, timeframe = "1D") {
  const [candles, setCandles] = useState<CandleBar[]>([]);
  const [freshness, setFreshness] = useState<DataFreshness | null>(null);
  const [technicals, setTechnicals] = useState<Record<string, unknown> | null>(null);
  const [quote, setQuote] = useState<LiveQuote | null>(null);
  const [loading, setLoading] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadAll = useCallback(async () => {
    if (!symbol) return;
    setLoading(true);
    setError(null);
    try {
      const [cRes, tRes] = await Promise.all([
        fetchCandles(symbol, timeframe),
        fetchTechnicals(symbol, timeframe),
      ]);
      setCandles(cRes.candles);
      setFreshness(cRes.freshness);
      setTechnicals(tRes);
      apiRequest<LiveQuote>(`/market-data/quote/${encodeURIComponent(symbol)}`)
        .then(setQuote)
        .catch(() => {});
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load market data");
    } finally {
      setLoading(false);
    }
  }, [symbol, timeframe]);

  useEffect(() => {
    loadAll();
  }, [loadAll]);

  // Real-time quote auto-refresh (15s) + WebSocket stream updates
  useEffect(() => {
    if (!symbol) return;
    const interval = setInterval(() => {
      apiRequest<LiveQuote>(`/market-data/quote/${encodeURIComponent(symbol)}`)
        .then((q) => {
          setQuote(q);
          setFreshness(q.freshness);
        })
        .catch(() => {});
    }, 15000);

    const wsBase = process.env.NEXT_PUBLIC_WS_URL || "ws://localhost:8000/ws";
    let ws: WebSocket | null = null;
    try {
      ws = new WebSocket(`${wsBase}/market`);
      ws.onmessage = (evt) => {
        try {
          const msg = JSON.parse(evt.data) as { type?: string; quotes?: LiveQuote[] };
          if (msg.type === "quote_update" && Array.isArray(msg.quotes)) {
            const matched = msg.quotes.find((q) => q.canonical_symbol === symbol);
            if (matched) {
              setQuote(matched);
              setFreshness(matched.freshness);
            }
          }
        } catch {
          // ignore malformed ws frame
        }
      };
    } catch {
      // WebSocket optional fallback
    }

    return () => {
      clearInterval(interval);
      if (ws && ws.readyState === WebSocket.OPEN) ws.close();
    };
  }, [symbol]);

  const refreshLive = useCallback(async () => {
    if (!symbol) return;
    setRefreshing(true);
    try {
      await apiRequest(`/market-data/refresh/${encodeURIComponent(symbol)}?timeframe=${timeframe}`, {
        method: "POST",
      });
      await loadAll();
    } finally {
      setRefreshing(false);
    }
  }, [symbol, timeframe, loadAll]);

  return { candles, freshness, technicals, quote, loading, refreshing, error, refreshLive };
}
