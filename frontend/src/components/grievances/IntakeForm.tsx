import { useState } from 'react'
import { complaintService } from '../../services/complaintService'
import type { FilterOptions } from '../../types/analytics'
import type { IntakeResult } from '../../types/complaint'
import { CATEGORY_CODES } from '../../utils/constants'
import { errMsg, label, pct } from '../../utils/formatters'
import Button from '../common/Button'
import { useToast } from '../common/Toast'

export default function IntakeForm({ options, onDone }: { options: FilterOptions | null; onDone: () => void }) {
  const [f, setF] = useState({ description: '', state: '', district: '', ward: '', category: '', complaint_date: new Date().toISOString().slice(0, 10) })
  const [res, setRes] = useState<IntakeResult | null>(null)
  const [busy, setBusy] = useState(false)
  const toast = useToast()
  const set = (k: string, v: string) => setF({ ...f, [k]: v })
  const submit = async () => {
    setBusy(true)
    try {
      setRes(await complaintService.create({ ...f, category: f.category || undefined }))
      toast('Complaint recorded', 'success'); onDone()
    } catch (e) { toast(errMsg(e), 'error') } finally { setBusy(false) }
  }
  if (res) return (
    <div className="space-y-3 text-sm">
      <p className="font-medium text-emerald-700">Recorded as {res.complaint.ref_id}</p>
      <p>Predicted category: <b>{label(res.prediction.category)}</b> {res.prediction.confidence != null && `(${pct(res.prediction.confidence)})`} → {res.prediction.department ?? '-'}</p>
      <p>Urgency indicator: <b>{res.urgency.level}</b> <span className="text-slate-500">{res.urgency.reasons.join('; ')}</span></p>
      <h4 className="font-semibold">Similar existing complaints</h4>
      <ul className="space-y-1.5">{res.similar.map((s) => <li key={s.ref_id} className="rounded-lg border p-2"><b>{(s.similarity * 100).toFixed(0)}%</b> · {s.ward}, {s.district} · {s.description}</li>)}
        {!res.similar.length && <li className="text-slate-500">None above threshold.</li>}</ul>
      <p className="text-xs text-slate-500">{res.disclaimer} Re-run processing on the Dataset page to refresh clusters.</p>
    </div>)
  return (
    <form className="space-y-3" onSubmit={(e) => { e.preventDefault(); void submit() }}>
      <div><label className="label" htmlFor="d">Complaint (Hindi, English or Hinglish)</label>
        <textarea id="d" required minLength={5} rows={4} className="input" placeholder="e.g. Paani nahi aa raha hai / पानी नहीं आ रहा" value={f.description} onChange={(e) => set('description', e.target.value)} />
        <p className="mt-1 text-xs text-slate-500">Do not enter names, phone numbers or exact addresses.</p></div>
      <div className="grid grid-cols-2 gap-3">
        <div><label className="label" htmlFor="st">State</label><input id="st" className="input" placeholder="Madhya Pradesh" value={f.state} onChange={(e) => set('state', e.target.value)} /></div>
        <div><label className="label" htmlFor="di">District</label><input id="di" required list="districts" className="input" value={f.district} onChange={(e) => set('district', e.target.value)} />
          <datalist id="districts">{options?.districts.map((d) => <option key={d} value={d} />)}</datalist></div>
        <div><label className="label" htmlFor="w">Ward / area</label><input id="w" required className="input" placeholder="Ward 12" value={f.ward} onChange={(e) => set('ward', e.target.value)} /></div>
        <div><label className="label" htmlFor="c">Service category (optional)</label>
          <select id="c" className="input" value={f.category} onChange={(e) => set('category', e.target.value)}><option value="">Let AI predict</option>{CATEGORY_CODES.map((k) => <option key={k} value={k}>{label(k)}</option>)}</select></div>
        <div><label className="label" htmlFor="dt">Date</label><input id="dt" type="date" required className="input" value={f.complaint_date} onChange={(e) => set('complaint_date', e.target.value)} /></div>
      </div>
      <Button type="submit" disabled={busy}>{busy ? 'Submitting...' : 'Submit complaint'}</Button>
    </form>
  )
}
