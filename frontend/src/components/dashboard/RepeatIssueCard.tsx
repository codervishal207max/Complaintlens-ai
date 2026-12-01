import { Link } from 'react-router-dom'
import type { TopCluster } from '../../types/analytics'
import { pct } from '../../utils/formatters'

export const riskColor = (l: string) =>
  l.startsWith('High') ? 'bg-red-100 text-red-800' : l.startsWith('Moderate') ? 'bg-amber-100 text-amber-800' : 'bg-emerald-100 text-emerald-800'

export default function RepeatIssueCard({ c }: { c: TopCluster }) {
  return (
    <Link to={`/dashboard/root-cause?cluster=${c.id}`} className="block rounded-lg border border-slate-200 p-3 hover:border-brand-600">
      <div className="flex items-start justify-between gap-2">
        <p className="text-sm font-medium">{c.title}</p>
        <span className={`shrink-0 rounded-full px-2 py-0.5 text-xs ${riskColor(c.risk_level)}`}>{c.risk_level}</span>
      </div>
      <p className="mt-1 text-xs text-slate-500">{c.size} complaints · repeat rate {pct(c.repeat_rate)} · score {c.risk_score}/100</p>
    </Link>
  )
}
