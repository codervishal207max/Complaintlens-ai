import type { Legend } from '../../types/geo'
import { pct } from '../../utils/formatters'
import { RISK_COLORS } from './mapUtils'

export default function MapLegend({ legend, as_of }: { legend: Legend | null; as_of?: string | null }) {
  if (!legend) return null
  return (
    <div className="card p-3 text-xs" aria-label="Map legend">
      <p className="mb-2 font-semibold text-slate-700">Repeat-complaint rate</p>
      <ul className="grid grid-cols-2 gap-x-4 gap-y-1 sm:grid-cols-5">
        {legend.classes.map((c) => (
          <li key={c.class} className="flex items-center gap-2">
            <span className="h-3 w-3 shrink-0 rounded-sm border border-slate-400" style={{ background: RISK_COLORS[c.class] }} />
            <span><b>{c.class === 'Low' ? 'Low (green)' : c.class === 'Moderate' ? 'Moderate (yellow)' : c.class === 'High' ? 'High (orange)' : c.class === 'Critical' ? 'Critical (red)' : c.class}</b><br />{c.range}</span>
          </li>))}
      </ul>
      <p className="mt-2 text-slate-500">Classes are calculated from {legend.method}; areas under {pct(legend.absolute_floor)} are never High/Critical. Circles mark aggregated recurring-issue hotspots.{as_of && ` Data up to ${as_of}.`}</p>
    </div>
  )
}
