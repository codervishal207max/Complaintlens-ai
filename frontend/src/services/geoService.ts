import { api } from './api'
import type {
  AreaAnalysis, BoundaryResponse, GeoFilterState, GeoLevel, GeoStatsResponse, HotspotsResponse, IndiaSummary,
} from '../types/geo'

const q = (f: GeoFilterState) => ({ ...f }) // undefined values are dropped by axios

export const geoService = {
  india: (f: GeoFilterState) => api.get<IndiaSummary>('/geo/india', { params: q(f) }).then((r) => r.data),
  states: () => api.get<BoundaryResponse>('/geo/states').then((r) => r.data),
  districts: (stateId: string) => api.get<BoundaryResponse>(`/geo/districts/${stateId}`).then((r) => r.data),
  wards: (districtId: string) => api.get<BoundaryResponse>(`/geo/wards/${districtId}`).then((r) => r.data),
  stats: (level: GeoLevel, parent: string | undefined, f: GeoFilterState) =>
    api.get<GeoStatsResponse>('/geo/complaint-stats', { params: { level, parent, ...q(f) } }).then((r) => r.data),
  hotspots: (level: GeoLevel, parent: string | undefined, f: GeoFilterState) =>
    api.get<HotspotsResponse>('/geo/hotspots', { params: { level, parent, ...q(f) } }).then((r) => r.data),
  analysis: (areaId: string, f: GeoFilterState) =>
    api.get<AreaAnalysis>(`/geo/area/${areaId}/analysis`, { params: q(f) }).then((r) => r.data),
}
