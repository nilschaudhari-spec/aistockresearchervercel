export interface ResearchReportSummary {
  id: string;
  canonical_symbol: string;
  exchange: string;
  timeframe: string;
  research_score: number;
  risk_score: number;
  created_at: string;
}

export interface ResearchReportDetail extends ResearchReportSummary {
  workflow_id: string | null;
  report_json: Record<string, unknown>;
}
