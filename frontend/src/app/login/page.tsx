"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { fetchMe, loginUser, registerUser } from "@/services/auth_service";
import { useAuthStore } from "@/stores/auth_store";

export default function LoginPage() {
  const router = useRouter();
  const setSession = useAuthStore((s) => s.setSession);
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [fullName, setFullName] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      if (mode === "register") {
        await registerUser(email, fullName, password);
      }
      const tokens = await loginUser(email, password);
      localStorage.setItem("access_token", tokens.access_token);
      const me = await fetchMe();
      setSession(tokens.access_token, tokens.refresh_token, me.email, me.role);
      router.push("/dashboard");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Authentication failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mx-auto max-w-md rounded-2xl border border-slate-800 bg-slate-900/70 p-6">
      <h1 className="text-xl font-semibold text-white">
        {mode === "login" ? "Sign In" : "Create Research Account"}
      </h1>
      <p className="mt-1 text-xs text-slate-400">
        Access NSE, BSE & MCX research workflows, scanner, and paper trading.
      </p>
      {error && <div className="mt-3 rounded bg-rose-950/60 p-2 text-xs text-rose-200">{error}</div>}
      <form onSubmit={handleSubmit} className="mt-4 space-y-3 text-xs">
        {mode === "register" && (
          <div>
            <label className="mb-1 block text-slate-300">Full Name</label>
            <input
              required
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              className="w-full rounded border border-slate-700 bg-slate-950 px-3 py-2 text-white"
            />
          </div>
        )}
        <div>
          <label className="mb-1 block text-slate-300">Email</label>
          <input
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="w-full rounded border border-slate-700 bg-slate-950 px-3 py-2 text-white"
          />
        </div>
        <div>
          <label className="mb-1 block text-slate-300">Password</label>
          <input
            type="password"
            required
            minLength={8}
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="w-full rounded border border-slate-700 bg-slate-950 px-3 py-2 text-white"
          />
        </div>
        <button
          disabled={loading}
          className="w-full rounded-lg bg-blue-600 py-2.5 font-semibold text-white hover:bg-blue-500"
        >
          {loading ? "Please wait..." : mode === "login" ? "Sign In" : "Register & Sign In"}
        </button>
      </form>
      <button
        onClick={() => setMode(mode === "login" ? "register" : "login")}
        className="mt-4 text-xs text-blue-400 hover:underline"
      >
        {mode === "login" ? "Need an account? Register here" : "Already registered? Sign in"}
      </button>
    </div>
  );
}
