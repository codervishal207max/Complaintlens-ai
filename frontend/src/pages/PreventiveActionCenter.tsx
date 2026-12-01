import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import EmptyState, { ErrorState } from '../components/common/EmptyState'
import Loader from '../components/common/Loader'
import Modal from '../components/common/Modal'
import ActionCard from '../components/interventions/ActionCard'
import InterventionForm from '../components/interventions/InterventionForm'
import PageHeader from '../components/layout/PageHeader'
import { useClusters } from '../hooks/useClusters'
import { useAsync } from '../hooks/useAsync'
import { analyticsService } from '../services/analyticsService'
import type { Recommendation } from '../types/analytics'

export default function PreventiveActionCenter() {
  const [prio, setPrio] = useState('')
  const { data, loading, error, reload } = useAsync(() => analyticsService.recommendations(prio || undefined), [prio])
  const { data: clusters } = useClusters()
  const [rec, setRec] = useState<Recommendation | null>(null)
  const nav = useNavigate()
  return (
    <>
      <PageHeader title="Preventive Action Center" subtitle="Recommended interventions grounded in cluster evidence. Recommendations are suggestions only - none is assumed to have been carried out."
        actions={<select aria-label="Priority" className="input w-40" value={prio} onChange={(e) => setPrio(e.target.value)}><option value="">All priorities</option>{['High', 'Medium', 'Low'].map((p) => <option key={p}>{p}</option>)}</select>} />
      {loading && <Loader />}
      {error && <ErrorState message={error} onRetry={reload} />}
      {data && !data.length && <EmptyState title="No recommendations" hint="Run processing on the Dataset page first." />}
      <div className="grid gap-4 lg:grid-cols-2">{data?.map((r) => <ActionCard key={r.id} r={r} onRecord={setRec} />)}</div>
      {rec && clusters && (
        <Modal title="Record intervention" onClose={() => setRec(null)}>
          <InterventionForm clusters={clusters.items} initial={{ cluster_id: rec.cluster_id, department: rec.department, description: rec.recommended_action }} onDone={() => nav('/dashboard/interventions')} />
        </Modal>)}
    </>
  )
}
