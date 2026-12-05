export function ErrorState({ message }: { message: string }) {
  return (
    <div className="rounded-xl border border-rose-800/60 bg-rose-950/40 p-4 text-sm text-rose-200">
      <strong className="font-semibold">Error:</strong> {message}
    </div>
  );
}
