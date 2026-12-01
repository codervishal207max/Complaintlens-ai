import { AlertTriangle, CheckCircle2, Clock, FileText, FolderOpen, RotateCcw, Send, Siren } from 'lucide-react'
import { Suspense, lazy, useState } from 'react'
import { Link } from 'react-router-dom'
import Button from '../components/common/Button'
import EmptyState, { ErrorState } from '../components/common/EmptyState'
import Loader from '../components/common/Loader'
import ComplaintTrendChart from '../components/dashboard/ComplaintTrendChart'
import DepartmentChart from '../components/dashboard/DepartmentChart'
import RepeatIssueCard from '../components/dashboard/RepeatIssueCard'
import StatCard from '../components/dashboard/StatCard'
import ComplaintFilters, { type FilterState } from '../components/grievances/ComplaintFilters'
import PageHeader from '../components/layout/PageHeader'
import { useDashboard, useFilterOptions } from '../hooks/useDashboard'
import { label, num, pct } from '../utils/formatters'

const GrievanceHotspotMap = lazy(() => import('../components/map/GrievanceHotspotMap'))

export default function Dashboard() {
  const [f, setF] = useState<FilterState>({})
  const { data, loading, error, reload } = useDashboard(f)
  const { data: opts } = useFilterOptions()
  const t = data?.totals
  return (
    <>
      <PageHeader title="Executive Overview" subtitle={`Live figures computed from the database${data?.as_of ? ` (data up to ${data.as_of})` : ''}.`}
        actions={<Link to="/dashboard/complaint-portal"><Button><Send size={15} /> Submit / track demo</Button></Link>} />
      <ComplaintFilters value={f} onChange={setF} options={opts} />
      {loading && <Loader />}
      {error && <ErrorState message={error} onRetry={reload} />}
      {data && t && t.total === 0 && (
        <EmptyState title="No complaints match these filters" hint="Load the synthetic demo dataset or upload a CSV to begin."
          action={<Link className="text-brand-700 underline" to="/dashboard/upload">Go to Dataset & Processing</Link>} />)}
      {data && t && t.total > 0 && (
        <div className="space-y-5">
          <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
            <StatCard label="Total complaints" value={num(t.total)} icon={FileText} />
            <StatCard label="Resolved" value={num(t.resolved)} icon={CheckCircle2} tone="text-emerald-600" />
            <StatCard label="Open" value={num(t.open)} icon={FolderOpen} tone="text-amber-600" />
            <StatCard label="Reopened" value={num(t.reopened)} icon={RotateCcw} tone="text-red-600" />
            <StatCard label="Repeat complaint rate" value={pct(t.repeat_rate, 1)} icon={AlertTriangle} tone="text-red-600" />
            <StatCard label="Avg resolution time" value={t.avg_resolution_days != null ? `${t.avg_resolution_days} days` : '-'} icon={Clock} />
            <StatCard label="High-risk clusters" value={num(t.high_risk_clusters)} icon={Siren} tone="text-red-600" />
          </div>
          <section aria-labelledby="hotspot-map-title" className="card p-4">
            <h2 id="hotspot-map-title" className="text-base font-semibold">AI Grievance Hotspot Map</h2>
            <p className="mb-3 text-sm text-slate-500">Drill down India &rarr; State &rarr; District &rarr; Ward. Colours show the repeat-complaint rate calculated from the data; click an area for evidence-based root-cause hypotheses.</p>
            <Suspense fallback={<Loader text="Loading map..." />}><GrievanceHotspotMap /></Suspense>
          </section>
          <div className="grid gap-4 lg:grid-cols-2">
            <ComplaintTrendChart data={data.trend} />
            <DepartmentChart title="Complaints by department" data={data.by_department} />
            <DepartmentChart title="Complaints by district" data={data.by_district} />
            <DepartmentChart title="Complaints by service category" data={data.by_category.map((c) => ({ ...c, name: label(c.name) }))} />
          </div>
          <div className="grid gap-4 lg:grid-cols-2">
            <div className="card p-4"><h3 className="mb-3 text-sm font-semibold">High-risk recurring issues</h3>
              <div className="space-y-2">{data.top_clusters.map((c) => <RepeatIssueCard key={c.id} c={c} />)}
                {!data.top_clusters.length && <p className="text-sm text-slate-500">No clusters yet. Run processing on the Dataset page.</p>}</div></div>
            <div className="card p-4"><h3 className="mb-3 text-sm font-semibold">Emerging issue alerts</h3>
              <ul className="space-y-2 text-sm">{data.alerts.map((a, i) => (
                <li key={i} className="rounded-lg border border-amber-200 bg-amber-50 p-2"><b>{label(a.category)}</b> · {a.ward}, {a.district}<br /><span className="text-xs text-slate-600">{a.message}</span></li>))}
                {!data.alerts.length && <li className="text-slate-500">No sharply rising issues in the last 30 days.</li>}</ul></div>
          </div>
        </div>)}
    </>
  )
}
