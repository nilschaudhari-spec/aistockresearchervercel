export function ResearchScoreCard({
  researchScore,
  riskScore,
}: {
  researchScore: number;
  riskScore: number;
}) {
  return (
    <div className="grid grid-cols-2 gap-4">
      <div className="rounded-xl border border-blue-800/50 bg-blue-950/30 p-4">
        <div className="text-xs text-blue-300">Composite Research Score</div>
        <div className="mt-1 text-2xl font-bold text-white">{researchScore} / 100</div>
        <div className="mt-1 text-[11px] text-slate-400">Weighted deterministic analytics (not profit guarantee)</div>
      </div>
      <div className="rounded-xl border border-amber-800/50 bg-amber-950/30 p-4">
        <div className="text-xs text-amber-300">Independent Risk Score</div>
        <div className="mt-1 text-2xl font-bold text-white">{riskScore} / 100</div>
        <div className="mt-1 text-[11px] text-slate-400">Volatility, gap & liquidity risk metric</div>
      </div>
    </div>
  );
}
