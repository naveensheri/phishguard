import { useState } from "react";
import { NavLink } from "react-router-dom";
import { ShieldCheck, LayoutDashboard, Link2, MessageSquareWarning, History, Radar, Info, Menu, X } from "lucide-react";

const NAV = [
  { to: "/", label: "Dashboard", icon: LayoutDashboard },
  { to: "/scanner", label: "URL Scanner", icon: Link2 },
  { to: "/analyzer", label: "Message Analyzer", icon: MessageSquareWarning },
  { to: "/history", label: "Scan History", icon: History },
  { to: "/threat-intelligence", label: "Threat Intelligence", icon: Radar },
  { to: "/about", label: "About", icon: Info },
];

const linkCls = (isActive: boolean) =>
  `flex items-center gap-1.5 rounded-md px-3 py-2 text-sm font-medium transition-colors ${
    isActive ? "bg-[var(--color-surface-2)] text-[var(--color-accent)]"
             : "text-[var(--color-text-secondary)] hover:bg-[var(--color-surface)] hover:text-[var(--color-text-primary)]"}`;

export default function Header() {
  const [open, setOpen] = useState(false);
  return (
    <header className="sticky top-0 z-50 border-b border-[var(--color-border)] bg-[var(--color-bg)]/80 backdrop-blur-md">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3 sm:px-6">
        <NavLink to="/" className="flex shrink-0 items-center gap-2.5">
          <div className="flex h-9 w-9 items-center justify-center rounded-lg border border-cyan-400/30 bg-gradient-to-br from-cyan-400/20 to-blue-500/10">
            <ShieldCheck className="h-5 w-5 text-[var(--color-accent)]" />
          </div>
          <div className="leading-tight">
            <div className="mono text-[15px] font-bold tracking-wider">PHISH<span className="text-[var(--color-accent)]">GUARD</span></div>
            <div className="text-[10px] uppercase tracking-widest text-[var(--color-text-muted)]">AI-Powered Phishing Detection</div>
          </div>
        </NavLink>
        <nav className="hidden items-center gap-1 lg:flex" aria-label="Main">
          {NAV.map(({ to, label, icon: Icon }) => (
            <NavLink key={to} to={to} end={to === "/"} className={({ isActive }) => linkCls(isActive)}>
              <Icon className="h-4 w-4" />{label}
            </NavLink>
          ))}
        </nav>
        <button className="rounded-md p-2 text-[var(--color-text-secondary)] hover:bg-[var(--color-surface)] lg:hidden"
          onClick={() => setOpen((v) => !v)} aria-label="Toggle navigation menu" aria-expanded={open}>
          {open ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
        </button>
      </div>
      {open && (
        <nav className="border-t border-[var(--color-border)] px-4 py-2 lg:hidden" aria-label="Mobile">
          {NAV.map(({ to, label, icon: Icon }) => (
            <NavLink key={to} to={to} end={to === "/"} onClick={() => setOpen(false)} className={({ isActive }) => linkCls(isActive)}>
              <Icon className="h-4 w-4" />{label}
            </NavLink>
          ))}
        </nav>
      )}
    </header>
  );
}
