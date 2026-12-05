"use client";

import { useState } from "react";
import { BacktestResultsPanel } from "@/components/backtesting/backtest_results";
import { PerformanceChart } from "@/components/backtesting/performance_chart";
import { StrategyForm } from "@/components/backtesting/strategy_form";
import { PageHeader } from "@/components/layout/page_header";
import { apiRequest } from "@/services/api_client";
import { BacktestResponse } from "@/types/backtest";

export default function BacktestingPage() {
  const [symbol, setSymbol] = useState("NSE:RELIANCE");
  const [fastEma, setFastEma] = useState(9);
  const [slowEma, setSlowEma] = useState(21);
  const [stopLossPct, setStopLossPct] = useState(4);
  const [targetPct, setTargetPct] = useState(8);
  const [loading, setLoading] = useState(false);
  const [data, setData] = useState<BacktestResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function run() {
    setLoading(true);
    setError(null);
    try {
      const res = await apiRequest<BacktestResponse>("/backtesting/run", {
        method: "POST",
        body: JSON.stringify({
          canonical_symbol: symbol,
          strategy_config: { fast_ema: fastEma, slow_ema: slowEma, stop_loss_pct: stopLossPct, target_pct: targetPct },
        }),
      });
      setData(res);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Backtest failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-6">
      <PageHeader title="Strategy Backtesting" subtitle="Look-ahead-free simulation with Indian STT/brokerage, slippage, walk-forward & Monte Carlo" />
      <StrategyForm
        symbol={symbol}
        fastEma={fastEma}
        slowEma={slowEma}
        stopLossPct={stopLossPct}
        targetPct={targetPct}
        onChange={(f, v) => {
          if (f === "symbol") setSymbol(String(v).toUpperCase());
          if (f === "fastEma") setFastEma(Number(v));
          if (f === "slowEma") setSlowEma(Number(v));
          if (f === "stopLossPct") setStopLossPct(Number(v));
          if (f === "targetPct") setTargetPct(Number(v));
        }}
        onRun={run}
        loading={loading}
      />
      {error && <div className="text-xs text-rose-400">{error}</div>}
      {data && (
        <>
          <BacktestResultsPanel data={data} />
          <PerformanceChart curve={data.equity_curve} />
        </>
      )}
    </div>
  );
}
