export type GeoLevel = 'state' | 'district' | 'ward'
export type RiskClass = 'Low' | 'Moderate' | 'High' | 'Critical' | 'Insufficient data'

export interface GeoFeatureProps { area_id: string; name: string; level: GeoLevel; parent_id: string | null }
export interface GeoFeature { type: 'Feature'; geometry: unknown; properties: GeoFeatureProps }
export interface BoundaryResponse { available: boolean; message?: string; type: 'FeatureCollection'; features: GeoFeature[] }

export interface AreaStat {
  area_id: string; name: string; level: GeoLevel
  total: number; repeat: number; repeat_rate: number
  resolved: number; open: number; reopened: number
  top_category: string | null; top_recurring_issue: string | null; avg_resolution_days: number | null
  risk_class: RiskClass; high_risk_clusters: number; hidden_by_rate_filter?: boolean
}
export interface Legend {
  method: string; min_complaints: number; absolute_floor: number; breaks: number[]
  classes: { class: RiskClass; range: string }[]
}
export interface GeoStatsResponse {
  level: GeoLevel; parent: string | null; areas: AreaStat[]; legend: Legend; boundary_available: boolean
  unmapped: { area_id: string; name: string; total: number }[]; as_of: string | null; disclaimer: string
}
export interface Hotspot {
  cluster_id: string; title: string; category: string; category_label: string; department: string
  state: string; district: string; ward: string; state_id: string; district_id: string; ward_id: string
  complaints: number; complaints_total: number; last_30d: number; repeat_rate: number; trend: string
  risk_level: string; risk_score: number; confidence: string | null; probable_root_cause: string | null
}
export interface DetailedHotspot extends Hotspot {
  concentration: number | null; evidence_points: string[]; root_cause_is_hypothesis: boolean
  recommendation: { action: string; priority: string; expected_outcome: string; monitoring_period_days: number; verification_requirements: string } | null
}
export interface HotspotsResponse { level: GeoLevel; parent: string | null; total: number; hotspots: Hotspot[]; disclaimer: string }
export interface AreaAnalysis {
  area: { id: string; name: string; level: GeoLevel }
  stats: AreaStat
  category_breakdown: { category: string; label: string; count: number }[]
  hotspots: DetailedHotspot[]; hotspot_count: number; synthetic_data: boolean; disclaimer: string
}
export interface IndiaSummary {
  availability: { states: boolean; districts: boolean; ward_districts: string[]; sources: { provider?: string; website?: string; note?: string } | null }
  synthetic_data: boolean
  totals: { total: number; repeat: number; repeat_rate: number; resolved: number; reopened: number } | null
  states_with_data: number; unmapped: { area_id: string; name: string; total: number }[]
  missing_location_complaints: number; disclaimer: string
}
export interface GeoFilterState {
  department?: string; category?: string; status?: string; date_from?: string; date_to?: string
  min_repeat_rate?: number // fraction 0..1
}
