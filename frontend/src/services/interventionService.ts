import { api } from './api'
import type { ImpactResult, Intervention, InterventionInput, InterventionStatus } from '../types/intervention'

export const interventionService = {
  list: () => api.get<Intervention[]>('/interventions').then((r) => r.data),
  create: (b: InterventionInput) => api.post<Intervention>('/interventions', b).then((r) => r.data),
  setStatus: (id: number, status: InterventionStatus, verification_notes?: string) =>
    api.patch<Intervention>(`/interventions/${id}/status`, { status, verification_notes }).then((r) => r.data),
  impact: (id: number) => api.get<ImpactResult>(`/interventions/${id}/impact`).then((r) => r.data),
}
