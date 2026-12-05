export function NewsAnalysisPanel({ data }: { data: Record<string, unknown> }) {
  const count = typeof data.count === "number" ? data.count : 0;
  const avgSentiment = typeof data.avg_sentiment_score === "number" ? data.avg_sentiment_score : 0;
  const contradictory = Boolean(data.contradictory_news);
  const providerStatus = (data.provider_status as Record<string, unknown>) || {};
  const articles = Array.isArray(data.articles) ? (data.articles as Array<Record<string, unknown>>) : [];

  const sentimentLabel =
    avgSentiment > 0.15 ? "Positive" : avgSentiment < -0.15 ? "Negative" : "Neutral";
  const sentimentBadgeClass =
    avgSentiment > 0.15
      ? "border-emerald-700/60 bg-emerald-950/50 text-emerald-300"
      : avgSentiment < -0.15
        ? "border-rose-700/60 bg-rose-950/50 text-rose-300"
        : "border-slate-700 bg-slate-800/80 text-slate-200";

  const providerConfigured = Boolean(providerStatus.configured);
  const providerName = String(providerStatus.provider ?? "news_feed");
  const providerState = String(providerStatus.status ?? (providerConfigured ? "active" : "unconfigured"));

  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs">
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
        <h3 className="text-sm font-semibold text-white">News Intelligence</h3>
        <div className="flex flex-wrap items-center gap-2">
          <span className={`rounded-full border px-2.5 py-0.5 font-medium ${sentimentBadgeClass}`}>
            Sentiment: {sentimentLabel} ({avgSentiment.toFixed(2)})
          </span>
          <span className="rounded-full border border-slate-700 bg-slate-800/80 px-2.5 py-0.5 text-slate-200">
            Articles: {count}
          </span>
          {contradictory && (
            <span className="rounded-full border border-amber-700/60 bg-amber-950/40 px-2.5 py-0.5 text-amber-300">
              Mixed Signals
            </span>
          )}
        </div>
      </div>

      <div className="mb-3 flex flex-wrap items-center justify-between gap-2 rounded-lg border border-slate-800 bg-slate-950/50 px-3 py-2">
        <span className="text-slate-400">
          Feed Source: <span className="font-medium text-slate-200">{providerName}</span>
        </span>
        <span
          className={`rounded px-2 py-0.5 text-[11px] font-medium capitalize ${providerConfigured ? "bg-emerald-950/60 text-emerald-300" : "bg-amber-950/60 text-amber-300"
            }`}
        >
          {providerState}
        </span>
      </div>

      {articles.length === 0 ? (
        <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-3 text-slate-400">
          No news headlines matched for this instrument yet.
          {!providerConfigured && " Configure a news API key in Settings or ingest headlines via the News feed to include event-risk scoring."}
        </div>
      ) : (
        <div className="max-h-64 space-y-2 overflow-y-auto pr-1">
          {articles.slice(0, 6).map((a, idx) => (
            <div key={idx} className="rounded-lg border border-slate-800 bg-slate-950/60 p-2.5">
              <div className="flex items-start justify-between gap-2">
                <div className="font-medium text-slate-100">{String(a.title ?? "Untitled Headline")}</div>
                {typeof a.sentiment_score === "number" && (
                  <span className="shrink-0 rounded bg-slate-800 px-1.5 py-0.5 font-mono text-[11px] text-slate-300">
                    {a.sentiment_score.toFixed(2)}
                  </span>
                )}
              </div>
              <div className="mt-1 flex flex-wrap gap-2 text-[11px] text-slate-400">
                <span>{String(a.source ?? "Unknown Source")}</span>
                {a.published_at ? <span>• {String(a.published_at)}</span> : null}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
