import { useState } from "react";
import { runResearchWorkflow } from "@/services/research_service";

export function useResearch() {
  const [report, setReport] = useState<Record<string, unknown> | null>(null);
  const [agentOutputs, setAgentOutputs] = useState<Record<string, unknown> | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function triggerResearch(symbol: string, requestText: string, timeframe = "1D") {
    setLoading(true);
    setError(null);
    try {
      const res = await runResearchWorkflow({
        canonical_symbol: symbol,
        request_text: requestText,
        timeframe,
      });
      setReport(res.report);
      setAgentOutputs(res.agent_outputs);
      return res;
    } catch (err) {
      setError(err instanceof Error ? err.message : "Research workflow failed");
      return null;
    } finally {
      setLoading(false);
    }
  }

  return { report, agentOutputs, loading, error, triggerResearch };
}
