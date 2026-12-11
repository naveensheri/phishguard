import type { AnalysisResult, ScanSummary, ScanDetail, DashboardStats, ThreatIntelResponse } from "../types";

const BASE = "/api";

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) { super(message); this.status = status; }
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  let resp: Response;
  try {
    resp = await fetch(`${BASE}${path}`, { headers: { "Content-Type": "application/json" }, ...options });
  } catch {
    throw new ApiError("Could not reach the PhishGuard API. Is the backend running?", 0);
  }
  if (!resp.ok) {
    let detail = `Request failed (${resp.status})`;
    if (resp.status === 429) detail = "Too many requests. Please wait a moment and try again.";
    else if (resp.status === 413) detail = "That input is too large to analyze.";
    else {
      try { const b = await resp.json(); if (typeof b.detail === "string") detail = b.detail; } catch { /* keep default */ }
    }
    throw new ApiError(detail, resp.status);
  }
  return resp.json() as Promise<T>;
}

export const api = {
  analyzeUrl: (url: string) => request<AnalysisResult>("/analyze/url", { method: "POST", body: JSON.stringify({ url }) }),
  analyzeMessage: (message: string, sender?: string) =>
    request<AnalysisResult>("/analyze/message", { method: "POST", body: JSON.stringify({ message, sender: sender || undefined }) }),
  listScans: (p?: { q?: string; risk_level?: string; days?: number }) => {
    const qs = new URLSearchParams();
    if (p?.q) qs.set("q", p.q);
    if (p?.risk_level) qs.set("risk_level", p.risk_level);
    if (p?.days) qs.set("days", String(p.days));
    return request<ScanSummary[]>(`/scans${qs.toString() ? `?${qs}` : ""}`);
  },
  getScan: (id: string) => request<ScanDetail>(`/scans/${encodeURIComponent(id)}`),
  getDashboardStats: () => request<DashboardStats>("/dashboard/stats"),
  getThreatIntel: () => request<ThreatIntelResponse>("/threat-intelligence"),
};
