export function AgentStatusGrid({ agents }: { agents: Array<{ name: string; class: string }> }) {
  return (
    <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
      {agents.map((a) => (
        <div key={a.name} className="rounded-xl border border-slate-800 bg-slate-900/60 p-3 text-xs">
          <div className="font-semibold text-white">{a.name}</div>
          <div className="mt-0.5 text-slate-400">{a.class}</div>
          <span className="mt-2 inline-block rounded bg-emerald-950 px-2 py-0.5 text-emerald-300">
            Permission Scoped
          </span>
        </div>
      ))}
    </div>
  );
}
