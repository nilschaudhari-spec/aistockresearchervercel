"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { PaginationControls } from "@/components/common/pagination";
import { PageHeader } from "@/components/layout/page_header";
import { ScannerFilters } from "@/components/scanner/scanner_filters";
import { ScannerProfileSelector } from "@/components/scanner/scanner_profile";
import { ScannerTable } from "@/components/scanner/scanner_table";
import { useScanner } from "@/hooks/use_scanner";
import { fetchScanProfiles } from "@/services/scanner_service";
import { useAuthStore } from "@/stores/auth_store";
import { ScanProfile } from "@/types/scanner";

export default function ScannerPage() {
  const accessToken = useAuthStore((s) => s.accessToken);
  const { results, total, loading, error, executeScan } = useScanner();
  const [profiles, setProfiles] = useState<ScanProfile[]>([]);
  const [activeProfile, setActiveProfile] = useState<string | null>(null);
  const [exchange, setExchange] = useState("");
  const [timeframe, setTimeframe] = useState("1D");
  const [trend, setTrend] = useState("");
  const [query, setQuery] = useState("");
  const [page, setPage] = useState(1);

  useEffect(() => {
    if (!accessToken) return;
    fetchScanProfiles().then(setProfiles).catch(() => {});
  }, [accessToken]);

  function runCurrent(nextPage = 1, profileId: string | null = activeProfile) {
    setPage(nextPage);
    executeScan({
      profile_id: profileId,
      filters: {
        exchanges: exchange ? [exchange] : [],
        timeframe,
        trend: trend || null,
        query,
      },
      page: nextPage,
      page_size: 20,
    });
  }

  return (
    <div className="space-y-4">
      <PageHeader
        title="Market Scanner"
        subtitle="Multi-factor technical, pattern, volume & regime filtering across NSE, BSE, and MCX"
      />
      <ScannerProfileSelector
        profiles={profiles}
        activeId={activeProfile}
        onSelect={(id) => {
          setActiveProfile(id);
          runCurrent(1, id);
        }}
      />
      <ScannerFilters
        exchange={exchange}
        timeframe={timeframe}
        trend={trend}
        query={query}
        onChange={(f, v) => {
          setActiveProfile(null);
          if (f === "exchange") setExchange(v);
          if (f === "timeframe") setTimeframe(v);
          if (f === "trend") setTrend(v);
          if (f === "query") setQuery(v);
        }}
        onRun={() => runCurrent(1, null)}
      />
      {error && (
        <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-rose-800/60 bg-rose-950/40 p-3 text-xs text-rose-200">
          <span>{error}</span>
          {!accessToken && (
            <Link href="/login" className="rounded bg-blue-600 px-3 py-1 font-semibold text-white">
              Go to Login
            </Link>
          )}
        </div>
      )}
      {loading ? <div className="text-xs text-slate-400">Scanning instruments...</div> : <ScannerTable results={results} />}
      <PaginationControls page={page} pageSize={20} total={total} onPageChange={(p) => runCurrent(p)} />
    </div>
  );
}
