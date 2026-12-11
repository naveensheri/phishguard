export type RiskLevel = "SAFE" | "SUSPICIOUS" | "DANGEROUS";
export type Severity = "low" | "medium" | "high";

export interface DetectionFactor { label: string; detail: string; weight: number; severity: Severity }
export interface MLResult {
  available: boolean; prediction: string | null; confidence: number | null; score: number | null;
  top_features: string[]; note: string | null;
}
export interface AnalysisResult {
  scan_id: string; input_type: "url" | "message" | "domain"; target: string; risk_score: number;
  risk_level: RiskLevel; confidence: number; rule_based_score: number; ml: MLResult;
  reasons: DetectionFactor[]; indicators: string[]; recommended_action: string; timestamp: string;
}
export interface ScanSummary {
  id: string; input_type: string; target: string; risk_score: number; risk_level: string; created_at: string;
}
export interface ScanDetail extends ScanSummary {
  confidence: number; rule_based_score: number | null; ml_score: number | null; ml_prediction: string | null;
  ml_confidence: number | null; reasons: DetectionFactor[] | null; indicators: string[] | null;
  recommended_action: string | null;
}
export interface DashboardStats {
  total_scans: number; threats_detected: number; safe_count: number; high_risk_count: number;
  risk_distribution: Record<string, number>; scan_activity: { date: string; scans: number }[];
  top_indicators: { indicator: string; count: number }[];
}
export interface ThreatIntelResponse {
  source: "external" | "local"; known_malicious_domains: string[]; recent_threats: ScanSummary[];
  common_indicators: { indicator: string; count: number }[]; risk_distribution: Record<string, number>;
  note?: string | null;
}
