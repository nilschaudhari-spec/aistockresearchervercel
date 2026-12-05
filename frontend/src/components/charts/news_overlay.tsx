export function NewsOverlay({ articles }: { articles: Array<Record<string, unknown>> }) {
  if (!articles.length) return null;
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-3">
      <div className="mb-2 text-xs font-semibold text-slate-300">News Catalyst Timeline</div>
      <ul className="space-y-1.5 text-xs text-slate-300">
        {articles.slice(0, 4).map((a, idx) => (
          <li key={idx} className="flex items-center justify-between gap-2">
            <span className="truncate">{String(a.title)}</span>
            <span className="shrink-0 text-slate-400">{String(a.sentiment_label)}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
