export function LoadingState({ label = "Loading market intelligence..." }: { label?: string }) {
  return (
    <div className="flex items-center justify-center rounded-xl border border-slate-800 bg-slate-900/60 p-8 text-sm text-slate-300">
      <span className="mr-3 h-4 w-4 animate-spin rounded-full border-2 border-blue-500 border-t-transparent" />
      {label}
    </div>
  );
}
