import { Info } from "lucide-react";
import { api } from "../services/api";
import { useAsync } from "../hooks/useAsync";
import RiskBadge from "../components/RiskBadge";
import { IndicatorsChart, RiskDistributionChart } from "../components/Charts";
import { formatRelativeDate } from "../utils/risk";

export default function ThreatIntelPage() {
  const { data, error, loading } = useAsync(() => api.getThreatIntel(), []);
  return (
    <div className="space-y-6">
      <div><h1 className="text-2xl font-bold">Threat Intelligence</h1>
        <p className="text-sm text-[var(--color-text-secondary)]">Locally derived intelligence from your analyses, plus an optional external feed.</p></div>
      {error && <p role="alert" className="rounded-lg border border-red-400/30 bg-red-400/10 p-3 text-sm text-red-300">
        Unable to retrieve threat intelligence. Local analysis is still available.</p>}
      {loading && !data && <p className="text-sm text-[var(--color-text-muted)]">Loading…</p>}
      {data && (
        <>
          {data.note && <p className="flex items-center gap-2 rounded-lg border border-[var(--color-border)] p-3 text-sm text-[var(--color-text-secondary)]">
            <Info className="h-4 w-4 shrink-0 text-[var(--color-accent)]" />{data.note}</p>}
          <div className="grid gap-4 lg:grid-cols-2">
            <div className="glass-card rounded-xl p-5">
              <h3 className="mb-1 text-sm font-semibold uppercase tracking-wider text-[var(--color-text-secondary)]">Known malicious domains</h3>
              <p className="mb-3 text-xs text-[var(--color-text-muted)]">Demo entries use reserved/example domains only.</p>
              <ul className="space-y-1.5">{data.known_malicious_domains.map((d) => <li key={d} className="mono rounded border border-[var(--color-border)] px-3 py-1.5 text-sm">{d}</li>)}</ul>
            </div>
            <RiskDistributionChart dist={data.risk_distribution} />
          </div>
          <IndicatorsChart indicators={data.common_indicators} />
          <div className="glass-card rounded-xl p-5">
            <h3 className="mb-3 text-sm font-semibold uppercase tracking-wider text-[var(--color-text-secondary)]">Recently analyzed threats</h3>
            {data.recent_threats.length === 0 ? <p className="text-sm text-[var(--color-text-muted)]">No dangerous scans yet.</p> : (
              <ul className="divide-y divide-[var(--color-border)]">
                {data.recent_threats.map((t) => (
                  <li key={t.id} className="flex items-center justify-between gap-3 py-2.5">
                    <div className="min-w-0"><div className="mono truncate text-sm">{t.target}</div>
                      <div className="text-xs text-[var(--color-text-muted)]">{formatRelativeDate(t.created_at)}</div></div>
                    <RiskBadge level={t.risk_level} size="sm" />
                  </li>
                ))}
              </ul>
            )}
          </div>
        </>
      )}
    </div>
  );
}
