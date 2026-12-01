import type { Complaint } from './complaint'

export interface Totals {
  total: number; resolved: number; open: number; reopened: number
  repeat_rate: number; avg_resolution_days: number | null; high_risk_clusters: number
}
export interface NameCount { name: string; count: number }
export interface Alert { district: string; ward: string; category: string; last_30d: number; prior_30d: number; message: string }
export interface TopCluster { id: string; title: string; size: number; risk_level: string; risk_score: number; repeat_rate: number }
export interface DashboardStats {
  as_of?: string
  totals: Totals
  by_department: NameCount[]; by_district: NameCount[]; by_category: NameCount[]
  trend: { week: string; complaints: number }[]
  alerts: Alert[]
  top_clusters: TopCluster[]
}
export interface FilterOptions { departments: string[]; districts: string[]; categories: string[] }
export interface DashboardFilters { date_from?: string; date_to?: string; department?: string; district?: string; category?: string }

export interface ClusterMetrics {
  total: number; open: number; resolved: number; reopened: number; repeat_count: number
  repeat_rate: number; reopen_rate: number; avg_resolution_days: number | null
  first_complaint: string; last_complaint: string; span_days: number; complaints_per_30d: number
  last_30d: number; prior_30d: number; trend: 'Increasing' | 'Decreasing' | 'Stable'
}
export interface ClusterSummary {
  id: string; title: string; category_code: string; department: string; district: string; ward: string
  size: number; risk_score: number; risk_level: string; metrics: ClusterMetrics
}
export interface QualitySignal { signal: string; rule: string; value: number | string; triggered: boolean; points: number }
export interface Quality { score: number; level: string; signals: QualitySignal[]; note: string }
export interface Evidence {
  concept_shares: Record<string, number>
  resolution_actions: Record<string, number>
  language_mix: Record<string, number>
  geographic_concentration: number
  triggered_signals: string[]
  examples: { id: string; date: string; language: string; status: string; text: string }[]
}
export interface Hypothesis {
  key: string; probable_root_cause: string; confidence: string; confidence_score: number
  evidence_points: string[]; supporting_concepts: string[]
}
export interface Narrative { summary: string; hypothesis: string; evidence_used: string[]; confidence_rationale: string; caveats: string[] }
export interface RootCause { hypothesis: Hypothesis; confidence: string; narrative: Narrative; source: 'rules' | 'llm' }
export interface RootCauseReview {
  id: number; cluster_id: string; decision: 'accepted' | 'rejected' | 'needs_revision'
  note: string; hypothesis_snapshot: Hypothesis; created_at: string; identity_verified: false; disclaimer: string
}
export interface Recommendation {
  id?: number; cluster_id?: string; cluster_title?: string; department?: string
  issue: string; evidence: string[]; probable_cause: string; recommended_action: string
  priority: 'High' | 'Medium' | 'Low'; expected_outcome: string
  monitoring_period_days: number; verification_requirements: string; disclaimer?: string
}
export interface ClusterDetail extends ClusterSummary {
  quality: Quality; evidence: Evidence | null; root_cause: RootCause | null
  recommendation: Recommendation | null; recent_complaints: Complaint[]; disclaimer: string
}
export interface EvaluationResult {
  measured: Record<string, any>
  computed_from_data: { repeat_complaint_rate: number; intervention_closure: { total: number; closed: number; rate: number | null } }
  requires_human_review_or_deployment: Record<string, any>
  disclaimer: string
}
