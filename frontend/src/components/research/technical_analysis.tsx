function fmtNum(val: unknown, digits = 2): string {
  if (typeof val !== "number" || !Number.isFinite(val)) return "—";
  return val.toLocaleString("en-IN", { maximumFractionDigits: digits, minimumFractionDigits: digits });
}

interface TechnicalAnalysisPanelProps {
  data: Record<string, unknown>;
  indicators?: Record<string, unknown>;
  support?: number[];
  resistance?: number[];
  candlestickPatterns?: Array<Record<string, unknown>>;
  chartPatterns?: Array<Record<string, unknown>>;
  volume?: Record<string, unknown>;
  relativeStrength?: Record<string, unknown>;
}

export function TechnicalAnalysisPanel({
  data,
  indicators,
  support = [],
  resistance = [],
  candlestickPatterns = [],
  chartPatterns = [],
  volume,
  relativeStrength,
}: TechnicalAnalysisPanelProps) {
  const trend = String(data.trend ?? "neutral").toLowerCase();
  const momentum = String(data.momentum ?? "neutral").toLowerCase();
  const score = typeof data.technical_score === "number" ? data.technical_score : null;
  const summary = data.summary ? String(data.summary) : "";

  const trendBadgeClass =
    trend === "bullish"
      ? "border-emerald-700/60 bg-emerald-950/50 text-emerald-300"
      : trend === "bearish"
        ? "border-rose-700/60 bg-rose-950/50 text-rose-300"
        : "border-amber-700/60 bg-amber-950/50 text-amber-300";

  const indicatorMetrics: Array<{ label: string; value: string }> = indicators
    ? [
        { label: "RSI (14)", value: fmtNum(indicators.rsi_14) },
        { label: "MACD / Signal", value: `${fmtNum(indicators.macd)} / ${fmtNum(indicators.macd_signal)}` },
        { label: "ADX (14)", value: fmtNum(indicators.adx_14) },
        { label: "Supertrend", value: `${fmtNum(indicators.supertrend)} (${String(indicators.supertrend_direction ?? "—")})` },
        { label: "SMA 20 / 50 / 200", value: `${fmtNum(indicators.sma_20)} / ${fmtNum(indicators.sma_50)} / ${fmtNum(indicators.sma_200)}` },
        { label: "Bollinger (L / U)", value: `${fmtNum(indicators.bb_lower)} – ${fmtNum(indicators.bb_upper)}` },
        { label: "ATR (14)", value: fmtNum(indicators.atr_14) },
        { label: "VWAP", value: fmtNum(indicators.vwap) },
      ]
    : [];

  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs">
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
        <h3 className="text-sm font-semibold text-white">Technical Analysis</h3>
        <div className="flex flex-wrap items-center gap-2">
          <span className={`rounded-full border px-2.5 py-0.5 font-medium capitalize ${trendBadgeClass}`}>
            Trend: {trend}
          </span>
          <span className="rounded-full border border-slate-700 bg-slate-800/80 px-2.5 py-0.5 capitalize text-slate-200">
            Momentum: {momentum}
          </span>
          {score !== null && (
            <span className="rounded-full border border-indigo-700/60 bg-indigo-950/50 px-2.5 py-0.5 font-semibold text-indigo-300">
              Score: {fmtNum(score, 0)} / 100
            </span>
          )}
        </div>
      </div>

      {summary && <p className="mb-3 rounded-lg bg-slate-950/60 p-2.5 leading-relaxed text-slate-300">{summary}</p>}

      {(support.length > 0 || resistance.length > 0) && (
        <div className="mb-3 grid grid-cols-1 gap-2 sm:grid-cols-2">
          <div className="rounded-lg border border-emerald-900/40 bg-emerald-950/20 p-2.5">
            <div className="text-[11px] font-medium text-emerald-300">Support Levels</div>
            <div className="mt-1 flex flex-wrap gap-1.5">
              {support.length > 0 ? (
                support.slice(0, 4).map((lvl, idx) => (
                  <span key={idx} className="rounded bg-emerald-900/40 px-2 py-0.5 font-mono text-emerald-200">
                    ₹{fmtNum(lvl)}
                  </span>
                ))
              ) : (
                <span className="text-slate-400">—</span>
              )}
            </div>
          </div>
          <div className="rounded-lg border border-rose-900/40 bg-rose-950/20 p-2.5">
            <div className="text-[11px] font-medium text-rose-300">Resistance Levels</div>
            <div className="mt-1 flex flex-wrap gap-1.5">
              {resistance.length > 0 ? (
                resistance.slice(0, 4).map((lvl, idx) => (
                  <span key={idx} className="rounded bg-rose-900/40 px-2 py-0.5 font-mono text-rose-200">
                    ₹{fmtNum(lvl)}
                  </span>
                ))
              ) : (
                <span className="text-slate-400">—</span>
              )}
            </div>
          </div>
        </div>
      )}

      {indicatorMetrics.length > 0 && (
        <div className="mb-3 grid grid-cols-2 gap-2 sm:grid-cols-4">
          {indicatorMetrics.map((m) => (
            <div key={m.label} className="rounded-lg border border-slate-800 bg-slate-950/50 p-2">
              <div className="text-[11px] text-slate-400">{m.label}</div>
              <div className="mt-0.5 font-mono font-medium text-slate-100">{m.value}</div>
            </div>
          ))}
        </div>
      )}

      {(volume || relativeStrength) && (
        <div className="mb-3 grid grid-cols-2 gap-2">
          {volume && (
            <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-2">
              <div className="text-[11px] text-slate-400">Relative Volume</div>
              <div className="mt-0.5 font-medium text-slate-100">
                {fmtNum(volume.relative_volume)}x {volume.confirmed ? "• Volume Confirmed" : "• Normal Volume"}
              </div>
            </div>
          )}
          {relativeStrength && (
            <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-2">
              <div className="text-[11px] text-slate-400">Relative Strength</div>
              <div className="mt-0.5 font-medium text-slate-100">
                {relativeStrength.rs_ratio !== undefined
                  ? `Ratio ${fmtNum(relativeStrength.rs_ratio)}`
                  : String(relativeStrength.status ?? "Measured")}
              </div>
            </div>
          )}
        </div>
      )}

      {(candlestickPatterns.length > 0 || chartPatterns.length > 0) && (
        <div className="space-y-1.5 border-t border-slate-800 pt-2.5">
          <div className="text-[11px] font-medium text-slate-400">Detected Patterns</div>
          <div className="flex flex-wrap gap-1.5">
            {[...candlestickPatterns, ...chartPatterns].slice(0, 8).map((p, idx) => (
              <span
                key={idx}
                className="rounded-md border border-slate-700 bg-slate-800/80 px-2 py-1 text-[11px] text-slate-200"
              >
                {String(p.pattern_name ?? p.name ?? "Pattern")} • {String(p.direction ?? "neutral")}
                {typeof p.confidence === "number" ? ` (${Math.round(p.confidence * 100)}%)` : ""}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
