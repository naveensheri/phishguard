const STEPS = ["Input", "Feature extraction", "Rule-based engine", "ML model (optional)", "Risk aggregation", "Explainable result"];

export default function AboutPage() {
  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <h1 className="text-2xl font-bold">About PhishGuard</h1>
      <div className="glass-card space-y-3 rounded-xl p-6 text-sm leading-relaxed text-[var(--color-text-secondary)]">
        <p>PhishGuard is an AI-assisted phishing detection platform that explains <em>why</em> a link or message looks suspicious, instead of returning a bare verdict.</p>
        <ol className="flex flex-wrap gap-2 py-2">
          {STEPS.map((s, i) => <li key={s} className="mono rounded-full border border-[var(--color-border-strong)] px-3 py-1 text-xs text-[var(--color-accent)]">{i + 1}. {s}</li>)}
        </ol>
        <h2 className="pt-2 font-semibold text-[var(--color-text-primary)]">Limitations</h2>
        <ul className="list-disc space-y-1 pl-5">
          <li>Results are risk indicators, not guarantees. PhishGuard can miss real threats and flag legitimate ones.</li>
          <li>URLs are analyzed from their text only — they are never visited, so page content, domain age, and live reputation are not checked.</li>
          <li>The bundled ML model is trained on a small <strong>synthetic</strong> dataset for demonstration and is not validated on real-world traffic.</li>
          <li>Message analysis is rule-based keyword and sender heuristics.</li>
        </ul>
        <h2 className="pt-2 font-semibold text-[var(--color-text-primary)]">Privacy</h2>
        <p>Message bodies are analyzed in memory and not stored by default; only metadata and detected indicators are saved.</p>
      </div>
    </div>
  );
}
