import { DataFreshness } from "@/types/market";

export function DataStatusBadge({ freshness }: { freshness?: DataFreshness | null }) {
  if (!freshness) {
    return (
      <span className="inline-flex items-center rounded-full bg-slate-800 px-2.5 py-0.5 text-xs text-slate-300">
        Feed: Unconfigured / Local Store
      </span>
    );
  }
  const color =
    freshness.status === "live"
      ? "bg-emerald-950 text-emerald-300 border-emerald-700"
      : "bg-amber-950 text-amber-300 border-amber-700";

  return (
    <span className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs ${color}`}>
      {freshness.provider} · {freshness.is_delayed ? "Delayed/Historical" : "Live"} · Quality {freshness.quality_score}%
    </span>
  );
}
