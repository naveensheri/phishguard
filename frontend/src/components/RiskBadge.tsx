import { AlertTriangle, ShieldCheck, ShieldAlert } from "lucide-react";
import { riskColor, riskBg, riskLabel } from "../utils/risk";

const ICONS = { SAFE: ShieldCheck, SUSPICIOUS: ShieldAlert, DANGEROUS: AlertTriangle } as const;
const SIZES = { sm: "text-[11px] px-2 py-0.5 gap-1", md: "text-xs px-2.5 py-1 gap-1.5", lg: "text-sm px-3.5 py-1.5 gap-2" };

export default function RiskBadge({ level, size = "md" }: { level: string; size?: keyof typeof SIZES }) {
  const Icon = ICONS[level as keyof typeof ICONS] ?? ShieldCheck;
  const color = riskColor(level);
  return (
    <span className={`inline-flex items-center rounded-full border font-semibold uppercase tracking-wide ${SIZES[size]}`}
      style={{ color, backgroundColor: riskBg(level), borderColor: `${color}55` }}>
      <Icon className="h-3.5 w-3.5" />{riskLabel(level)}
    </span>
  );
}
