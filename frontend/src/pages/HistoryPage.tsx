import { useEffect, useState } from "react";
import { Search, X } from "lucide-react";
import { api } from "../services/api";
import { useAsync } from "../hooks/useAsync";
import RiskBadge from "../components/RiskBadge";
import { formatIndicatorLabel, formatRelativeDate, riskColor } from "../utils/risk";

const selectCls = "rounded-lg border border-[var(--color-border-strong)] bg-[var(--color-bg-elevated)] px-3 py-2 text-sm outline-none focus:border-[var(--color-accent)]";

export default function HistoryPage() {
  const [q, setQ] = useState("");
  const [debouncedQ, setDebouncedQ] = useState("");
  const [risk, setRisk] = useState("");
  const [days, setDays] = useState("");
  const [selected, setSelected] = useState<string | null>(null);

  useEffect(() => { const t = setTimeout(() => setDebouncedQ(q), 250); return () => clearTimeout(t); }, [q]);
  const { data, error, loading } = useAsync(
    () => api.listScans({ q: debouncedQ, risk_level: risk, days: days ? Number(days) : undefined }),
    [debouncedQ, risk, days],
  );

  return (
    <div className="space-y-6">
      <div><h1 className="text-2xl font-bold">Scan History</h1>
        <p className="text-sm text-[var(--color-text-secondary)]">Recent analyses. Private message bodies are never stored by default.</p></div>

      <div className="glass-card flex flex-wrap items-center gap-3 rounded-xl p-4">
        <div className="relative min-w-[200px] flex-1">
          <Search className="absolute left-3 top-2.5 h-4 w-4 text-[var(--color-text-muted)]" />
          <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search domain or sender..." aria-label="Search scans"
            className={`${selectCls} w-full pl-9`} />
        </div>
        <select value={risk} onChange={(e) => setRisk(e.target.value)} className={selectCls} aria-label="Filter by risk level">
          <option value="">All risk levels</option><option value="SAFE">Safe</option>
          <option value="SUSPICIOUS">Suspicious</option><option value="DANGEROUS">Dangerous</option>
        </select>
        <select value={days} onChange={(e) => setDays(e.target.value)} className={selectCls} aria-label="Filter by date">
          <option value="">Any time</option><option value="1">Last 24 hours</option>
          <option value="7">Last 7 days</option><option value="30">Last 30 days</option>
        </select>
      </div>

      {error && <p role="alert" className="rounded-lg border border-red-400/30 bg-red-400/10 p-3 text-sm text-red-300">{error}</p>}
      <div className="glass-card overflow-hidden rounded-xl">
        {loading && !data ? <p className="p-6 text-sm text-[var(--color-text-muted)]">Loading…</p>
          : data && data.length === 0 ? <p className="p-8 text-center text-sm text-[var(--color-text-muted)]">No scans match your filters.</p>
          : (
            <ul className="divide-y divide-[var(--color-border)]">
              {data?.map((s) => (
                <li key={s.id}>
                  <button onClick={() => setSelected(s.id)} className="flex w-full items-center justify-between gap-4 px-4 py-3 text-left hover:bg-[var(--color-surface-2)]">
                    <div className="min-w-0">
                      <div className="mono truncate text-sm">{s.target}</div>
                      <div className="text-xs text-[var(--color-text-muted)]">{s.input_type.toUpperCase()} · {formatRelativeDate(s.created_at)}</div>
                    </div>
                    <div className="flex shrink-0 items-center gap-3">
                      <span className="mono text-sm" style={{ color: riskColor(s.risk_level) }}>Risk: {s.risk_score}</span>
                      <RiskBadge level={s.risk_level} size="sm" />
                    </div>
                  </button>
                </li>
              ))}
            </ul>
          )}
      </div>
      {selected && <ScanModal id={selected} onClose={() => setSelected(null)} />}
    </div>
  );
}

function ScanModal({ id, onClose }: { id: string; onClose: () => void }) {
  const { data, error } = useAsync(() => api.getScan(id), [id]);
  useEffect(() => {
    const h = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    window.addEventListener("keydown", h);
    return () => window.removeEventListener("keydown", h);
  }, [onClose]);

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4" onClick={onClose} role="dialog" aria-modal="true" aria-label="Scan details">
      <div className="glass-card max-h-[85vh] w-full max-w-xl space-y-4 overflow-y-auto rounded-2xl p-6" onClick={(e) => e.stopPropagation()}>
        <div className="flex items-start justify-between gap-3">
          <h2 className="mono break-all text-lg">{data?.target ?? "Scan details"}</h2>
          <button onClick={onClose} aria-label="Close" className="rounded p-1 hover:bg-[var(--color-surface-2)]"><X className="h-5 w-5" /></button>
        </div>
        {error && <p className="text-sm text-red-300">{error}</p>}
        {data && (
          <>
            <div className="flex flex-wrap items-center gap-3">
              <RiskBadge level={data.risk_level} /><span className="mono text-sm">Score {data.risk_score}/100</span>
              <span className="text-xs text-[var(--color-text-muted)]">Confidence {Math.round(data.confidence * 100)}%</span>
            </div>
            <p className="text-xs text-[var(--color-text-muted)]">
              Rule-based: {data.rule_based_score ?? "—"} · ML: {data.ml_prediction ?? "unavailable"}
            </p>
            <ul className="space-y-2">
              {(data.reasons ?? []).map((r) => (
                <li key={r.label} className="flex justify-between gap-3 rounded-lg border border-[var(--color-border)] p-3 text-sm">
                  <div><div className="font-medium">{formatIndicatorLabel(r.label)}</div>
                    <div className="text-xs text-[var(--color-text-secondary)]">{r.detail}</div></div>
                  <span className="mono text-[var(--color-suspicious)]">+{r.weight}</span>
                </li>
              ))}
              {(data.reasons ?? []).length === 0 && <li className="text-sm text-[var(--color-text-secondary)]">No risk factors triggered.</li>}
            </ul>
            {data.recommended_action && <p className="rounded-lg border border-cyan-400/20 bg-cyan-400/5 p-3 text-sm text-[var(--color-text-secondary)]">{data.recommended_action}</p>}
          </>
        )}
      </div>
    </div>
  );
}
