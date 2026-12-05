"use client";

import { useEffect, useState } from "react";
import { PageHeader } from "@/components/layout/page_header";
import { apiRequest } from "@/services/api_client";

export default function NewsPage() {
  const [articles, setArticles] = useState<Array<Record<string, unknown>>>([]);
  const [symbol, setSymbol] = useState("");
  const [title, setTitle] = useState("");
  const [source, setSource] = useState("Economic Times");
  const [summary, setSummary] = useState("");

  function load() {
    const q = symbol ? `?symbol=${encodeURIComponent(symbol)}` : "";
    apiRequest<{ articles: Array<Record<string, unknown>> }>(`/news${q}`)
      .then((res) => setArticles(res.articles))
      .catch(() => {});
  }
  useEffect(load, [symbol]);

  async function ingest(e: React.FormEvent) {
    e.preventDefault();
    if (!title.trim()) return;
    await apiRequest("/news/ingest", {
      method: "POST",
      body: JSON.stringify({ items: [{ title, summary, source }] }),
    });
    setTitle("");
    setSummary("");
    load();
  }

  return (
    <div className="space-y-4">
      <PageHeader title="News Intelligence" subtitle="Entity-mapped, deduplicated Indian market & regulatory news" />
      <form onSubmit={ingest} className="flex flex-wrap gap-2 rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs">
        <input required value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Headline (e.g. TCS Q4 profit beats estimates)" className="flex-1 min-w-[200px] rounded border border-slate-700 bg-slate-950 px-3 py-1.5 text-white" />
        <input value={summary} onChange={(e) => setSummary(e.target.value)} placeholder="Summary" className="w-56 rounded border border-slate-700 bg-slate-950 px-3 py-1.5 text-white" />
        <input value={source} onChange={(e) => setSource(e.target.value)} placeholder="Source" className="w-36 rounded border border-slate-700 bg-slate-950 px-3 py-1.5 text-white" />
        <button className="rounded bg-blue-600 px-4 py-1.5 font-semibold text-white">Ingest & Score</button>
      </form>
      <input
        value={symbol}
        onChange={(e) => setSymbol(e.target.value.toUpperCase())}
        placeholder="Filter by canonical symbol (e.g. NSE:RELIANCE)"
        className="w-72 rounded border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs text-white"
      />
      <div className="space-y-3">
        {articles.map((a, idx) => (
          <div key={idx} className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs">
            <div className="flex justify-between">
              <span className="font-semibold text-white">{String(a.title)}</span>
              <span className="rounded bg-slate-800 px-2 py-0.5 text-slate-300">{String(a.sentiment_label)}</span>
            </div>
            <p className="mt-1 text-slate-400">{String(a.summary)}</p>
            <div className="mt-2 text-slate-500">
              {String(a.source)} · Event: {String(a.event_type)} · Impact: {String(a.impact_score)}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
