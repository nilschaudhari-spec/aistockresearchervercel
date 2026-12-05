export function AgentLogsPanel({ outputs }: { outputs: Record<string, unknown> }) {
  const entries = Object.entries(outputs);
  if (!entries.length) return null;
  return (
    <div className="space-y-2 rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs">
      <div className="font-semibold text-white">Specialist Agent Execution Logs</div>
      {entries.map(([name, raw]) => {
        const obj = raw as Record<string, unknown>;
        return (
          <div key={name} className="rounded-lg border border-slate-800 bg-slate-950/60 p-3">
            <div className="flex justify-between">
              <span className="font-semibold text-blue-300">{name}</span>
              <span className="text-slate-400">
                {String(obj.status)} · {String(obj.confidence)}% · {String(obj.execution_time_ms)}ms
              </span>
            </div>
            <p className="mt-1 text-slate-300">{String(obj.summary ?? "")}</p>
          </div>
        );
      })}
    </div>
  );
}
