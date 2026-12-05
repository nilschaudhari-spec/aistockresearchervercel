"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { NAV_ITEMS } from "@/components/layout/navigation";

export function Sidebar() {
  const pathname = usePathname();
  return (
    <aside className="hidden w-60 shrink-0 border-r border-slate-800 bg-slate-950 p-4 lg:block">
      <div className="mb-6">
        <div className="text-sm font-bold tracking-wide text-blue-400">INDIAN MARKET AI</div>
        <div className="text-xs text-slate-400">NSE · BSE · MCX Research</div>
      </div>
      <nav className="space-y-1">
        {NAV_ITEMS.map((item) => {
          const active = pathname === item.href;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={`block rounded-lg px-3 py-2 text-xs font-medium transition ${
                active
                  ? "bg-blue-600/20 text-blue-300 border border-blue-500/30"
                  : "text-slate-300 hover:bg-slate-900 hover:text-white"
              }`}
            >
              {item.label}
            </Link>
          );
        })}
      </nav>
    </aside>
  );
}
