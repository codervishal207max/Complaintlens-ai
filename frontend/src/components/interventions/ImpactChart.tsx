import { Bar, BarChart, CartesianGrid, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import type { ImpactResult } from '../../types/intervention'
import { pct } from '../../utils/formatters'

export default function ImpactChart({ impact }: { impact: ImpactResult }) {
  return (
    <div className="space-y-4">
      <div className="grid gap-3 sm:grid-cols-2">
        {Object.entries(impact.windows).map(([days, w]) => (
          <div key={days} className="rounded-lg border border-slate-200 p-3 text-sm">
            <p className="font-semibold">{days}-day comparison</p>
            {w.status === 'pending' ? <p className="mt-1 text-slate-500">{w.message}</p> : (
              <ul className="mt-1 space-y-0.5">
                <li>Before: {w.before_count} complaints · repeat {pct(w.before_repeat_rate)}</li>
                <li>After: {w.after_count} complaints · repeat {pct(w.after_repeat_rate)}</li>
                <li>Estimated recurrence change: <b>{w.estimated_recurrence_change_pct == null ? 'n/a' : `${w.estimated_recurrence_change_pct}%`}</b></li>
              </ul>)}
          </div>))}
      </div>
      <div className="h-56" role="img" aria-label="Weekly complaints around the action date">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={impact.trend}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
            <XAxis dataKey="week_offset" tick={{ fontSize: 11 }} label={{ value: 'Weeks relative to action', position: 'insideBottom', offset: -2, fontSize: 11 }} />
            <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
            <Tooltip />
            <ReferenceLine x={0} stroke="#dc2626" strokeDasharray="4 4" />
            <Bar dataKey="complaints" fill="#1e40af" />
          </BarChart>
        </ResponsiveContainer>
      </div>
      <p className="rounded-lg bg-amber-50 p-3 text-xs text-amber-900">{impact.caveat}</p>
    </div>
  )
}
