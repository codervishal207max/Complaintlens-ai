import { Plus } from 'lucide-react'
import { useState } from 'react'
import Button from '../components/common/Button'
import EmptyState, { ErrorState } from '../components/common/EmptyState'
import Loader from '../components/common/Loader'
import Modal from '../components/common/Modal'
import { useToast } from '../components/common/Toast'
import ImpactChart from '../components/interventions/ImpactChart'
import InterventionForm from '../components/interventions/InterventionForm'
import PageHeader from '../components/layout/PageHeader'
import { useAsync } from '../hooks/useAsync'
import { useClusters } from '../hooks/useClusters'
import { interventionService } from '../services/interventionService'
import { STATUSES, type ImpactResult, type InterventionStatus } from '../types/intervention'
import { errMsg, shortDate } from '../utils/formatters'

export default function InterventionTracker() {
  const { data, loading, error, reload } = useAsync(() => interventionService.list(), [])
  const { data: clusters } = useClusters()
  const [form, setForm] = useState(false)
  const [impact, setImpact] = useState<{ id: number; res: ImpactResult } | null>(null)
  const toast = useToast()
  const show = async (id: number) => { try { setImpact({ id, res: await interventionService.impact(id) }) } catch (e) { toast(errMsg(e), 'error') } }
  const setStatus = async (id: number, s: InterventionStatus) => { try { await interventionService.setStatus(id, s); toast('Status updated', 'success'); reload() } catch (e) { toast(errMsg(e), 'error') } }
  return (
    <>
      <PageHeader title="Intervention Impact Tracker" subtitle="Record preventive actions and compare complaint recurrence before and after. Results show correlation, not proven causation."
        actions={<Button onClick={() => setForm(true)} disabled={!clusters?.items.length}><Plus size={16} /> Record intervention</Button>} />
      {loading && <Loader />}
      {error && <ErrorState message={error} onRetry={reload} />}
      {data && !data.length && <EmptyState title="No interventions recorded" hint="Record one from a recommendation or with the button above." />}
      {data && data.length > 0 && (
        <div className="card overflow-x-auto"><table className="min-w-full divide-y divide-slate-200"><thead><tr>{['Cluster', 'Type', 'Department', 'Action date', 'Status', ''].map((h) => <th key={h} className="th">{h}</th>)}</tr></thead>
          <tbody className="divide-y divide-slate-100">{data.map((i) => (
            <tr key={i.id}><td className="td"><span className="font-mono text-xs">{i.cluster_id}</span></td>
              <td className="td">{i.intervention_type}<br /><span className="text-xs text-slate-500">{i.description.slice(0, 80)}</span></td><td className="td">{i.department}</td><td className="td">{shortDate(i.action_date)}</td>
              <td className="td"><select aria-label="Status" className="input py-1" value={i.status} onChange={(e) => setStatus(i.id, e.target.value as InterventionStatus)}>{STATUSES.map((s) => <option key={s}>{s}</option>)}</select></td>
              <td className="td"><Button variant="secondary" onClick={() => show(i.id)}>View impact</Button></td></tr>))}</tbody></table></div>)}
      {form && clusters && <Modal wide title="Record intervention" onClose={() => setForm(false)}><InterventionForm clusters={clusters.items} onDone={() => { setForm(false); reload() }} /></Modal>}
      {impact && <Modal wide title={`Impact assessment - intervention #${impact.id}`} onClose={() => setImpact(null)}>
        <p className="mb-3 text-sm text-slate-600">{impact.res.overall} Observed {impact.res.observed_days_after} days after {shortDate(impact.res.action_date)}.</p><ImpactChart impact={impact.res} /></Modal>}
    </>
  )
}
