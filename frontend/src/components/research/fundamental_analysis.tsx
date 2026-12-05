function fmtMetric(val: unknown, suffix = ""): string {
  if (typeof val !== "number" || !Number.isFinite(val)) return "—";
  return `${val.toLocaleString("en-IN", { maximumFractionDigits: 2 })}${suffix}`;
}

export function FundamentalAnalysisPanel({ data }: { data: Record<string, unknown> }) {
  const status = String(data.status ?? "available").toLowerCase();
  const ratios = (data.ratios as Record<string, unknown>) || {};
  const health = (data.health as Record<string, unknown>) || {};
  const valuation = (data.valuation as Record<string, unknown>) || {};
  const fundamentalScore = typeof data.fundamental_score === "number" ? data.fundamental_score : null;

  const isUnavailable =
    status === "unavailable" ||
    (Object.keys(ratios).length === 0 && Object.keys(health).length === 0 && fundamentalScore === null);

  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs">
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
        <h3 className="text-sm font-semibold text-white">Fundamentals</h3>
        <div className="flex items-center gap-2">
          {fundamentalScore !== null && (
            <span className="rounded-full border border-indigo-700/60 bg-indigo-950/50 px-2.5 py-0.5 font-semibold text-indigo-300">
              Score: {fmtMetric(fundamentalScore)} / 100
            </span>
          )}
          <span
            className={`rounded-full border px-2.5 py-0.5 font-medium capitalize ${
              isUnavailable
                ? "border-amber-700/60 bg-amber-950/40 text-amber-300"
                : "border-emerald-700/60 bg-emerald-950/40 text-emerald-300"
            }`}
          >
            {isUnavailable ? "Feed Unavailable" : "Analyzed"}
          </span>
        </div>
      </div>

      {isUnavailable ? (
        <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-3 text-slate-300">
          <p className="font-medium text-slate-200">Fundamental financial statements are not loaded yet.</p>
          <p className="mt-1 text-slate-400">
            Ingest company ratios or quarterly results in the <span className="text-indigo-300">Fundamentals</span>{" "}
            tab, or configure a fundamental data feed to include PE, ROE, Debt/Equity, and valuation metrics here.
          </p>
        </div>
      ) : (
        <div className="space-y-3">
          <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">
            <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-2">
              <div className="text-[11px] text-slate-400">P/E Ratio</div>
              <div className="mt-0.5 font-mono font-semibold text-white">{fmtMetric(ratios.pe_ratio)}</div>
            </div>
            <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-2">
              <div className="text-[11px] text-slate-400">P/B Ratio</div>
              <div className="mt-0.5 font-mono font-semibold text-white">{fmtMetric(ratios.pb_ratio)}</div>
            </div>
            <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-2">
              <div className="text-[11px] text-slate-400">ROE / ROCE</div>
              <div className="mt-0.5 font-mono font-semibold text-emerald-300">
                {fmtMetric(ratios.roe_pct, "%")} / {fmtMetric(ratios.roce_pct, "%")}
              </div>
            </div>
            <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-2">
              <div className="text-[11px] text-slate-400">Debt / Equity</div>
              <div className="mt-0.5 font-mono font-semibold text-white">{fmtMetric(ratios.debt_to_equity)}</div>
            </div>
            <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-2">
              <div className="text-[11px] text-slate-400">Rev Growth</div>
              <div className="mt-0.5 font-mono font-semibold text-white">{fmtMetric(ratios.revenue_growth_pct, "%")}</div>
            </div>
            <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-2">
              <div className="text-[11px] text-slate-400">Profit Margin</div>
              <div className="mt-0.5 font-mono font-semibold text-white">{fmtMetric(ratios.profit_margin_pct, "%")}</div>
            </div>
            <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-2">
              <div className="text-[11px] text-slate-400">Valuation</div>
              <div className="mt-0.5 font-semibold capitalize text-indigo-300">
                {String(valuation.valuation_status ?? valuation.rating ?? "Fair")}
              </div>
            </div>
            <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-2">
              <div className="text-[11px] text-slate-400">Health / Piotroski</div>
              <div className="mt-0.5 font-semibold text-slate-100">
                {health.piotroski_score !== undefined ? `${String(health.piotroski_score)} / 9` : String(health.grade ?? "—")}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
