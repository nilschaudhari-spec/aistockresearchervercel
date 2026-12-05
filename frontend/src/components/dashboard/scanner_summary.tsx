import { ScannerResultItem } from "@/types/scanner";

export function ScannerSummary({ items }: { items: ScannerResultItem[] }) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
      <h3 className="mb-3 text-sm font-semibold text-white">Scanner Signals</h3>
      {items.length === 0 ? (
        <p className="text-xs text-slate-400">Run a scan or seed sample data to view live signals.</p>
      ) : (
        <div className="space-y-2 text-xs">
          {items.slice(0, 5).map((item) => (
            <div key={item.canonical_symbol} className="flex items-center justify-between border-b border-slate-800/70 pb-1.5">
              <div>
                <span className="font-semibold text-white">{item.canonical_symbol}</span>
                <span className="ml-2 text-slate-400">{item.trigger}</span>
              </div>
              <span className="text-blue-400">Score {item.research_score}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
