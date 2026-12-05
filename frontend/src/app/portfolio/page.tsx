"use client";

import { useEffect, useState } from "react";
import { PageHeader } from "@/components/layout/page_header";
import { ExposureChart } from "@/components/portfolio/exposure_chart";
import { HoldingsTable } from "@/components/portfolio/holdings_table";
import { PortfolioSummaryCards } from "@/components/portfolio/portfolio_summary";
import { RiskDashboardPanel } from "@/components/portfolio/risk_dashboard";
import { apiRequest } from "@/services/api_client";
import { PortfolioAnalysis, PortfolioSummary } from "@/types/portfolio";

export default function PortfolioPage() {
  const [portfolios, setPortfolios] = useState<PortfolioSummary[]>([]);
  const [analysis, setAnalysis] = useState<PortfolioAnalysis | null>(null);

  useEffect(() => {
    apiRequest<PortfolioSummary[]>("/portfolio")
      .then((list) => {
        setPortfolios(list);
        if (list.length > 0) {
          apiRequest<PortfolioAnalysis>(`/portfolio/${list[0].id}/analysis`).then(setAnalysis).catch(() => {});
        }
      })
      .catch(() => {});
  }, []);

  return (
    <div className="space-y-6">
      <PageHeader title="Portfolio Analytics" subtitle="Read-only holdings, sector exposure, diversification & risk compliance" />
      {analysis ? (
        <>
          <PortfolioSummaryCards data={analysis} />
          <HoldingsTable holdings={analysis.holdings} />
          <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
            <ExposureChart sectorAllocation={analysis.allocation.sector_allocation_pct} />
            <RiskDashboardPanel withinLimits={analysis.risk.within_limits} breaches={analysis.risk.breaches} />
          </div>
        </>
      ) : (
        <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-6 text-xs text-slate-400">
          {portfolios.length === 0 ? "Sign in and create a portfolio to view analytics." : "Loading portfolio analysis..."}
        </div>
      )}
    </div>
  );
}
