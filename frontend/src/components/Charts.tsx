import { Pie, PieChart, Cell, ResponsiveContainer, Tooltip, LineChart, Line, XAxis, YAxis, CartesianGrid, BarChart, Bar } from "recharts";
import type { DashboardStats } from "../types";
import { formatIndicatorLabel } from "../utils/risk";

const tip = { backgroundColor: "#0d1219", border: "1px solid #2a3948", borderRadius: 8, fontSize: 12, color: "#e7edf3" };
const axis = { fill: "#6b7b8d", fontSize: 11 };

function Card({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="glass-card rounded-xl p-5">
      <h3 className="mb-4 text-sm font-semibold uppercase tracking-wider text-[var(--color-text-secondary)]">{title}</h3>
      {children}
    </div>
  );
}

const Empty = () => <p className="py-16 text-center text-sm text-[var(--color-text-muted)]">No scan data yet. Run an analysis to populate this chart.</p>;

export function RiskDistributionChart({ dist }: { dist: Record<string, number> }) {
  const data = [
    { name: "Safe", value: dist.SAFE ?? 0, color: "#34d399" },
    { name: "Suspicious", value: dist.SUSPICIOUS ?? 0, color: "#fbbf24" },
    { name: "Dangerous", value: dist.DANGEROUS ?? 0, color: "#f87171" },
  ];
  const total = data.reduce((a, b) => a + b.value, 0);
  return (
    <Card title="Risk distribution">
      {total === 0 ? <Empty /> : (
        <>
          <div style={{ height: 200 }}>
            <ResponsiveContainer>
              <PieChart>
                <Pie data={data} dataKey="value" innerRadius={55} outerRadius={85} paddingAngle={3} stroke="none">
                  {data.map((d) => <Cell key={d.name} fill={d.color} />)}
                </Pie>
                <Tooltip contentStyle={tip} />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <ul className="mt-2 flex justify-center gap-4 text-xs text-[var(--color-text-secondary)]">
            {data.map((d) => (
              <li key={d.name} className="flex items-center gap-1.5">
                <span className="h-2.5 w-2.5 rounded-full" style={{ background: d.color }} />{d.name} ({d.value})
              </li>
            ))}
          </ul>
        </>
      )}
    </Card>
  );
}

export function ScanActivityChart({ activity }: { activity: DashboardStats["scan_activity"] }) {
  const data = activity.map((a) => ({ ...a, label: a.date.slice(5) }));
  return (
    <Card title="Scan activity (14 days)">
      <div style={{ height: 220 }}>
        <ResponsiveContainer>
          <LineChart data={data} margin={{ left: -20, right: 8, top: 4 }}>
            <CartesianGrid stroke="#1c2733" vertical={false} />
            <XAxis dataKey="label" tick={axis} tickLine={false} axisLine={false} interval={1} />
            <YAxis tick={axis} tickLine={false} axisLine={false} allowDecimals={false} />
            <Tooltip contentStyle={tip} />
            <Line type="monotone" dataKey="scans" stroke="#22d3ee" strokeWidth={2} dot={{ r: 2 }} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </Card>
  );
}

export function IndicatorsChart({ indicators }: { indicators: { indicator: string; count: number }[] }) {
  const data = indicators.map((i) => ({ name: formatIndicatorLabel(i.indicator), count: i.count }));
  return (
    <Card title="Common threat indicators">
      {data.length === 0 ? <Empty /> : (
        <div style={{ height: Math.max(200, data.length * 34) }}>
          <ResponsiveContainer>
            <BarChart data={data} layout="vertical" margin={{ left: 10, right: 12 }}>
              <XAxis type="number" tick={axis} tickLine={false} axisLine={false} allowDecimals={false} />
              <YAxis type="category" dataKey="name" tick={axis} tickLine={false} axisLine={false} width={150} />
              <Tooltip contentStyle={tip} cursor={{ fill: "rgba(34,211,238,0.06)" }} />
              <Bar dataKey="count" fill="#22d3ee" radius={[0, 4, 4, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </Card>
  );
}
