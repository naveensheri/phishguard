export const riskColor = (l: string) =>
  l === "SAFE" ? "var(--color-safe)" : l === "SUSPICIOUS" ? "var(--color-suspicious)" :
  l === "DANGEROUS" ? "var(--color-dangerous)" : "var(--color-text-muted)";

export const riskBg = (l: string) =>
  l === "SAFE" ? "var(--color-safe-bg)" : l === "SUSPICIOUS" ? "var(--color-suspicious-bg)" :
  l === "DANGEROUS" ? "var(--color-dangerous-bg)" : "transparent";

export const riskLabel = (l: string) => l.charAt(0) + l.slice(1).toLowerCase();
export const severityDot = (s: string) => (s === "high" ? "🔴" : s === "medium" ? "🟠" : "🟡");

export const formatIndicatorLabel = (label: string) =>
  label.split("_").map((w) => w.charAt(0).toUpperCase() + w.slice(1)).join(" ");

// Backend timestamps are UTC but serialized without a zone suffix.
export const parseUtc = (iso: string) => new Date(/[zZ]|[+-]\d\d:?\d\d$/.test(iso) ? iso : iso + "Z");

export function formatRelativeDate(iso: string): string {
  const d = parseUtc(iso);
  const mins = Math.floor((Date.now() - d.getTime()) / 60000);
  const time = d.toLocaleTimeString(undefined, { hour: "2-digit", minute: "2-digit" });
  if (mins < 1) return "Just now";
  if (mins < 60) return `${mins}m ago`;
  const days = Math.floor(mins / 1440);
  if (days === 0) return `Today ${time}`;
  if (days === 1) return `Yesterday ${time}`;
  return d.toLocaleDateString(undefined, { month: "short", day: "numeric" });
}
