import { api } from './api'
import type { Complaint, ComplaintTrackingStatus, IntakeResult, Paginated, SimilarComplaint } from '../types/complaint'

export type ComplaintQuery = Record<string, string | number | undefined>

export const complaintService = {
  list: (params: ComplaintQuery) => api.get<Paginated<Complaint>>('/complaints', { params }).then((r) => r.data),
  detail: (id: string) => api.get<Complaint>(`/complaints/${id}`).then((r) => r.data),
  create: (body: { description: string; state?: string; district: string; ward: string; department?: string; category?: string; complaint_date?: string; is_synthetic?: boolean }) =>
    api.post<IntakeResult>('/complaints', body).then((r) => r.data),
  track: (id: string) => api.get<ComplaintTrackingStatus>(`/complaints/${encodeURIComponent(id)}/status`).then((r) => r.data),
  similar: (text: string, threshold: number) =>
    api.post<{ results: SimilarComplaint[]; disclaimer: string }>('/complaints/similar', { text, threshold, k: 10 }).then((r) => r.data),
  correct: (id: string, category: string) =>
    api.patch<Complaint>(`/complaints/${id}/category`, { category }).then((r) => r.data),
}
