import { Fragment, useState } from 'react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import EmptyState, { ErrorState } from '../components/common/EmptyState'
import Loader from '../components/common/Loader'
import { riskColor } from '../components/dashboard/RepeatIssueCard'
import PageHeader from '../components/layout/PageHeader'
import { useClusterDetail, useClusters } from '../hooks/useClusters'
import { pct } from '../utils/formatters'

export default function RepeatComplaintAnalysis() {
  const { data, loading, error, reload } = useClusters()
  const [open, setOpen] = useState<string | null>(null)
  const { data: d } = useClusterDetail(open)
  const chart = (data?.items ?? []).slice(0, 12).map((c) => ({ name: `${c.ward}, ${c.district}`.slice(0, 22), repeat: Math.round(c.metrics.repeat_rate * 100), score: c.risk_score }))
  return (
    <>
      <PageHeader title="Repeat Complaint & Resolution Quality" subtitle="Transparent rule-based indicator of whether complaints come back after resolution. It describes service-delivery patterns for a location and service - never individual officers." />
      {loading && <Loader />}
      {error && <ErrorState message={error} onRetry={reload} />}
      {data && !data.items.length && <EmptyState title="No clusters yet" hint="Run processing on the Dataset page." />}
      {data && data.items.length > 0 && (
        <div className="space-y-4">
          <div className="card p-4"><h3 className="mb-3 text-sm font-semibold">Repeat rate (%) and resolution-quality risk score by cluster</h3>
            <div className="h-64" role="img" aria-label="Repeat rate and risk score by cluster">
              <ResponsiveContainer width="100%" height="100%"><BarChart data={chart}><CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="name" tick={{ fontSize: 10 }} interval={0} angle={-25} textAnchor="end" height={60} /><YAxis tick={{ fontSize: 11 }} /><Tooltip />
                <Bar dataKey="repeat" name="Repeat rate %" fill="#1e40af" /><Bar dataKey="score" name="Risk score" fill="#dc2626" /></BarChart></ResponsiveContainer></div></div>
          <div className="card overflow-x-auto">
            <table className="min-w-full divide-y divide-slate-200"><thead><tr>{['Cluster', 'Complaints', 'Repeat', 'Reopen', 'Trend', 'Resolution quality'].map((h) => <th key={h} className="th">{h}</th>)}</tr></thead>
              <tbody className="divide-y divide-slate-100">{data.items.map((c) => (
                <Fragment key={c.id}>
                  <tr className="cursor-pointer hover:bg-slate-50" onClick={() => setOpen(open === c.id ? null : c.id)}>
                    <td className="td font-medium">{c.title}</td><td className="td">{c.size}</td><td className="td">{pct(c.metrics.repeat_rate)}</td><td className="td">{pct(c.metrics.reopen_rate)}</td>
                    <td className="td">{c.metrics.trend}</td><td className="td"><span className={`rounded-full px-2 py-0.5 text-xs ${riskColor(c.risk_level)}`}>{c.risk_level} · {c.risk_score}/100</span></td></tr>
                  {open === c.id && d && (
                    <tr><td colSpan={6} className="bg-slate-50 px-4 py-3">
                      <p className="mb-2 text-xs font-medium uppercase text-slate-500">How the score was calculated</p>
                      <ul className="space-y-1 text-sm">{d.quality.signals.map((s) => <li key={s.signal} className={s.triggered ? 'text-red-700' : 'text-slate-500'}>
                        {s.triggered ? '●' : '○'} {s.rule} - value {String(s.value)} {s.triggered && <b>(+{s.points})</b>}</li>)}</ul>
                      <p className="mt-2 text-xs text-slate-500">{d.quality.note}</p></td></tr>)}
                </Fragment>))}</tbody></table></div>
        </div>)}
    </>
  )
}
