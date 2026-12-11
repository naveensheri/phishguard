import { riskColor } from "../utils/risk";

export default function RiskMeter({ score, level }: { score: number; level: string }) {
  const r = 70;
  const c = 2 * Math.PI * r;
  const pct = Math.max(0, Math.min(score, 100)) / 100;
  const color = riskColor(level);
  return (
    <div className="relative flex shrink-0 items-center justify-center" role="img" aria-label={`Risk score ${score} out of 100`}>
      <svg width="180" height="180" viewBox="0 0 180 180" className="-rotate-90">
        <circle cx="90" cy="90" r={r} fill="none" stroke="var(--color-border)" strokeWidth="14" />
        <circle cx="90" cy="90" r={r} fill="none" stroke={color} strokeWidth="14" strokeLinecap="round"
          strokeDasharray={c} strokeDashoffset={c * (1 - pct)} style={{ transition: "stroke-dashoffset 0.8s ease" }} />
      </svg>
      <div className="absolute flex flex-col items-center">
        <span className="mono text-4xl font-bold" style={{ color }}>{score}</span>
        <span className="mt-0.5 text-xs text-[var(--color-text-muted)]">/ 100</span>
      </div>
    </div>
  );
}
