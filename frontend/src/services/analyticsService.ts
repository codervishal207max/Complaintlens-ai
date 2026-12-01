import { api } from './api'
import type {
  ClusterDetail, ClusterSummary, DashboardFilters, DashboardStats, EvaluationResult, FilterOptions, RootCause, RootCauseReview, Recommendation,
} from '../types/analytics'
import type { Paginated } from '../types/complaint'

export const analyticsService = {
  stats: (f: DashboardFilters) => api.get<DashboardStats>('/dashboard/stats', { params: f }).then((r) => r.data),
  filters: () => api.get<FilterOptions>('/dashboard/filters').then((r) => r.data),
  evaluation: (refresh = false) => api.get<EvaluationResult>('/dashboard/evaluation', { params: { refresh } }).then((r) => r.data),
  clusters: (params: Record<string, string | number | undefined> = {}) =>
    api.get<Paginated<ClusterSummary>>('/clusters', { params: { page_size: 100, ...params } }).then((r) => r.data),
  cluster: (id: string) => api.get<ClusterDetail>(`/clusters/${id}`).then((r) => r.data),
  analyze: (id: string) => api.post<RootCause & { cluster_id: string }>(`/root-cause/${id}/analyze`).then((r) => r.data),
  rootCauseReview: (id: string) => api.get<RootCauseReview | null>(`/root-cause/${id}/review`).then((r) => r.data),
  submitRootCauseReview: (id: string, decision: RootCauseReview['decision'], note: string) =>
    api.post<RootCauseReview>(`/root-cause/${id}/review`, { decision, note }).then((r) => r.data),
  recommendations: (priority?: string) =>
    api.get<Recommendation[]>('/recommendations', { params: { priority } }).then((r) => r.data),
  loadDemo: () => api.post('/uploads/load-demo').then((r) => r.data),
  process: () => api.post('/uploads/process').then((r) => r.data),
  upload: (file: File, replace: boolean) => {
    const fd = new FormData()
    fd.append('file', file)
    fd.append('replace', String(replace))
    fd.append('auto_process', 'true')
    return api.post('/uploads/csv', fd).then((r) => r.data)
  },
}
