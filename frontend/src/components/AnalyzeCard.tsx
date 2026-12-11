import { useState } from "react";
import { Link2, Mail, Loader2, AlertCircle, FlaskConical } from "lucide-react";
import type { AnalysisResult } from "../types";
import { api } from "../services/api";
import ResultPanel from "./ResultPanel";

// Demo mode: synthetic inputs only (reserved example/TEST-NET addresses) — never real malicious targets.
const DEMOS = [
  { label: "Safe", url: "https://www.google.com" },
  { label: "Suspicious", url: "http://secure.login.account.verify.example/update?session=1" },
  { label: "Dangerous", url: "http://192.0.2.55/paypal/login/verify-account?id=1" },
];
const DEMO_MESSAGE = {
  sender: "security@paypal-alerts.example",
  message: "URGENT: Your account has been suspended! Verify your password immediately at http://192.0.2.55/login or your account will be closed within 24 hours.",
};

type Tab = "url" | "message";
const inputCls = "w-full rounded-lg border border-[var(--color-border-strong)] bg-[var(--color-bg-elevated)] px-4 py-3 text-sm outline-none focus:border-[var(--color-accent)]";
const btnCls = "flex items-center justify-center gap-2 rounded-lg bg-[var(--color-accent)] px-6 py-3 text-sm font-bold text-black hover:bg-[var(--color-accent-glow)] disabled:opacity-60";
const chipCls = "rounded-full border border-[var(--color-border-strong)] px-3 py-1 text-xs text-[var(--color-text-secondary)] hover:border-[var(--color-accent)] hover:text-[var(--color-accent)]";

export default function AnalyzeCard({ initialTab = "url", showTabs = true }: { initialTab?: Tab; showTabs?: boolean }) {
  const [tab, setTab] = useState<Tab>(initialTab);
  const [url, setUrl] = useState("");
  const [message, setMessage] = useState("");
  const [sender, setSender] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<AnalysisResult | null>(null);

  async function run(kind: Tab, u = url, m = message, s = sender) {
    setError(null);
    if (kind === "url" ? !u.trim() : !m.trim()) {
      setError(kind === "url" ? "Please enter a URL to analyze." : "Please paste a message to analyze.");
      return;
    }
    setLoading(true);
    try {
      setResult(kind === "url" ? await api.analyzeUrl(u.trim()) : await api.analyzeMessage(m.trim(), s.trim()));
    } catch (e) {
      setResult(null);
      setError(e instanceof Error ? e.message : "Analysis failed.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-6">
      <div className="glass-card rounded-2xl p-6">
        <h2 className="text-lg font-semibold">What would you like to analyze?</h2>
        {showTabs && (
          <div className="mt-4 inline-flex rounded-lg border border-[var(--color-border)] p-1" role="tablist">
            {(["url", "message"] as const).map((t) => (
              <button key={t} role="tab" aria-selected={tab === t} onClick={() => { setTab(t); setError(null); setResult(null); }}
                className={`flex items-center gap-1.5 rounded-md px-4 py-1.5 text-sm font-semibold uppercase tracking-wide transition-colors ${
                  tab === t ? "bg-[var(--color-accent)] text-black" : "text-[var(--color-text-secondary)] hover:text-white"}`}>
                {t === "url" ? <Link2 className="h-4 w-4" /> : <Mail className="h-4 w-4" />}{t}
              </button>
            ))}
          </div>
        )}

        {tab === "url" ? (
          <form className="mt-4 flex flex-col gap-3 sm:flex-row" onSubmit={(e) => { e.preventDefault(); run("url"); }}>
            <input value={url} onChange={(e) => setUrl(e.target.value)} maxLength={2048} aria-label="URL to analyze"
              placeholder="Paste a suspicious URL..." className={`mono flex-1 ${inputCls}`} />
            <button disabled={loading} className={btnCls}>{loading && <Loader2 className="h-4 w-4 animate-spin" />}Analyze Threat</button>
          </form>
        ) : (
          <form className="mt-4 space-y-3" onSubmit={(e) => { e.preventDefault(); run("message"); }}>
            <input value={sender} onChange={(e) => setSender(e.target.value)} maxLength={320} aria-label="Sender"
              placeholder="Sender address (optional), e.g. support@example.com" className={`mono ${inputCls}`} />
            <textarea value={message} onChange={(e) => setMessage(e.target.value)} maxLength={20000} rows={6}
              aria-label="Message to analyze" placeholder="Paste an email or suspicious message..." className={inputCls} />
            <div className="flex flex-wrap items-center justify-between gap-3">
              <p className="text-xs text-[var(--color-text-muted)]">Message text is analyzed but not stored; only metadata is saved.</p>
              <button disabled={loading} className={btnCls}>{loading && <Loader2 className="h-4 w-4 animate-spin" />}Analyze Message</button>
            </div>
          </form>
        )}

        <div className="mt-4 flex flex-wrap items-center gap-2 border-t border-[var(--color-border)] pt-4">
          <span className="flex items-center gap-1.5 text-xs text-[var(--color-text-muted)]"><FlaskConical className="h-3.5 w-3.5" />Demo mode:</span>
          {tab === "url" ? DEMOS.map((d) => (
            <button key={d.label} className={chipCls} onClick={() => { setUrl(d.url); run("url", d.url); }}>{d.label}</button>
          )) : (
            <button className={chipCls} onClick={() => {
              setMessage(DEMO_MESSAGE.message); setSender(DEMO_MESSAGE.sender);
              run("message", "", DEMO_MESSAGE.message, DEMO_MESSAGE.sender);
            }}>Phishing sample</button>
          )}
        </div>

        {error && (
          <div role="alert" className="mt-4 flex items-center gap-2 rounded-lg border border-red-400/30 bg-red-400/10 p-3 text-sm text-red-300">
            <AlertCircle className="h-4 w-4 shrink-0" />{error}
          </div>
        )}
      </div>
      {result && <ResultPanel result={result} />}
    </div>
  );
}
