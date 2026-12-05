import Link from "next/link";

export default function HomePage() {
  return (
    <div className="mx-auto max-w-4xl space-y-6 py-10">
      <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-8">
        <span className="rounded-full bg-blue-950 px-3 py-1 text-xs font-medium text-blue-300">
          NSE · BSE · MCX · Cash · F&O · Commodities
        </span>
        <h1 className="mt-4 text-3xl font-bold text-white">
          Agentic AI Stock Market Researcher (India)
        </h1>
        <p className="mt-3 text-sm text-slate-300">
          Multi-agent quantitative research platform combining deterministic technical indicators,
          candlestick & chart pattern recognition, news intelligence, fundamental valuation,
          independent risk management, bias-controlled backtesting, and isolated paper trading.
        </p>
        <div className="mt-6 flex flex-wrap gap-3 text-xs font-semibold">
          <Link href="/dashboard" className="rounded-lg bg-blue-600 px-4 py-2.5 text-white hover:bg-blue-500">
            Open Dashboard
          </Link>
          <Link href="/scanner" className="rounded-lg border border-slate-700 px-4 py-2.5 text-slate-200 hover:bg-slate-800">
            Market Scanner
          </Link>
          <Link href="/ai-research" className="rounded-lg border border-slate-700 px-4 py-2.5 text-slate-200 hover:bg-slate-800">
            Run AI Research
          </Link>
          <Link href="/login" className="rounded-lg border border-slate-700 px-4 py-2.5 text-slate-200 hover:bg-slate-800">
            Login / Register
          </Link>
        </div>
      </div>
    </div>
  );
}
