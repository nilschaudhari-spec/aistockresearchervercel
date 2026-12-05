"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { PageHeader } from "@/components/layout/page_header";
import { apiRequest } from "@/services/api_client";

interface SettingsPayload {
  app_name: string;
  environment: string;
  safety: {
    live_trading_enabled: boolean;
    paper_trading_enabled: boolean;
    research_disclaimer_required: boolean;
  };
  ai_providers: Record<string, boolean>;
  default_ai_provider: string;
  integrations?: Record<string, boolean>;
  user_preferences: {
    default_exchange?: string;
    default_timeframe?: string;
    preferred_ai_provider?: string;
    default_capital_inr?: number;
    max_risk_per_trade_pct?: number;
    email_alerts?: boolean;
    telegram_alerts?: boolean;
  };
}

export default function SettingsPage() {
  const [data, setData] = useState<SettingsPayload | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [saveMsg, setSaveMsg] = useState<string | null>(null);

  const [defaultExchange, setDefaultExchange] = useState("NSE");
  const [defaultTimeframe, setDefaultTimeframe] = useState("1D");
  const [preferredProvider, setPreferredProvider] = useState("openai");
  const [defaultCapital, setDefaultCapital] = useState(1000000);
  const [maxRiskPct, setMaxRiskPct] = useState(1.5);
  const [emailAlerts, setEmailAlerts] = useState(false);
  const [telegramAlerts, setTelegramAlerts] = useState(false);

  function applySettings(res: SettingsPayload) {
    setData(res);
    const prefs = res.user_preferences || {};
    setDefaultExchange(prefs.default_exchange || "NSE");
    setDefaultTimeframe(prefs.default_timeframe || "1D");
    setPreferredProvider(prefs.preferred_ai_provider || res.default_ai_provider || "openai");
    setDefaultCapital(Number(prefs.default_capital_inr ?? 1000000));
    setMaxRiskPct(Number(prefs.max_risk_per_trade_pct ?? 1.5));
    setEmailAlerts(Boolean(prefs.email_alerts));
    setTelegramAlerts(Boolean(prefs.telegram_alerts));
  }

  function loadSettings() {
    setLoading(true);
    setError(null);
    apiRequest<SettingsPayload>("/settings")
      .then((res) => applySettings(res))
      .catch((err) => {
        setData(null);
        setError(err instanceof Error ? err.message : "Failed to load platform settings.");
      })
      .finally(() => setLoading(false));
  }

  useEffect(() => {
    loadSettings();
  }, []);

  async function savePreferences(e: React.FormEvent) {
    e.preventDefault();
    setSaving(true);
    setSaveMsg(null);
    setError(null);
    try {
      const updated = await apiRequest<SettingsPayload>("/settings/preferences", {
        method: "PATCH",
        body: JSON.stringify({
          preferences: {
            default_exchange: defaultExchange,
            default_timeframe: defaultTimeframe,
            preferred_ai_provider: preferredProvider,
            default_capital_inr: defaultCapital,
            max_risk_per_trade_pct: maxRiskPct,
            email_alerts: emailAlerts,
            telegram_alerts: telegramAlerts,
          },
        }),
      });
      applySettings(updated);
      setSaveMsg("Preferences saved successfully.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save preferences.");
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title="Platform Settings"
        subtitle="Safety guardrails, AI provider configuration status, integrations, and user preferences"
        actions={
          <button
            onClick={loadSettings}
            disabled={loading}
            className="rounded-lg border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs font-medium text-slate-200 hover:bg-slate-800 disabled:opacity-50"
          >
            {loading ? "Refreshing..." : "Refresh"}
          </button>
        }
      />

      {loading && (
        <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs text-slate-300">
          Loading platform settings...
        </div>
      )}

      {error && (
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-rose-800/60 bg-rose-950/40 p-4 text-xs text-rose-200">
          <span>{error}</span>
          <Link
            href="/login"
            className="rounded-lg bg-blue-600 px-3 py-1.5 font-semibold text-white hover:bg-blue-500"
          >
            Sign In at /login
          </Link>
        </div>
      )}

      {saveMsg && (
        <div className="rounded-xl border border-emerald-800/60 bg-emerald-950/40 p-3 text-xs text-emerald-200">
          {saveMsg}
        </div>
      )}

      {data && (
        <>
          <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
            <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs">
              <h3 className="mb-3 text-sm font-semibold text-white">Runtime & Safety Guardrails</h3>
              <div className="grid grid-cols-2 gap-2.5">
                <div className="rounded-lg border border-slate-800 bg-slate-950/60 p-2.5">
                  <div className="text-[11px] text-slate-400">Application</div>
                  <div className="mt-0.5 font-semibold text-white">{data.app_name}</div>
                </div>
                <div className="rounded-lg border border-slate-800 bg-slate-950/60 p-2.5">
                  <div className="text-[11px] text-slate-400">Environment</div>
                  <div className="mt-0.5 font-mono uppercase text-indigo-300">{data.environment}</div>
                </div>
                <div className="rounded-lg border border-slate-800 bg-slate-950/60 p-2.5">
                  <div className="text-[11px] text-slate-400">Live Brokerage Execution</div>
                  <div
                    className={`mt-0.5 font-semibold ${
                      data.safety.live_trading_enabled ? "text-amber-300" : "text-emerald-300"
                    }`}
                  >
                    {data.safety.live_trading_enabled ? "Enabled" : "Disabled (Safe Lock)"}
                  </div>
                </div>
                <div className="rounded-lg border border-slate-800 bg-slate-950/60 p-2.5">
                  <div className="text-[11px] text-slate-400">Paper Trading</div>
                  <div className="mt-0.5 font-semibold text-emerald-300">
                    {data.safety.paper_trading_enabled ? "Enabled (Isolated)" : "Disabled"}
                  </div>
                </div>
              </div>
            </div>

            <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs">
              <div className="mb-3 flex items-center justify-between">
                <h3 className="text-sm font-semibold text-white">AI Providers & External Feeds</h3>
                <span className="rounded bg-slate-800 px-2 py-0.5 text-[11px] text-indigo-300">
                  Default: {data.default_ai_provider}
                </span>
              </div>
              <div className="grid grid-cols-2 gap-2 sm:grid-cols-3">
                {Object.entries(data.ai_providers).map(([provider, configured]) => (
                  <div key={provider} className="rounded-lg border border-slate-800 bg-slate-950/60 p-2.5">
                    <div className="text-[11px] uppercase text-slate-400">{provider}</div>
                    <div className={`mt-0.5 font-semibold ${configured ? "text-emerald-300" : "text-amber-300"}`}>
                      {configured ? "Configured" : "Unconfigured"}
                    </div>
                  </div>
                ))}
                {data.integrations &&
                  Object.entries(data.integrations).map(([name, configured]) => (
                    <div key={name} className="rounded-lg border border-slate-800 bg-slate-950/60 p-2.5">
                      <div className="text-[11px] capitalize text-slate-400">{name.replace(/_/g, " ")}</div>
                      <div className={`mt-0.5 font-semibold ${configured ? "text-emerald-300" : "text-slate-400"}`}>
                        {configured ? "Configured" : "Not Set"}
                      </div>
                    </div>
                  ))}
              </div>
            </div>
          </div>

          <form
            onSubmit={savePreferences}
            className="space-y-4 rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs"
          >
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h3 className="text-sm font-semibold text-white">Research & Risk Preferences</h3>
                <p className="text-slate-400">Saved per user account in database</p>
              </div>
              <button
                type="submit"
                disabled={saving}
                className="rounded-lg bg-blue-600 px-4 py-2 font-semibold text-white hover:bg-blue-500 disabled:opacity-50"
              >
                {saving ? "Saving..." : "Save Preferences"}
              </button>
            </div>

            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-5">
              <label className="space-y-1">
                <span className="text-slate-400">Default Exchange</span>
                <select
                  value={defaultExchange}
                  onChange={(e) => setDefaultExchange(e.target.value)}
                  className="w-full rounded border border-slate-700 bg-slate-950 px-3 py-2 text-white"
                >
                  <option value="NSE">NSE</option>
                  <option value="BSE">BSE</option>
                  <option value="MCX">MCX</option>
                </select>
              </label>

              <label className="space-y-1">
                <span className="text-slate-400">Default Timeframe</span>
                <select
                  value={defaultTimeframe}
                  onChange={(e) => setDefaultTimeframe(e.target.value)}
                  className="w-full rounded border border-slate-700 bg-slate-950 px-3 py-2 text-white"
                >
                  <option value="1D">1D (Daily)</option>
                  <option value="1W">1W (Weekly)</option>
                  <option value="1H">1H (Hourly)</option>
                  <option value="15M">15M</option>
                </select>
              </label>

              <label className="space-y-1">
                <span className="text-slate-400">Preferred AI Provider</span>
                <select
                  value={preferredProvider}
                  onChange={(e) => setPreferredProvider(e.target.value)}
                  className="w-full rounded border border-slate-700 bg-slate-950 px-3 py-2 text-white"
                >
                  <option value="openai">OpenAI</option>
                  <option value="anthropic">Anthropic</option>
                  <option value="gemini">Gemini</option>
                  <option value="ollama">Ollama (Local)</option>
                </select>
              </label>

              <label className="space-y-1">
                <span className="text-slate-400">Reference Capital (₹)</span>
                <input
                  type="number"
                  min={10000}
                  step={10000}
                  value={defaultCapital}
                  onChange={(e) => setDefaultCapital(Number(e.target.value))}
                  className="w-full rounded border border-slate-700 bg-slate-950 px-3 py-2 text-white"
                />
              </label>

              <label className="space-y-1">
                <span className="text-slate-400">Max Risk / Trade (%)</span>
                <input
                  type="number"
                  min={0.1}
                  max={5}
                  step={0.1}
                  value={maxRiskPct}
                  onChange={(e) => setMaxRiskPct(Number(e.target.value))}
                  className="w-full rounded border border-slate-700 bg-slate-950 px-3 py-2 text-white"
                />
              </label>
            </div>

            <div className="flex flex-wrap gap-6 pt-1 text-slate-300">
              <label className="flex items-center gap-2">
                <input
                  type="checkbox"
                  checked={emailAlerts}
                  onChange={(e) => setEmailAlerts(e.target.checked)}
                />
                Enable Email Alerts (requires SMTP config)
              </label>
              <label className="flex items-center gap-2">
                <input
                  type="checkbox"
                  checked={telegramAlerts}
                  onChange={(e) => setTelegramAlerts(e.target.checked)}
                />
                Enable Telegram Alerts (requires Bot Token)
              </label>
            </div>
          </form>
        </>
      )}
    </div>
  );
}
