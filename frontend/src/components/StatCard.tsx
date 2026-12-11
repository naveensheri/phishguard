import type { LucideIcon } from "lucide-react";

export default function StatCard({ label, value, icon: Icon, tone = "accent" }: {
  label: string; value: number; icon: LucideIcon; tone?: "accent" | "safe" | "suspicious" | "dangerous";
}) {
  const color = `var(--color-${tone})`;
  return (
    <div className="glass-card glass-card-hover rounded-xl p-5">
      <div className="flex items-center justify-between">
        <span className="text-xs uppercase tracking-wider text-[var(--color-text-muted)]">{label}</span>
        <Icon className="h-4 w-4" style={{ color }} />
      </div>
      <div className="mono mt-3 text-3xl font-bold" style={{ color }}>{value.toLocaleString()}</div>
    </div>
  );
}
