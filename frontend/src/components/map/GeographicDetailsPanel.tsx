import { Link } from 'react-router-dom'
import type { AreaAnalysis } from '../../types/geo'
import { label, num, pct } from '../../utils/formatters'
import ConfidenceIndicator from '../root-cause/ConfidenceIndicator'
import EmptyState, { ErrorState } from '../common/EmptyState'
import Loader from '../common/Loader'
import { RISK_COLORS } from './mapUtils'

const prio: Record<string, string> = { High: 'bg-red-100 text-red-800', Medium: 'bg-amber-100 text-amber-800', Low: 'bg-emerald-100 text-emerald-800' }

export default function GeographicDetailsPanel({ analysis, loading, error, onRetry }: {
  analysis: AreaAnalysis | null; loading: boolean; error: string | null; onRetry: () => void
}) {
  if (loading) return <div className="card"><Loader text="Loading area analysis..." /></div>
  if (error) return <div className="card"><ErrorState message={error} onRetry={onRetry} /></div>
  if (!analysis) return <div className="card"><EmptyState title="Select an area" hint="Click a state, district or ward (or a hotspot circle) to see complaint analytics, probable root cause and recommended action." /></div>
  const { area, stats: s } = analysis
  const grid: [string, string][] = [
    ['Total complaints', num(s.total)], ['Repeat complaints', num(s.repeat)], ['Repeat rate', pct(s.repeat_rate, 1)],
    ['Resolved', num(s.resolved)], ['Reopened', num(s.reopened)], ['Open', num(s.open)],
    ['Most common category', s.top_category ? label(s.top_category) : '-'],
    ['Most frequent recurring issue', s.top_recurring_issue ? label(s.top_recurring_issue) : '-'],
    ['High-risk clusters', num(s.high_risk_clusters)],
  ]
  const max = Math.max(1, ...analysis.category_breakdown.map((c) => c.count))
  return (
    <div className="card max-h-[780px] space-y-4 overflow-y-auto p-4" aria-live="polite">
      <div className="flex items-start justify-between gap-2">
        <div><p className="text-xs uppercase tracking-wide text-slate-500">{area.level}</p><h3 className="text-lg font-semibold">{area.name}</h3></div>
        <span className="rounded-full px-2.5 py-0.5 text-xs font-medium text-slate-900" style={{ background: RISK_COLORS[s.risk_class] }}>{s.risk_class}</span>
      </div>
      {s.total === 0 ? <EmptyState title="No complaints in this area" hint="Nothing matches the current filters here." /> : (
        <>
          <dl className="grid grid-cols-2 gap-2 text-sm">{grid.map(([k, v]) => <div key={k} className="rounded-lg bg-slate-50 p-2"><dt className="text-xs text-slate-500">{k}</dt><dd className="font-semibold">{v}</dd></div>)}</dl>
          <div><h4 className="label">Complaints by category</h4>
            <ul className="space-y-1">{analysis.category_breakdown.map((c) => (
              <li key={c.category} className="text-xs"><div className="flex justify-between"><span>{c.label}</span><span>{c.count}</span></div>
                <div className="h-1.5 rounded bg-slate-100"><div className="h-1.5 rounded bg-brand-600" style={{ width: `${(c.count / max) * 100}%` }} /></div></li>))}</ul></div>
          <div>
            <h4 className="label">AI hotspot intelligence ({analysis.hotspot_count} recurring cluster{analysis.hotspot_count === 1 ? '' : 's'})</h4>
            {!analysis.hotspots.length && <p className="text-sm text-slate-500">No recurring cluster detected in this area for the current filters.</p>}
            <div className="space-y-3">{analysis.hotspots.map((h) => (
              <div key={h.cluster_id} className="rounded-lg border border-slate-200 p-3 text-sm">
                <p className="font-medium">{h.category_label}: {h.title}</p>
                <p className="text-xs text-slate-500">{h.complaints} related complaints ({h.last_30d} in the last 30 days) · {h.department} · repeat {pct(h.repeat_rate)} · trend {h.trend}</p>
                {h.concentration != null && <p className="text-xs text-slate-500">Geographic concentration: {pct(h.concentration)} of this service's complaints in the district</p>}
                <div className="mt-2"><ConfidenceIndicator level={h.confidence ?? 'Insufficient'} /></div>
                <p className="mt-2"><span className="label inline">Probable cause (hypothesis)</span><br />{h.probable_root_cause}</p>
                {h.evidence_points.length > 0 && <ul className="mt-1 list-disc pl-5 text-xs text-slate-600">{h.evidence_points.map((e, i) => <li key={i}>{e}</li>)}</ul>}
                {h.recommendation && (
                  <div className="mt-2 rounded-lg bg-slate-50 p-2">
                    <p className="flex items-center gap-2"><span className="label mb-0">Recommended action</span><span className={`rounded-full px-2 py-0.5 text-xs ${prio[h.recommendation.priority]}`}>{h.recommendation.priority}</span></p>
                    <p>{h.recommendation.action}</p>
                    <p className="mt-1 text-xs text-slate-500">Verify with: {h.recommendation.verification_requirements} · monitor {h.recommendation.monitoring_period_days} days</p>
                  </div>)}
                <Link className="mt-2 inline-block text-xs text-brand-700 underline" to={`/dashboard/root-cause?cluster=${h.cluster_id}`}>Open full root-cause report</Link>
              </div>))}</div>
          </div>
        </>)}
      <p className="text-xs text-slate-500">{analysis.disclaimer}{analysis.synthetic_data && ' Data shown includes synthetic demo records.'}</p>
    </div>
  )
}
