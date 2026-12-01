import type { ClusterDetail } from '../../types/analytics'
import { label, pct, shortDate } from '../../utils/formatters'

export default function EvidencePanel({ c }: { c: ClusterDetail }) {
  const m = c.metrics, ev = c.evidence
  const rows: [string, string][] = [
    ['Complaints', String(m.total)], ['Period', `${shortDate(m.first_complaint)} - ${shortDate(m.last_complaint)}`],
    ['Repeat rate', pct(m.repeat_rate)], ['Reopen rate', pct(m.reopen_rate)], ['Trend', `${m.trend} (${m.last_30d} vs ${m.prior_30d})`],
    ['Avg resolution', m.avg_resolution_days != null ? `${m.avg_resolution_days} days` : '-'],
    ['Geographic concentration', ev ? `${pct(ev.geographic_concentration)} of district's ${label(c.category_code).toLowerCase()} complaints` : '-'],
  ]
  return (
    <div className="card p-4">
      <h3 className="mb-3 text-sm font-semibold">Supporting evidence</h3>
      <dl className="grid grid-cols-1 gap-x-6 gap-y-1 text-sm sm:grid-cols-2">
        {rows.map(([k, v]) => <div key={k} className="flex justify-between border-b border-slate-100 py-1"><dt className="text-slate-500">{k}</dt><dd className="text-right font-medium">{v}</dd></div>)}
      </dl>
      {ev && (
        <>
          <h4 className="mb-1 mt-4 text-xs font-medium uppercase text-slate-500">Cues found in complaint text</h4>
          <div className="flex flex-wrap gap-1.5">{Object.entries(ev.concept_shares).slice(0, 8).map(([k, v]) =>
            <span key={k} className="rounded-full bg-slate-100 px-2 py-0.5 text-xs">{label(k)} {pct(v)}</span>)}</div>
          <h4 className="mb-1 mt-4 text-xs font-medium uppercase text-slate-500">Recorded resolution actions</h4>
          <ul className="text-sm">{Object.entries(ev.resolution_actions).map(([k, v]) => <li key={k}>{k} <span className="text-slate-500">x {v}</span></li>)}
            {!Object.keys(ev.resolution_actions).length && <li className="text-slate-500">None recorded</li>}</ul>
          <h4 className="mb-1 mt-4 text-xs font-medium uppercase text-slate-500">Example complaints</h4>
          <ul className="space-y-1.5">{ev.examples.map((e) => (
            <li key={e.id} className="rounded-lg bg-slate-50 p-2 text-sm"><span className="text-xs text-slate-500">{e.id} · {e.language} · {e.status} · {shortDate(e.date)}</span><br />{e.text}</li>))}</ul>
        </>
      )}
    </div>
  )
}
