import { Activity, ShieldAlert, ShieldCheck, Siren } from "lucide-react";
import AnalyzeCard from "../components/AnalyzeCard";
import StatCard from "../components/StatCard";
import { IndicatorsChart, RiskDistributionChart, ScanActivityChart } from "../components/Charts";
import { api } from "../services/api";
import { useAsync } from "../hooks/useAsync";

export default function Dashboard() {
  const { data: stats, error } = useAsync(() => api.getDashboardStats(), []);
  return (
    <div className="space-y-10">
      <section className="mx-auto max-w-3xl space-y-4 pt-6 text-center">
        <h1 className="text-4xl font-bold tracking-tight sm:text-5xl">
          Detect phishing before it <span className="text-[var(--color-accent)]">detects you.</span>
        </h1>
        <p className="text-[var(--color-text-secondary)]">
          Analyze suspicious links and messages using intelligent threat detection and explainable security analysis.
        </p>
      </section>
      <section className="mx-auto max-w-3xl"><AnalyzeCard /></section>

      <section aria-label="Statistics" className="space-y-4">
        {error && <p role="alert" className="rounded-lg border border-red-400/30 bg-red-400/10 p-3 text-sm text-red-300">{error}</p>}
        <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
          <StatCard label="Total scans" value={stats?.total_scans ?? 0} icon={Activity} />
          <StatCard label="Threats detected" value={stats?.threats_detected ?? 0} icon={ShieldAlert} tone="suspicious" />
          <StatCard label="Safe URLs" value={stats?.safe_count ?? 0} icon={ShieldCheck} tone="safe" />
          <StatCard label="High risk" value={stats?.high_risk_count ?? 0} icon={Siren} tone="dangerous" />
        </div>
        {stats && (
          <div className="grid gap-4 lg:grid-cols-3">
            <RiskDistributionChart dist={stats.risk_distribution} />
            <div className="lg:col-span-2"><ScanActivityChart activity={stats.scan_activity} /></div>
            <div className="lg:col-span-3"><IndicatorsChart indicators={stats.top_indicators} /></div>
          </div>
        )}
      </section>
    </div>
  );
}
