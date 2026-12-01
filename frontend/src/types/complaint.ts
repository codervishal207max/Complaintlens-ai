export interface Complaint {
  id: number
  ref_id: string
  description: string
  language: string
  category: string | null
  department: string | null
  state?: string
  district: string
  ward: string
  complaint_date: string
  status: 'Open' | 'Resolved' | 'Reopened'
  resolution_date: string | null
  resolution_action: string
  reopen_count: number
  predicted_category: string | null
  predicted_confidence: number | null
  category_corrected: boolean
  urgency: string | null
  cluster_id: string | null
  is_synthetic: boolean
  similar?: SimilarComplaint[]
}
export interface SimilarComplaint extends Complaint {
  similarity: number
  is_near_duplicate: boolean
}
export interface Paginated<T> {
  items: T[]
  total: number
  page: number
  page_size: number
}
export interface DemoComplaint {
  ref_id: string
  status: Complaint['status']
  complaint_date: string
  state: string
  district: string
  ward: string
  category: string | null
  resolution_date: string | null
  resolution_action: string
  is_synthetic: true
}
export interface IntakeResult {
  complaint: DemoComplaint
  prediction: { category: string | null; confidence: number | null; department: string | null }
  urgency: { level: string; reasons: string[]; note: string }
  similar: SimilarComplaint[]
  disclaimer: string
}
export interface ComplaintTrackingStatus {
  tracking_id: string
  status: Complaint['status']
  submitted_on: string
  state: string
  district: string
  area: string
  category: string | null
  resolution_date: string | null
  resolution_action: string | null
}
