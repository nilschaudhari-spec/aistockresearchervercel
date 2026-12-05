"use client";

import { ScanProfile } from "@/types/scanner";

export function ScannerProfileSelector({
  profiles,
  activeId,
  onSelect,
}: {
  profiles: ScanProfile[];
  activeId: string | null;
  onSelect: (id: string) => void;
}) {
  return (
    <div className="flex flex-wrap gap-2">
      {profiles.map((p) => (
        <button
          key={p.id}
          onClick={() => onSelect(p.id)}
          className={`rounded-lg border px-3 py-1.5 text-xs font-medium ${
            activeId === p.id
              ? "border-blue-500 bg-blue-600/20 text-blue-300"
              : "border-slate-800 bg-slate-900 text-slate-300 hover:bg-slate-800"
          }`}
        >
          {p.name}
        </button>
      ))}
    </div>
  );
}
