export function IndexCard({
  name,
  symbol,
  price,
  changePct,
}: {
  name: string;
  symbol: string;
  price: number;
  changePct: number;
}) {
  const up = changePct >= 0;
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4">
      <div className="text-xs text-slate-400">{symbol}</div>
      <div className="mt-0.5 text-sm font-medium text-slate-200">{name}</div>
      <div className="mt-2 flex items-baseline justify-between">
        <span className="text-lg font-bold text-white">₹{price.toLocaleString("en-IN")}</span>
        <span className={`text-xs font-semibold ${up ? "text-emerald-400" : "text-rose-400"}`}>
          {up ? "+" : ""}
          {changePct.toFixed(2)}%
        </span>
      </div>
    </div>
  );
}
