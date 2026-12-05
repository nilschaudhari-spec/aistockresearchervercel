function fmtNum(val: unknown, digits = 2): string {
  if (typeof val !== "number" || !Number.isFinite(val)) return "—";
  return val.toLocaleString("en-IN", { maximumFractionDigits: digits, minimumFractionDigits: digits });
}

function fmtInr(val: unknown): string {
  if (typeof val !== "number" || !Number.isFinite(val)) return "—";
  if (Math.abs(val) >= 1e7) return `₹${(val / 1e7).toFixed(2)} Cr`;
  if (Math.abs(val) >= 1e5) return `₹${(val / 1e5).toFixed(2)} L`;
  return `₹${val.toLocaleString("en-IN", { maximumFractionDigits: 2 })}`;
}

export function RiskAnalysisPanel({ data }: { data: Record<string, unknown> }) {
  const approved = Boolean(data.approved);
  const riskScore = typeof data.risk_score === "number" ? data.risk_score : null;
  const eventRisk = Boolean(data.event_risk);
  const sizing = (data.position_sizing as Record<string, unknown>) || {};
  const atrSizing = (data.atr_position_sizing as Record<string, unknown>) || {};
  const liquidity = (data.liquidity as Record<string, unknown>) || {};
  const violations = Array.isArray(data.violations) ? (data.violations as string[]) : [];

  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs">
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
        <h3 className="text-sm font-semibold text-white">Risk & Position Sizing</h3>
        <div className="flex flex-wrap items-center gap-2">
          <span
            className={`rounded-full border px-2.5 py-0.5 font-medium ${
              approved
                ? "border-emerald-700/60 bg-emerald-950/50 text-emerald-300"
                : "border-rose-700/60 bg-rose-950/50 text-rose-300"
            }`}
          >
            {approved ? "Risk Approved" : "Blocked / Violated"}
          </span>
          {riskScore !== null && (
            <span className="rounded-full border border-amber-700/60 bg-amber-950/40 px-2.5 py-0.5 font-semibold text-amber-300">
              Risk Score: {fmtNum(riskScore)} / 100
            </span>
          )}
          <span
            className={`rounded-full border px-2.5 py-0.5 ${
              eventRisk
                ? "border-rose-700/60 bg-rose-950/40 text-rose-300"
                : "border-slate-700 bg-slate-800/80 text-slate-300"
            }`}
          >
            Event Risk: {eventRisk ? "Elevated" : "Normal"}
          </span>
        </div>
      </div>

      <div className="mb-3 grid grid-cols-2 gap-2 sm:grid-cols-4">
        <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-2">
          <div className="text-[11px] text-slate-400">Entry Price</div>
          <div className="mt-0.5 font-mono font-semibold text-white">₹{fmtNum(data.entry_price)}</div>
        </div>
        <div className="rounded-lg border border-rose-900/40 bg-rose-950/20 p-2">
          <div className="text-[11px] text-rose-300">Stop Loss</div>
          <div className="mt-0.5 font-mono font-semibold text-rose-200">₹{fmtNum(data.stop_loss)}</div>
        </div>
        <div className="rounded-lg border border-emerald-900/40 bg-emerald-950/20 p-2">
          <div className="text-[11px] text-emerald-300">Target Price</div>
          <div className="mt-0.5 font-mono font-semibold text-emerald-200">₹{fmtNum(data.target_price)}</div>
        </div>
        <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-2">
          <div className="text-[11px] text-slate-400">Risk : Reward</div>
          <div className="mt-0.5 font-mono font-semibold text-indigo-300">
            1 : {fmtNum(data.risk_to_reward)}
          </div>
        </div>
      </div>

      <div className="mb-3 grid grid-cols-1 gap-2 sm:grid-cols-2">
        <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-3">
          <div className="mb-1.5 text-[11px] font-semibold uppercase tracking-wide text-slate-400">
            Position Sizing Model
          </div>
          <dl className="grid grid-cols-2 gap-y-1.5">
            <dt className="text-slate-400">Suggested Qty</dt>
            <dd className="text-right font-mono font-semibold text-white">
              {sizing.quantity !== undefined ? String(sizing.quantity) : "—"} shares
            </dd>
            <dt className="text-slate-400">Position Value</dt>
            <dd className="text-right font-mono text-slate-200">{fmtInr(sizing.position_value)}</dd>
            <dt className="text-slate-400">Capital at Risk</dt>
            <dd className="text-right font-mono text-amber-300">{fmtInr(sizing.risk_amount)}</dd>
            <dt className="text-slate-400">Per-Unit Risk</dt>
            <dd className="text-right font-mono text-slate-200">₹{fmtNum(sizing.per_unit_risk)}</dd>
            <dt className="text-slate-400">ATR Stop Loss</dt>
            <dd className="text-right font-mono text-slate-200">₹{fmtNum(atrSizing.atr_stop_loss)}</dd>
          </dl>
        </div>

        <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-3">
          <div className="mb-1.5 text-[11px] font-semibold uppercase tracking-wide text-slate-400">
            Liquidity Assessment
          </div>
          <dl className="grid grid-cols-2 gap-y-1.5">
            <dt className="text-slate-400">Liquidity Tier</dt>
            <dd className="text-right font-semibold capitalize text-white">
              {String(liquidity.liquidity_tier ?? "—")}
            </dd>
            <dt className="text-slate-400">Avg Daily Turnover</dt>
            <dd className="text-right font-mono text-slate-200">{fmtInr(liquidity.avg_daily_turnover_inr)}</dd>
            <dt className="text-slate-400">Order / Turnover</dt>
            <dd className="text-right font-mono text-slate-200">{fmtNum(liquidity.order_to_turnover_pct, 4)}%</dd>
            <dt className="text-slate-400">Execution Depth</dt>
            <dd
              className={`text-right font-medium ${
                liquidity.liquid_enough ? "text-emerald-300" : "text-rose-300"
              }`}
            >
              {liquidity.liquid_enough === undefined ? "—" : liquidity.liquid_enough ? "Sufficient" : "Thin / Illiquid"}
            </dd>
          </dl>
        </div>
      </div>

      <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-2.5">
        <span className="font-medium text-slate-300">Guardrails & Violations: </span>
        {violations.length === 0 ? (
          <span className="text-emerald-300">All position, exposure & liquidity checks passed.</span>
        ) : (
          <ul className="mt-1 list-disc space-y-0.5 pl-4 text-rose-300">
            {violations.map((v, i) => (
              <li key={i}>{v}</li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
