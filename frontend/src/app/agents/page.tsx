"use client";

import { useEffect, useState } from "react";
import { AgentStatusGrid } from "@/components/agents/agent_status";
import { AgentWorkflowDiagram } from "@/components/agents/agent_workflow";
import { PageHeader } from "@/components/layout/page_header";
import { apiRequest } from "@/services/api_client";

export default function AgentsPage() {
  const [agents, setAgents] = useState<Array<{ name: string; class: string }>>([]);
  const [providers, setProviders] = useState<Array<Record<string, unknown>>>([]);

  useEffect(() => {
    apiRequest<{ agents: Array<{ name: string; class: string }>; llm_providers: Array<Record<string, unknown>> }>("/agents")
      .then((res) => {
        setAgents(res.agents);
        setProviders(res.llm_providers);
      })
      .catch(() => {});
  }, []);

  return (
    <div className="space-y-6">
      <PageHeader title="AI Agents & Tool Permissions" subtitle="Specialist agents, permission boundaries, and LLM provider status" />
      <AgentWorkflowDiagram />
      <AgentStatusGrid agents={agents} />
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
        {providers.map((p) => (
          <div key={String(p.provider)} className="rounded-xl border border-slate-800 bg-slate-900/60 p-3 text-xs">
            <div className="font-semibold text-white">{String(p.provider)}</div>
            <div className="text-slate-400">Model: {String(p.model)}</div>
            <div className="mt-1 text-amber-300">Status: {String(p.status)}</div>
          </div>
        ))}
      </div>
    </div>
  );
}
