import { ClipboardCheck } from 'lucide-react'
import { Link } from 'react-router-dom'
import type { Recommendation } from '../../types/analytics'
import Button from '../common/Button'

const tone = { High: 'bg-red-100 text-red-800', Medium: 'bg-amber-100 text-amber-800', Low: 'bg-emerald-100 text-emerald-800' }

export default function ActionCard({ r, onRecord }: { r: Recommendation; onRecord: (r: Recommendation) => void }) {
  const rows: [string, string][] = [['Probable cause (hypothesis)', r.probable_cause], ['Recommended action', r.recommended_action],
    ['Expected outcome', r.expected_outcome], ['Monitoring period', `${r.monitoring_period_days} days`], ['Verification required', r.verification_requirements]]
  return (
    <div className="card p-4">
      <div className="flex flex-wrap items-start justify-between gap-2">
        <div><h3 className="font-semibold">{r.issue}</h3>{r.cluster_id && <Link className="text-xs text-brand-700 underline" to={`/dashboard/root-cause?cluster=${r.cluster_id}`}>View evidence</Link>}</div>
        <span className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${tone[r.priority]}`}>{r.priority} priority</span>
      </div>
      <h4 className="label mt-3">Evidence</h4>
      <ul className="list-disc pl-5 text-sm text-slate-600">{r.evidence.map((e, i) => <li key={i}>{e}</li>)}</ul>
      <dl className="mt-3 space-y-2 text-sm">{rows.map(([k, v]) => <div key={k}><dt className="label">{k}</dt><dd>{v}</dd></div>)}</dl>
      <div className="mt-3 flex items-center justify-between gap-2">
        <p className="text-xs text-slate-500">{r.disclaimer}</p>
        <Button variant="secondary" onClick={() => onRecord(r)}><ClipboardCheck size={15} /> Record intervention</Button>
      </div>
    </div>
  )
}
