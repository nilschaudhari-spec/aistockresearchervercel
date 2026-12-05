export function NewsSummary({ articles }: { articles: Array<Record<string, unknown>> }) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
      <h3 className="mb-3 text-sm font-semibold text-white">Market & Regulatory News</h3>
      {articles.length === 0 ? (
        <p className="text-xs text-slate-400">No news ingested yet.</p>
      ) : (
        <ul className="space-y-2 text-xs">
          {articles.slice(0, 5).map((a, idx) => (
            <li key={idx} className="border-b border-slate-800/70 pb-1.5">
              <div className="font-medium text-slate-200">{String(a.title)}</div>
              <div className="mt-0.5 text-slate-400">
                {String(a.source)} · {String(a.sentiment_label)}
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
