import { FundamentalAnalysisPanel } from "@/components/research/fundamental_analysis";
import { NewsAnalysisPanel } from "@/components/research/news_analysis";
import { ResearchScoreCard } from "@/components/research/research_score";
import { RiskAnalysisPanel } from "@/components/research/risk_analysis";
import { TechnicalAnalysisPanel } from "@/components/research/technical_analysis";

export function ResearchReportView({ report }: { report: Record<string, unknown> }) {
  const freshness = (report["4_data_freshness"] as Record<string, unknown>) || {};
  const regime = (report["5_market_regime"] as Record<string, unknown>) || {};
  const derivatives = (report["17_derivatives"] as Record<string, unknown>) || {};
  const oiSummary = (derivatives.oi_summary as Record<string, unknown>) || {};
  const backtest = (report["18_historical_analysis"] as Record<string, unknown>) || {};
  const entryScenarios = Array.isArray(report["24_potential_entry_scenarios"])
    ? (report["24_potential_entry_scenarios"] as unknown[])
    : [];
  const stopScenarios = Array.isArray(report["25_stop_loss_scenarios"])
    ? (report["25_stop_loss_scenarios"] as unknown[])
    : [];
  const targetScenarios = Array.isArray(report["26_target_scenarios"])
    ? (report["26_target_scenarios"] as unknown[])
    : [];
  const scoreBreakdown = (report["scoring_breakdown"] as Record<string, unknown>) || {};
  const sources = Array.isArray(report["34_sources"]) ? (report["34_sources"] as string[]) : [];
  const contradictions = Array.isArray(report["30_contradictory_evidence"])
    ? (report["30_contradictory_evidence"] as string[])
    : [];

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-slate-800 bg-slate-900/70 px-4 py-3 text-xs">
        <div className="flex flex-wrap items-center gap-2">
          <span className="text-sm font-bold text-white">{String(report["1_instrument"] ?? "Instrument")}</span>
          {report["2_exchange"] ? (
            <span className="rounded bg-indigo-950/70 px-2 py-0.5 font-medium text-indigo-300">
              {String(report["2_exchange"])}
            </span>
          ) : null}
          {regime.regime ? (
            <span className="rounded border border-slate-700 bg-slate-800/70 px-2 py-0.5 capitalize text-slate-200">
              Regime: {String(regime.regime).replace(/_/g, " ")}
            </span>
          ) : null}
        </div>
        <div className="flex flex-wrap items-center gap-3 text-slate-400">
          {freshness.provider ? (
            <span>
              Feed: <span className="text-slate-200">{String(freshness.provider)}</span>
              {freshness.is_delayed ? " (Delayed)" : " (Live/Synced)"}
            </span>
          ) : null}
          {report["3_data_timestamp"] ? <span>As of {String(report["3_data_timestamp"])}</span> : null}
        </div>
      </div>

      <ResearchScoreCard
        researchScore={Number(report["31_research_score"] ?? 50)}
        riskScore={Number(report["32_risk_score"] ?? 50)}
      />

      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        <div className="rounded-xl border border-emerald-800/40 bg-emerald-950/20 p-4 text-xs">
          <div className="font-semibold text-emerald-300">Bullish Case</div>
          <p className="mt-1 text-slate-200">{String(report["21_bullish_case"] ?? "")}</p>
        </div>
        <div className="rounded-xl border border-rose-800/40 bg-rose-950/20 p-4 text-xs">
          <div className="font-semibold text-rose-300">Bearish Case</div>
          <p className="mt-1 text-slate-200">{String(report["22_bearish_case"] ?? "")}</p>
        </div>
        <div className="rounded-xl border border-slate-700 bg-slate-900/60 p-4 text-xs">
          <div className="font-semibold text-slate-300">Neutral Case</div>
          <p className="mt-1 text-slate-200">{String(report["23_neutral_case"] ?? "")}</p>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <TechnicalAnalysisPanel
          data={(report["6_technical_analysis"] as Record<string, unknown>) || {}}
          indicators={(report["7_indicator_analysis"] as Record<string, unknown>) || undefined}
          support={Array.isArray(report["10_support"]) ? (report["10_support"] as number[]) : []}
          resistance={Array.isArray(report["11_resistance"]) ? (report["11_resistance"] as number[]) : []}
          candlestickPatterns={
            Array.isArray(report["8_candlestick_patterns"])
              ? (report["8_candlestick_patterns"] as Array<Record<string, unknown>>)
              : []
          }
          chartPatterns={
            Array.isArray(report["9_chart_patterns"])
              ? (report["9_chart_patterns"] as Array<Record<string, unknown>>)
              : []
          }
          volume={(report["12_volume"] as Record<string, unknown>) || undefined}
          relativeStrength={(report["13_relative_strength"] as Record<string, unknown>) || undefined}
        />
        <RiskAnalysisPanel data={(report["19_risk"] as Record<string, unknown>) || {}} />
        <FundamentalAnalysisPanel data={(report["14_fundamentals"] as Record<string, unknown>) || {}} />
        <NewsAnalysisPanel data={(report["15_news"] as Record<string, unknown>) || {}} />
      </div>

      {(Object.keys(derivatives).length > 0 || Object.keys(backtest).length > 0) && (
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
          {Object.keys(derivatives).length > 0 && (
            <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs">
              <h3 className="mb-2 text-sm font-semibold text-white">Derivatives & Option Chain Context</h3>
              <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">
                <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-2">
                  <div className="text-[11px] text-slate-400">Spot</div>
                  <div className="mt-0.5 font-mono font-semibold text-white">
                    {typeof derivatives.spot === "number" ? `₹${derivatives.spot.toFixed(2)}` : "—"}
                  </div>
                </div>
                <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-2">
                  <div className="text-[11px] text-slate-400">PCR (OI)</div>
                  <div className="mt-0.5 font-mono font-semibold text-indigo-300">
                    {typeof oiSummary.pcr_oi === "number" ? oiSummary.pcr_oi.toFixed(2) : "—"}
                  </div>
                </div>
                <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-2">
                  <div className="text-[11px] text-slate-400">Max Pain</div>
                  <div className="mt-0.5 font-mono font-semibold text-white">
                    {oiSummary.max_pain !== undefined ? `₹${String(oiSummary.max_pain)}` : "—"}
                  </div>
                </div>
                <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-2">
                  <div className="text-[11px] text-slate-400">OI Sentiment</div>
                  <div className="mt-0.5 font-semibold capitalize text-slate-200">
                    {String(oiSummary.oi_sentiment ?? "Neutral").replace(/_/g, " ")}
                  </div>
                </div>
              </div>
            </div>
          )}

          {Object.keys(backtest).length > 0 && (
            <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs">
              <h3 className="mb-2 text-sm font-semibold text-white">Historical Strategy Validation</h3>
              {backtest.total_trades !== undefined ? (
                <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">
                  <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-2">
                    <div className="text-[11px] text-slate-400">Return</div>
                    <div className="mt-0.5 font-mono font-semibold text-emerald-300">
                      {typeof backtest.total_return_pct === "number" ? `${backtest.total_return_pct.toFixed(2)}%` : "—"}
                    </div>
                  </div>
                  <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-2">
                    <div className="text-[11px] text-slate-400">Win Rate</div>
                    <div className="mt-0.5 font-mono font-semibold text-white">
                      {typeof backtest.win_rate_pct === "number" ? `${backtest.win_rate_pct.toFixed(1)}%` : "—"}
                    </div>
                  </div>
                  <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-2">
                    <div className="text-[11px] text-slate-400">Max Drawdown</div>
                    <div className="mt-0.5 font-mono font-semibold text-rose-300">
                      {typeof backtest.max_drawdown_pct === "number" ? `${backtest.max_drawdown_pct.toFixed(2)}%` : "—"}
                    </div>
                  </div>
                  <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-2">
                    <div className="text-[11px] text-slate-400">Sharpe / Trades</div>
                    <div className="mt-0.5 font-mono font-semibold text-white">
                      {typeof backtest.sharpe_ratio === "number" ? backtest.sharpe_ratio.toFixed(2) : "—"} ({String(backtest.total_trades)})
                    </div>
                  </div>
                </div>
              ) : (
                <p className="text-slate-400">{String(backtest.status ?? "Backtest summary unavailable")}</p>
              )}
            </div>
          )}
        </div>
      )}

      {(entryScenarios.length > 0 || stopScenarios.length > 0 || targetScenarios.length > 0 || Object.keys(scoreBreakdown).length > 0) && (
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
          {(entryScenarios.length > 0 || stopScenarios.length > 0 || targetScenarios.length > 0) && (
            <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs">
              <h3 className="mb-2 text-sm font-semibold text-white">Actionable Price Scenarios</h3>
              <div className="grid grid-cols-1 gap-2 sm:grid-cols-3">
                <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-2.5">
                  <div className="text-[11px] font-medium text-indigo-300">Entry Zones</div>
                  <ul className="mt-1 space-y-0.5 text-slate-200">
                    {entryScenarios.slice(0, 3).map((s, i) => (
                      <li key={i}>{typeof s === "object" && s !== null ? Object.values(s).join(" · ") : String(s)}</li>
                    ))}
                  </ul>
                </div>
                <div className="rounded-lg border border-rose-900/40 bg-rose-950/20 p-2.5">
                  <div className="text-[11px] font-medium text-rose-300">Stop Loss Zones</div>
                  <ul className="mt-1 space-y-0.5 text-rose-200">
                    {stopScenarios.slice(0, 3).map((s, i) => (
                      <li key={i}>{typeof s === "object" && s !== null ? Object.values(s).join(" · ") : String(s)}</li>
                    ))}
                  </ul>
                </div>
                <div className="rounded-lg border border-emerald-900/40 bg-emerald-950/20 p-2.5">
                  <div className="text-[11px] font-medium text-emerald-300">Target Zones</div>
                  <ul className="mt-1 space-y-0.5 text-emerald-200">
                    {targetScenarios.slice(0, 3).map((s, i) => (
                      <li key={i}>{typeof s === "object" && s !== null ? Object.values(s).join(" · ") : String(s)}</li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>
          )}

          {Object.keys(scoreBreakdown).length > 0 && (
            <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs">
              <h3 className="mb-2 text-sm font-semibold text-white">Research Score Breakdown</h3>
              <div className="grid grid-cols-2 gap-2 sm:grid-cols-3">
                {Object.entries(scoreBreakdown).map(([k, v]) => (
                  <div key={k} className="rounded-lg border border-slate-800 bg-slate-950/50 p-2">
                    <div className="text-[11px] capitalize text-slate-400">{k.replace(/_/g, " ")}</div>
                    <div className="mt-0.5 font-mono font-semibold text-white">
                      {typeof v === "number" ? v.toFixed(2) : String(v)}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs">
        <div className="font-semibold text-white">Supporting Evidence, Contradictions & Limitations</div>
        <ul className="mt-2 list-disc space-y-1 pl-4 text-slate-300">
          {((report["29_supporting_evidence"] as string[]) || []).slice(0, 6).map((e, i) => (
            <li key={i}>{e}</li>
          ))}
          {contradictions.map((c, i) => (
            <li key={`contra-${i}`} className="text-rose-300">
              {c}
            </li>
          ))}
          {((report["33_limitations"] as string[]) || []).map((l, i) => (
            <li key={`lim-${i}`} className="text-amber-300">
              {l}
            </li>
          ))}
        </ul>
        {sources.length > 0 && (
          <div className="mt-3 border-t border-slate-800 pt-2 text-[11px] text-slate-400">
            Sources: {sources.join(" • ")}
          </div>
        )}
      </div>
    </div>
  );
}
