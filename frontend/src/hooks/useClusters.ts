import { analyticsService } from '../services/analyticsService'
import { useAsync } from './useAsync'

export const useClusters = () => useAsync(() => analyticsService.clusters(), [])
export const useClusterDetail = (id: string | null) =>
  useAsync(() => (id ? analyticsService.cluster(id) : Promise.resolve(null)), [id])
