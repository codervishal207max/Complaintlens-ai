import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { complaintService } from '../../services/complaintService'
import type { Complaint } from '../../types/complaint'
import { CATEGORY_CODES } from '../../utils/constants'
import { errMsg, label, pct, shortDate } from '../../utils/formatters'
import { useToast } from '../common/Toast'
import Loader from '../common/Loader'

export default function ComplaintDetails({ refId, onChanged }: { refId: string; onChanged?: () => void }) {
  const [c, setC] = useState<Complaint | null>(null)
  const [err, setErr] = useState('')
  const toast = useToast()
  useEffect(() => { complaintService.detail(refId).then(setC).catch((e) => setErr(errMsg(e))) }, [refId])
  if (err) return <p className="text-sm text-red-700">{err}</p>
  if (!c) return <Loader />
  const fix = async (cat: string) => {
    try { setC(await complaintService.correct(c.ref_id, cat)); toast('Category updated', 'success'); onChanged?.() } catch (e) { toast(errMsg(e), 'error') }
  }
  return (
    <div className="space-y-4 text-sm">
      <p className="rounded-lg bg-slate-50 p-3">{c.description}</p>
      <dl className="grid grid-cols-2 gap-2">
        {[['ID', c.ref_id], ['Date', shortDate(c.complaint_date)], ['Location', `${c.ward}, ${c.district}`], ['Department', c.department ?? '-'],
          ['Status', c.status], ['Urgency (rule-based)', c.urgency ?? '-'], ['Resolution', c.resolution_action || '-'], ['Reopened', String(c.reopen_count)]]
          .map(([k, v]) => <div key={k}><dt className="label">{k}</dt><dd>{v}</dd></div>)}
      </dl>
      <div>
        <label className="label" htmlFor="cat">Category {c.category_corrected && '(corrected by officer)'}</label>
        <select id="cat" className="input" value={c.category ?? ''} onChange={(e) => fix(e.target.value)}>
          <option value="" disabled>Unassigned</option>{CATEGORY_CODES.map((k) => <option key={k} value={k}>{label(k)}</option>)}</select>
        {c.predicted_category && <p className="mt-1 text-xs text-slate-500">AI prediction: {label(c.predicted_category)} {c.predicted_confidence != null && `(${pct(c.predicted_confidence)})`}</p>}
      </div>
      {c.cluster_id && <Link className="text-brand-700 underline" to={`/dashboard/root-cause?cluster=${c.cluster_id}`}>View recurring-issue cluster {c.cluster_id}</Link>}
      <div>
        <h4 className="mb-1 font-semibold">Similar complaints</h4>
        <p className="mb-2 text-xs text-slate-500">Similarity scores show wording/meaning overlap only; they do not prove the same root cause.</p>
        <ul className="space-y-1.5">{c.similar?.map((s) => (
          <li key={s.ref_id} className="rounded-lg border border-slate-200 p-2">
            <span className="mr-2 rounded bg-brand-50 px-1.5 text-xs font-medium text-brand-700">{(s.similarity * 100).toFixed(0)}%{s.is_near_duplicate && ' · near-duplicate'}</span>
            <span className="text-xs text-slate-500">{s.ref_id} · {s.ward}, {s.district} · {s.language}</span><br />{s.description}</li>))}
          {!c.similar?.length && <li className="text-slate-500">No similar complaints above the threshold.</li>}</ul>
      </div>
    </div>
  )
}
