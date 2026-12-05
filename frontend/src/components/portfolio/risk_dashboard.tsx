export function RiskDashboardPanel({ withinLimits, breaches }: { withinLimits: boolean; breaches: string[] }) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs">
      <h3 className="mb-2 text-sm font-semibold text-white">Risk Limit Compliance</h3>
      <div className={withinLimits ? "text-emerald-400" : "text-rose-400"}>
        {withinLimits ? "All portfolio risk limits satisfied." : "Risk limit breaches detected:"}
      </div>
      {breaches.length > 0 && (
        <ul className="mt-2 list-disc pl-4 text-rose-300">
          {breaches.map((b, i) => (
            <li key={i}>{b}</li>
          ))}
        </ul>
      )}
    </div>
  );
}
