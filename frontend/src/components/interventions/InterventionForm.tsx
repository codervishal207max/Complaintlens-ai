import { useState } from 'react'
import { interventionService } from '../../services/interventionService'
import type { ClusterSummary } from '../../types/analytics'
import { STATUSES, type InterventionInput, type InterventionStatus } from '../../types/intervention'
import { errMsg } from '../../utils/formatters'
import Button from '../common/Button'
import { useToast } from '../common/Toast'

export default function InterventionForm({ clusters, initial, onDone }: { clusters: ClusterSummary[]; initial?: Partial<InterventionInput>; onDone: () => void }) {
  const [f, setF] = useState<InterventionInput>({
    cluster_id: clusters[0]?.id ?? '', intervention_type: '', description: '', department: clusters[0]?.department ?? '',
    action_date: new Date().toISOString().slice(0, 10), status: 'Planned', verification_notes: '', ...initial,
  })
  const [busy, setBusy] = useState(false)
  const toast = useToast()
  const set = (k: keyof InterventionInput, v: string) => setF({ ...f, [k]: v } as InterventionInput)
  const submit = async () => {
    setBusy(true)
    try { await interventionService.create(f); toast('Intervention recorded', 'success'); onDone() } catch (e) { toast(errMsg(e), 'error') } finally { setBusy(false) }
  }
  return (
    <form className="space-y-3" onSubmit={(e) => { e.preventDefault(); void submit() }}>
      <div><label className="label" htmlFor="cl">Cluster</label>
        <select id="cl" className="input" value={f.cluster_id} onChange={(e) => { const c = clusters.find((x) => x.id === e.target.value); setF({ ...f, cluster_id: e.target.value, department: c?.department ?? f.department }) }}>
          {clusters.map((c) => <option key={c.id} value={c.id}>{c.title} ({c.id})</option>)}</select></div>
      <div className="grid grid-cols-2 gap-3">
        <div><label className="label" htmlFor="it">Intervention type</label><input id="it" required className="input" placeholder="e.g. Pipeline inspection" value={f.intervention_type} onChange={(e) => set('intervention_type', e.target.value)} /></div>
        <div><label className="label" htmlFor="dp">Department</label><input id="dp" required className="input" value={f.department} onChange={(e) => set('department', e.target.value)} /></div>
        <div><label className="label" htmlFor="ad">Action date</label><input id="ad" type="date" required className="input" value={f.action_date} onChange={(e) => set('action_date', e.target.value)} /></div>
        <div><label className="label" htmlFor="st">Status</label><select id="st" className="input" value={f.status} onChange={(e) => set('status', e.target.value as InterventionStatus)}>{STATUSES.map((s) => <option key={s}>{s}</option>)}</select></div>
      </div>
      <div><label className="label" htmlFor="ds">Action description</label><textarea id="ds" required minLength={5} rows={3} className="input" value={f.description} onChange={(e) => set('description', e.target.value)} /></div>
      <div><label className="label" htmlFor="vn">Verification notes</label><textarea id="vn" rows={2} className="input" value={f.verification_notes} onChange={(e) => set('verification_notes', e.target.value)} /></div>
      <Button type="submit" disabled={busy || !f.cluster_id}>{busy ? 'Saving...' : 'Record intervention'}</Button>
    </form>
  )
}
