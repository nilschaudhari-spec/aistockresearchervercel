import { apiRequest } from "@/services/api_client";
import { CandleBar, DataFreshness, Instrument } from "@/types/market";

export interface InstrumentStats {
  total: number;
  by_exchange: Record<string, number>;
}

export interface InstrumentSyncResponse {
  nse_fetched: number;
  bse_fetched: number;
  inserted: number;
  updated: number;
  errors: string[];
}

export async function fetchInstruments(exchange?: string, query = "", offset = 0, limit = 100) {
  const params = new URLSearchParams();
  if (exchange) params.set("exchange", exchange);
  if (query) params.set("q", query);
  params.set("offset", String(offset));
  params.set("limit", String(limit));
  return apiRequest<Instrument[]>(`/instruments?${params.toString()}`);
}

export async function fetchInstrumentStats() {
  return apiRequest<InstrumentStats>("/instruments/stats");
}

export async function syncNseBseInstruments() {
  return apiRequest<InstrumentSyncResponse>("/instruments/sync-nse-bse", {
    method: "POST",
  });
}

export async function fetchCandles(symbol: string, timeframe = "1D") {
  return apiRequest<{
    canonical_symbol: string;
    timeframe: string;
    count: number;
    freshness: DataFreshness;
    candles: CandleBar[];
  }>(`/market-data/candles/${encodeURIComponent(symbol)}?timeframe=${timeframe}`);
}

export async function fetchTechnicals(symbol: string, timeframe = "1D") {
  return apiRequest<Record<string, unknown>>(
    `/technical-analysis/${encodeURIComponent(symbol)}?timeframe=${timeframe}`
  );
}

export async function fetchPatterns(symbol: string, timeframe = "1D") {
  return apiRequest<Record<string, unknown>>(
    `/patterns/${encodeURIComponent(symbol)}?timeframe=${timeframe}`
  );
}
