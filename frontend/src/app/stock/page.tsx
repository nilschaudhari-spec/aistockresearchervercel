"use client";

import { useEffect, useState } from "react";
import { CandlestickChart } from "@/components/charts/candlestick_chart";
import { ChartToolbar } from "@/components/charts/chart_toolbar";
import { IndicatorChart } from "@/components/charts/indicator_chart";
import { NewsOverlay } from "@/components/charts/news_overlay";
import { PatternOverlay } from "@/components/charts/pattern_overlay";
import { VolumeChart } from "@/components/charts/volume_chart";
import { DataStatusBadge } from "@/components/common/data_status";
import { PageHeader } from "@/components/layout/page_header";
import { ResearchReportView } from "@/components/research/research_report";
import { useMarketData } from "@/hooks/use_market_data";
import { useResearch } from "@/hooks/use_research";
import { apiRequest } from "@/services/api_client";
import { fetchPatterns } from "@/services/market_service";
import { formatINR, formatPct } from "@/utils/formatters";

export default function StockPage() {
  const [symbol, setSymbol] = useState("NSE:RELIANCE");
  const [timeframe, setTimeframe] = useState("1D");
  const { candles, freshness, technicals, quote, loading, refreshing, error, refreshLive } =
    useMarketData(symbol, timeframe);
  const { report, loading: researchLoading, triggerResearch } = useResearch();
  const [patterns, setPatterns] = useState<Array<Record<string, unknown>>>([]);
  const [news, setNews] = useState<Array<Record<string, unknown>>>([]);

  useEffect(() => {
    fetchPatterns(symbol, timeframe)
      .then((res) => {
        const all = [
          ...((res.breakouts as Array<Record<string, unknown>>) || []),
          ...((res.chart_patterns as Array<Record<string, unknown>>) || []),
          ...((res.candlestick_patterns as Array<Record<string, unknown>>) || []),
        ];
        setPatterns(all);
      })
      .catch(() => setPatterns([]));

    apiRequest<{ articles: Array<Record<string, unknown>> }>(`/news?symbol=${encodeURIComponent(symbol)}`)
      .then((res) => setNews(res.articles))
      .catch(() => setNews([]));
  }, [symbol, timeframe]);

  const series = (technicals?.series as Record<string, Array<number | null>>) || {};

  return (
    <div className="space-y-4">
      <PageHeader
        title="Stock Technical, Pattern & Research Workspace"
        subtitle="Real NSE/BSE/MCX market OHLCV, live quote streaming, indicators, patterns & AI report"
        actions={<DataStatusBadge freshness={freshness} />}
      />

      {quote && (
        <div className="grid grid-cols-2 gap-3 rounded-xl border border-slate-800 bg-slate-900/70 p-4 text-xs sm:grid-cols-5">
          <div>
            <div className="text-[11px] text-slate-400">Live Price</div>
            <div className="mt-0.5 text-lg font-bold text-white">{formatINR(quote.last_price)}</div>
          </div>
          <div>
            <div className="text-[11px] text-slate-400">Change</div>
            <div className={`mt-0.5 text-sm font-semibold ${quote.change >= 0 ? "text-emerald-400" : "text-rose-400"}`}>
              {quote.change >= 0 ? "+" : ""}{quote.change.toFixed(2)} ({formatPct(quote.change_pct)})
            </div>
          </div>
          <div>
            <div className="text-[11px] text-slate-400">Prev Close</div>
            <div className="mt-0.5 font-mono text-slate-200">{formatINR(quote.prev_close)}</div>
          </div>
          <div>
            <div className="text-[11px] text-slate-400">Volume</div>
            <div className="mt-0.5 font-mono text-slate-200">{quote.volume.toLocaleString("en-IN")}</div>
          </div>
          <div>
            <div className="text-[11px] text-slate-400">Feed Source</div>
            <div className="mt-0.5 font-medium text-indigo-300">{quote.freshness.provider}</div>
          </div>
        </div>
      )}

      <div className="flex flex-wrap gap-2 text-xs">
        <input
          value={symbol}
          onChange={(e) => setSymbol(e.target.value.toUpperCase())}
          className="rounded border border-slate-700 bg-slate-900 px-3 py-1.5 text-white"
        />
        <button
          disabled={refreshing}
          onClick={refreshLive}
          className="rounded bg-emerald-600 px-3.5 py-1.5 font-semibold text-white hover:bg-emerald-500 disabled:opacity-50"
        >
          {refreshing ? "Refreshing..." : "Refresh Live Quote"}
        </button>
        <button
          disabled={researchLoading}
          onClick={() => triggerResearch(symbol, `Full research analysis for ${symbol}`, timeframe)}
          className="rounded bg-blue-600 px-4 py-1.5 font-semibold text-white hover:bg-blue-500 disabled:opacity-50"
        >
          {researchLoading ? "Generating Report..." : "Generate AI Research Report"}
        </button>
      </div>
      <ChartToolbar symbol={symbol} timeframe={timeframe} onTimeframeChange={setTimeframe} />
      {loading && <div className="text-xs text-slate-400">Loading chart data...</div>}
      {error && <div className="text-xs text-rose-400">{error}</div>}
      <CandlestickChart candles={candles} />
      <VolumeChart candles={candles} />
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        {series.rsi_14 && <IndicatorChart title="RSI (14)" values={series.rsi_14} color="#f59e0b" />}
        {series.macd && <IndicatorChart title="MACD" values={series.macd} color="#38bdf8" />}
      </div>
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <PatternOverlay patterns={patterns} />
        <NewsOverlay articles={news} />
      </div>
      {report && <ResearchReportView report={report} />}
    </div>
  );
}
