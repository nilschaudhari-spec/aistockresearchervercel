import React from "react";

function formatLabel(key: string): string {
  return key
    .replace(/_/g, " ")
    .replace(/\b\w/g, (c) => c.toUpperCase());
}

function isPlainObject(v: unknown): v is Record<string, unknown> {
  return typeof v === "object" && v !== null && !Array.isArray(v);
}

function formatPrimitive(key: string, val: unknown): string {
  if (val === null || val === undefined || val === "") return "—";
  if (typeof val === "boolean") return val ? "Yes" : "No";
  if (typeof val === "number") {
    if (!Number.isFinite(val)) return "—";
    const lowerKey = key.toLowerCase();
    if (lowerKey.includes("pct") || lowerKey.includes("rate")) {
      return `${val.toLocaleString("en-IN", { maximumFractionDigits: 2 })}%`;
    }
    if (
      lowerKey.includes("price") ||
      lowerKey.includes("cash") ||
      lowerKey.includes("capital") ||
      lowerKey.includes("pnl") ||
      lowerKey.includes("equity") ||
      lowerKey.includes("balance") ||
      lowerKey.includes("turnover") ||
      lowerKey.includes("amount") ||
      lowerKey.includes("value") ||
      lowerKey.includes("loss")
    ) {
      return `₹${val.toLocaleString("en-IN", { maximumFractionDigits: 2 })}`;
    }
    return Number.isInteger(val)
      ? val.toLocaleString("en-IN")
      : val.toLocaleString("en-IN", { maximumFractionDigits: 4 });
  }
  return String(val);
}

function NestedSection({
  sectionKey,
  value,
  depth,
}: {
  sectionKey: string;
  value: unknown;
  depth: number;
}) {
  if (isPlainObject(value)) {
    const entries = Object.entries(value);
    if (entries.length === 0) {
      return (
        <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-3 text-slate-400">
          <span className="font-semibold text-slate-300">{formatLabel(sectionKey)}:</span> Empty
        </div>
      );
    }

    const scalars = entries.filter(([, v]) => !isPlainObject(v) && !Array.isArray(v));
    const nested = entries.filter(([, v]) => isPlainObject(v) || Array.isArray(v));

    return (
      <div className="space-y-3 rounded-lg border border-slate-800 bg-slate-950/50 p-3">
        <div className="text-[11px] font-semibold uppercase tracking-wide text-slate-300">
          {formatLabel(sectionKey)}
        </div>
        {scalars.length > 0 && (
          <div className="grid grid-cols-2 gap-2 sm:grid-cols-3 lg:grid-cols-4">
            {scalars.map(([subK, subV]) => (
              <div key={subK} className="rounded border border-slate-800/80 bg-slate-900/70 p-2">
                <div className="text-[11px] text-slate-400">{formatLabel(subK)}</div>
                <div
                  className={`mt-0.5 break-words font-mono font-medium ${
                    typeof subV === "boolean"
                      ? subV
                        ? "text-emerald-300"
                        : "text-rose-300"
                      : "text-slate-100"
                  }`}
                >
                  {formatPrimitive(subK, subV)}
                </div>
              </div>
            ))}
          </div>
        )}
        {depth < 4 &&
          nested.map(([subK, subV]) => (
            <NestedSection key={subK} sectionKey={subK} value={subV} depth={depth + 1} />
          ))}
      </div>
    );
  }

  if (Array.isArray(value)) {
    const rows = value as unknown[];
    if (rows.length === 0) {
      return (
        <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-3 text-slate-400">
          <span className="font-semibold text-slate-300">{formatLabel(sectionKey)}:</span> None
        </div>
      );
    }

    if (isPlainObject(rows[0])) {
      const cols = Array.from(
        new Set(rows.slice(0, 10).flatMap((r) => (isPlainObject(r) ? Object.keys(r) : [])))
      ).slice(0, 8);
      return (
        <div className="overflow-x-auto rounded-lg border border-slate-800 bg-slate-950/50 p-3">
          <div className="mb-2 text-[11px] font-semibold uppercase tracking-wide text-slate-300">
            {formatLabel(sectionKey)} ({rows.length})
          </div>
          <table className="w-full text-left text-xs">
            <thead className="border-b border-slate-800 text-slate-400">
              <tr>
                {cols.map((col) => (
                  <th key={col} className="px-2.5 py-1.5">
                    {formatLabel(col)}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {rows.slice(0, 25).map((row, idx) => (
                <tr key={idx}>
                  {cols.map((col) => {
                    const cellVal = isPlainObject(row) ? row[col] : undefined;
                    return (
                      <td key={col} className="px-2.5 py-1.5 font-mono text-slate-200">
                        {isPlainObject(cellVal)
                          ? Object.entries(cellVal)
                              .slice(0, 3)
                              .map(([k, v]) => `${k}: ${formatPrimitive(k, v)}`)
                              .join(", ")
                          : Array.isArray(cellVal)
                            ? `${cellVal.length} items`
                            : formatPrimitive(col, cellVal)}
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      );
    }

    return (
      <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-3">
        <div className="mb-1.5 text-[11px] font-semibold uppercase tracking-wide text-slate-300">
          {formatLabel(sectionKey)} ({rows.length})
        </div>
        <div className="flex flex-wrap gap-1.5">
          {rows.slice(0, 30).map((item, idx) => (
            <span
              key={idx}
              className="rounded border border-slate-700 bg-slate-800/80 px-2 py-0.5 text-slate-200"
            >
              {formatPrimitive(sectionKey, item)}
            </span>
          ))}
        </div>
      </div>
    );
  }

  return null;
}

export function StructuredDataCard({
  title,
  data,
}: {
  title?: string;
  data: Record<string, unknown>;
}) {
  const entries = Object.entries(data);
  const scalarEntries = entries.filter(([, v]) => !isPlainObject(v) && !Array.isArray(v));
  const complexEntries = entries.filter(([, v]) => isPlainObject(v) || Array.isArray(v));

  return (
    <div className="space-y-4 rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs">
      {title && <h3 className="text-sm font-semibold text-white">{title}</h3>}

      {scalarEntries.length > 0 && (
        <div className="grid grid-cols-2 gap-2.5 sm:grid-cols-3 lg:grid-cols-4">
          {scalarEntries.map(([k, v]) => (
            <div key={k} className="rounded-lg border border-slate-800 bg-slate-950/60 p-2.5">
              <div className="text-[11px] text-slate-400">{formatLabel(k)}</div>
              <div
                className={`mt-0.5 break-words font-mono font-semibold ${
                  typeof v === "boolean"
                    ? v
                      ? "text-emerald-300"
                      : "text-rose-300"
                    : "text-slate-100"
                }`}
              >
                {formatPrimitive(k, v)}
              </div>
            </div>
          ))}
        </div>
      )}

      {complexEntries.map(([k, v]) => (
        <NestedSection key={k} sectionKey={k} value={v} depth={1} />
      ))}
    </div>
  );
}
