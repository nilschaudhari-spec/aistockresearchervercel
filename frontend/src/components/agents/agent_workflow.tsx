export function AgentWorkflowDiagram() {
  const steps = [
    "Classify Request",
    "Data Validation",
    "Parallel Specialists",
    "Independent Risk",
    "Conflict Check",
    "Supervisor Review",
    "34-Section Report",
  ];
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
      <div className="mb-3 text-xs font-semibold text-slate-300">LangGraph Orchestration Pipeline</div>
      <div className="flex flex-wrap items-center gap-2 text-xs">
        {steps.map((s, i) => (
          <div key={s} className="flex items-center gap-2">
            <span className="rounded-lg border border-blue-700/50 bg-blue-950/50 px-2.5 py-1 text-blue-200">
              {s}
            </span>
            {i < steps.length - 1 && <span className="text-slate-500">→</span>}
          </div>
        ))}
      </div>
    </div>
  );
}
