import { complaintService, type ComplaintQuery } from '../services/complaintService'
import { useAsync } from './useAsync'

export const useComplaints = (q: ComplaintQuery) => useAsync(() => complaintService.list(q), [JSON.stringify(q)])
