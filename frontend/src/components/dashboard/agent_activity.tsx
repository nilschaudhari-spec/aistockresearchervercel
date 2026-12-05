export function AgentActivity({ workflows }: { workflows: Array<Record<string, unknown>> }) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
      <h3 className="mb-3 text-sm font-semibold text-white">Recent AI Agent Workflows</h3>
      {workflows.length === 0 ? (
        <p className="text-xs text-slate-400">No research workflows executed yet.</p>
      ) : (
        <div className="space-y-2 text-xs">
          {workflows.slice(0, 5).map((wf, idx) => (
            <div key={idx} className="flex items-center justify-between border-b border-slate-800/70 pb-1.5">
              <span className="font-medium text-slate-200">{String(wf.canonical_symbol)}</span>
              <span className="text-emerald-400">
                {String(wf.status)} ({String(wf.execution_ms)}ms)
              </span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
