"use client";

import { useState } from "react";
import { AgentLogsPanel } from "@/components/agents/agent_logs";
import { AgentWorkflowDiagram } from "@/components/agents/agent_workflow";
import { PageHeader } from "@/components/layout/page_header";
import { ResearchReportView } from "@/components/research/research_report";
import { apiRequest } from "@/services/api_client";

export default function AIResearchPage() {
  const [symbol, setSymbol] = useState("NSE:RELIANCE");
  const [prompt, setPrompt] = useState("Conduct full multi-agent research with risk and backtest validation");
  const [requireApproval, setRequireApproval] = useState(false);
  const [workflowId, setWorkflowId] = useState<string | null>(null);
  const [status, setStatus] = useState<string | null>(null);
  const [report, setReport] = useState<Record<string, unknown> | null>(null);
  const [agentOutputs, setAgentOutputs] = useState<Record<string, unknown> | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function run() {
    setLoading(true);
    setError(null);
    try {
      const res = await apiRequest<{
        workflow_id: string;
        status: string;
        agent_outputs: Record<string, unknown>;
        report: Record<string, unknown>;
      }>("/research/run", {
        method: "POST",
        body: JSON.stringify({
          canonical_symbol: symbol,
          request_text: prompt,
          require_human_approval: requireApproval,
        }),
      });
      setWorkflowId(res.workflow_id);
      setStatus(res.status);
      setReport(res.report);
      setAgentOutputs(res.agent_outputs);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Research workflow failed");
    } finally {
      setLoading(false);
    }
  }

  async function resolveApproval(approved: boolean) {
    if (!workflowId) return;
    const res = await apiRequest<{ status: string }>(`/research/workflows/${workflowId}/approve`, {
      method: "POST",
      body: JSON.stringify({ approved, reviewer_notes: approved ? "Approved via Web UI" : "Rejected via Web UI" }),
    });
    setStatus(res.status);
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title="Agentic AI Stock Research"
        subtitle="LangGraph Supervisor + parallel specialists with optional human approval checkpoint"
      />
      <AgentWorkflowDiagram />
      <div className="flex flex-wrap items-center gap-3 rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs">
        <input
          value={symbol}
          onChange={(e) => setSymbol(e.target.value.toUpperCase())}
          className="w-40 rounded border border-slate-700 bg-slate-950 px-3 py-2 text-white"
        />
        <input
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
          className="flex-1 min-w-[220px] rounded border border-slate-700 bg-slate-950 px-3 py-2 text-white"
        />
        <label className="flex items-center gap-1.5 text-slate-300">
          <input type="checkbox" checked={requireApproval} onChange={(e) => setRequireApproval(e.target.checked)} />
          Human Approval Gate
        </label>
        <button
          disabled={loading}
          onClick={run}
          className="rounded-lg bg-blue-600 px-5 py-2 font-semibold text-white hover:bg-blue-500 disabled:opacity-50"
        >
          {loading ? "Agents Running..." : "Run AI Research"}
        </button>
      </div>
      {status === "awaiting_human_approval" && (
        <div className="flex items-center justify-between rounded-xl border border-amber-700 bg-amber-950/40 p-4 text-xs text-amber-200">
          <span>Workflow {workflowId} is paused awaiting human approval before publishing report.</span>
          <div className="flex gap-2">
            <button onClick={() => resolveApproval(true)} className="rounded bg-emerald-600 px-3 py-1.5 font-semibold text-white">Approve & Persist</button>
            <button onClick={() => resolveApproval(false)} className="rounded bg-rose-600 px-3 py-1.5 font-semibold text-white">Reject</button>
          </div>
        </div>
      )}
      {error && <div className="text-xs text-rose-400">{error}</div>}
      {report && <ResearchReportView report={report} />}
      {agentOutputs && <AgentLogsPanel outputs={agentOutputs} />}
    </div>
  );
}
