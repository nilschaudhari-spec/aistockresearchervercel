export interface AgentWorkflow {
  id: string;
  request_text: string;
  canonical_symbol: string;
  research_type: string;
  status: string;
  execution_ms: number;
  created_at: string;
}
