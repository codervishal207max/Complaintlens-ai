export type InterventionStatus = 'Planned' | 'In Progress' | 'Completed' | 'Verified' | 'Cancelled'
export const STATUSES: InterventionStatus[] = ['Planned', 'In Progress', 'Completed', 'Verified', 'Cancelled']
export interface Intervention {
  id: number; cluster_id: string; intervention_type: string; description: string; department: string
  action_date: string; status: InterventionStatus; verification_notes: string; created_at: string
}
export interface InterventionInput {
  cluster_id: string; intervention_type: string; description: string; department: string
  action_date: string; status: InterventionStatus; verification_notes: string
}
export interface ImpactWindow {
  status: 'ready' | 'pending'; message?: string; before_count: number; after_count?: number
  before_repeat_rate?: number; after_repeat_rate?: number; estimated_recurrence_change_pct?: number | null
}
export interface ImpactResult {
  action_date: string; observed_days_after: number; windows: Record<string, ImpactWindow>
  trend: { week_offset: number; complaints: number }[]; caveat: string; overall: string
}
