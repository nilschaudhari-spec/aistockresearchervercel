"use client";

import { useEffect, useState } from "react";
import { PageHeader } from "@/components/layout/page_header";
import { ResearchReportView } from "@/components/research/research_report";
import { fetchResearchReportDetail, fetchResearchReports } from "@/services/research_service";
import { ResearchReportSummary } from "@/types/research";

export default function ResearchReportsPage() {
  const [reports, setReports] = useState<ResearchReportSummary[]>([]);
  const [selected, setSelected] = useState<Record<string, unknown> | null>(null);

  useEffect(() => {
    fetchResearchReports().then(setReports).catch(() => {});
  }, []);

  return (
    <div className="space-y-6">
      <PageHeader title="Saved Research Reports" subtitle="Reproducible 34-section AI research reports" />
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
        {reports.map((r) => (
          <button
            key={r.id}
            onClick={() => fetchResearchReportDetail(r.id).then((d) => setSelected(d.report_json))}
            className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-left text-xs hover:border-blue-600"
          >
            <div className="font-semibold text-white">{r.canonical_symbol}</div>
            <div className="mt-1 text-slate-400">
              Research: {r.research_score} · Risk: {r.risk_score}
            </div>
          </button>
        ))}
      </div>
      {selected && <ResearchReportView report={selected} />}
    </div>
  );
}
