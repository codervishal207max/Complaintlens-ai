import { analyticsService } from '../services/analyticsService'
import type { DashboardFilters } from '../types/analytics'
import { useAsync } from './useAsync'

export const useDashboard = (f: DashboardFilters) =>
  useAsync(() => analyticsService.stats(f), [JSON.stringify(f)])
export const useFilterOptions = () => useAsync(() => analyticsService.filters(), [])
