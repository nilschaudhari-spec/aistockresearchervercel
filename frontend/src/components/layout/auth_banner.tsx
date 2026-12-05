"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { useAuthStore } from "@/stores/auth_store";

export function AuthBanner() {
  const pathname = usePathname();
  const accessToken = useAuthStore((s) => s.accessToken);
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  if (!mounted || accessToken || pathname === "/" || pathname === "/login") {
    return null;
  }

  return (
    <div className="mb-4 flex flex-wrap items-center justify-between gap-2 rounded-xl border border-amber-700/60 bg-amber-950/40 px-4 py-2.5 text-xs text-amber-200">
      <span>
        Authentication required: sign in or register first to run market scans, load charts, and execute AI research.
      </span>
      <Link
        href="/login"
        className="rounded-lg bg-amber-500 px-3 py-1 font-semibold text-slate-950 hover:bg-amber-400"
      >
        Sign In / Register
      </Link>
    </div>
  );
}
