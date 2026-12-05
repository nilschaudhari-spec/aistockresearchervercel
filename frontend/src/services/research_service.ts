import { apiRequest } from "@/services/api_client";
import { ResearchReportDetail, ResearchReportSummary } from "@/types/research";

export async function runResearchWorkflow(payload: {
  canonical_symbol: string;
  request_text: string;
  timeframe?: string;
  include_backtest?: boolean;
}) {
  return apiRequest<{
    report_id: string;
    workflow_id: string;
    status: string;
    execution_ms: number;
    agent_outputs: Record<string, unknown>;
    report: Record<string, unknown>;
  }>("/research/run", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function fetchResearchReports() {
  return apiRequest<ResearchReportSummary[]>("/research/reports");
}

export async function fetchResearchReportDetail(id: string) {
  return apiRequest<ResearchReportDetail>(`/research/reports/${id}`);
}
