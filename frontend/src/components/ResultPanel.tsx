import { Brain, Cpu, Lightbulb, Clock, Layers } from "lucide-react";
import type { AnalysisResult } from "../types";
import RiskMeter from "./RiskMeter";
import RiskBadge from "./RiskBadge";
import { riskColor, severityDot, formatIndicatorLabel, parseUtc } from "../utils/risk";

export default function ResultPanel({ result }: { result: AnalysisResult }) {
  const color = riskColor(result.risk_level);
  return (
    <div className="glass-card fade-in-up space-y-6 rounded-2xl p-6" data-testid="result-panel">
      <div className="flex flex-col items-center gap-6 sm:flex-row">
        <RiskMeter score={result.risk_score} level={result.risk_level} />
        <div className="min-w-0 flex-1 space-y-2 text-center sm:text-left">
          <RiskBadge level={result.risk_level} size="lg" />
          <h3 className="mono break-all text-lg">{result.target}</h3>
          <p className="text-sm text-[var(--color-text-secondary)]">
            {result.input_type === "message" ? "Threat level" : "Risk"}:{" "}
            <span className="font-semibold" style={{ color }}>{result.risk_level}</span> · Confidence {Math.round(result.confidence * 100)}%
          </p>
          <p className="flex items-center justify-center gap-1.5 text-xs text-[var(--color-text-muted)] sm:justify-start">
            <Clock className="h-3 w-3" />{parseUtc(result.timestamp).toLocaleString()}
          </p>
        </div>
      </div>

      <section>
        <h4 className="mb-3 text-sm font-semibold uppercase tracking-wider text-[var(--color-text-secondary)]">
          {result.reasons.length ? "Why is this flagged?" : "Detection factors"}
        </h4>
        {result.reasons.length === 0 ? (
          <p className="rounded-lg border border-[var(--color-border)] p-4 text-sm text-[var(--color-text-secondary)]">
            No risk factors were triggered by the local detection engine.
          </p>
        ) : (
          <ul className="space-y-2">
            {result.reasons.map((r) => (
              <li key={r.label} className="flex items-start justify-between gap-3 rounded-lg border border-[var(--color-border)] bg-[var(--color-surface)]/60 p-3">
                <div className="flex gap-2.5">
                  <span aria-hidden>{severityDot(r.severity)}</span>
                  <div>
                    <div className="text-sm font-medium">{formatIndicatorLabel(r.label)}</div>
                    <div className="text-xs text-[var(--color-text-secondary)]">{r.detail}</div>
                  </div>
                </div>
                <span className="mono shrink-0 text-sm font-semibold text-[var(--color-suspicious)]">+{r.weight}</span>
              </li>
            ))}
          </ul>
        )}
      </section>

      <section className="grid gap-3 sm:grid-cols-3">
        <ScoreBox icon={<Cpu className="h-4 w-4" />} title="Rule-based score" value={`${result.rule_based_score}`} />
        <ScoreBox icon={<Brain className="h-4 w-4" />} title="ML prediction"
          value={result.ml.available ? `${result.ml.prediction} · ${Math.round((result.ml.confidence ?? 0) * 100)}%` : "Unavailable"} />
        <ScoreBox icon={<Layers className="h-4 w-4" />} title="Final combined score" value={`${result.risk_score}`} color={color} />
      </section>

      {result.ml.available && result.ml.top_features.length > 0 && (
        <p className="text-xs text-[var(--color-text-secondary)]">
          <span className="font-semibold">Top model features: </span>{result.ml.top_features.map(formatIndicatorLabel).join(" · ")}
        </p>
      )}
      {result.ml.note && <p className="text-xs italic text-[var(--color-text-muted)]">{result.ml.note}</p>}

      <div className="flex gap-3 rounded-lg border border-cyan-400/20 bg-cyan-400/5 p-4">
        <Lightbulb className="mt-0.5 h-4 w-4 shrink-0 text-[var(--color-accent)]" />
        <div>
          <div className="text-sm font-semibold text-[var(--color-accent)]">Recommended action</div>
          <p className="text-sm text-[var(--color-text-secondary)]">{result.recommended_action}</p>
        </div>
      </div>
      <p className="text-[11px] text-[var(--color-text-muted)]">
        PhishGuard reports risk indicators, not guarantees. Always verify through official channels.
      </p>
    </div>
  );
}

function ScoreBox({ icon, title, value, color }: { icon: React.ReactNode; title: string; value: string; color?: string }) {
  return (
    <div className="rounded-lg border border-[var(--color-border)] p-3">
      <div className="flex items-center gap-1.5 text-xs text-[var(--color-text-muted)]">{icon}{title}</div>
      <div className="mono mt-1 text-lg font-semibold" style={color ? { color } : undefined}>{value}</div>
    </div>
  );
}
