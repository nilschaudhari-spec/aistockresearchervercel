"use client";

import Link from "next/link";
import { useAuthStore } from "@/stores/auth_store";

export function Topbar() {
  const { email, role, clearSession } = useAuthStore();

  return (
    <header className="flex h-14 items-center justify-between border-b border-slate-800 bg-slate-950/90 px-6">
      <div className="flex items-center gap-3 text-xs">
        <span className="rounded-full border border-emerald-700/60 bg-emerald-950/60 px-2.5 py-0.5 text-emerald-300">
          Paper Trading: Enabled
        </span>
        <span className="rounded-full border border-rose-700/60 bg-rose-950/60 px-2.5 py-0.5 text-rose-300">
          Live Trading: Disabled
        </span>
      </div>
      <div className="flex items-center gap-4 text-xs text-slate-300">
        {email ? (
          <>
            <span>
              {email} <span className="text-slate-500">({role})</span>
            </span>
            <button
              onClick={clearSession}
              className="rounded border border-slate-700 px-2.5 py-1 hover:bg-slate-800"
            >
              Logout
            </button>
          </>
        ) : (
          <Link
            href="/login"
            className="rounded bg-blue-600 px-3 py-1 font-medium text-white hover:bg-blue-500"
          >
            Sign In
          </Link>
        )}
      </div>
    </header>
  );
}
