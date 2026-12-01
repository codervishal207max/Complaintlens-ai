import { Sparkles } from 'lucide-react'
import { useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import Button from '../components/common/Button'
import EmptyState, { ErrorState } from '../components/common/EmptyState'
import Loader from '../components/common/Loader'
import { useToast } from '../components/common/Toast'
import { riskColor } from '../components/dashboard/RepeatIssueCard'
import PageHeader from '../components/layout/PageHeader'
import EvidencePanel from '../components/root-cause/EvidencePanel'
import RootCauseCard from '../components/root-cause/RootCauseCard'
import RootCauseReviewPanel from '../components/root-cause/RootCauseReviewPanel'
import { useClusterDetail, useClusters } from '../hooks/useClusters'
import { analyticsService } from '../services/analyticsService'
import { errMsg } from '../utils/formatters'

export default function RootCauseIntelligence() {
  const [params, setParams] = useSearchParams()
  const { data: list, loading, error, reload } = useClusters()
  const selected = params.get('cluster') ?? list?.items[0]?.id ?? null
  const { data: d, loading: dl, reload: reloadDetail } = useClusterDetail(selected)
  const [busy, setBusy] = useState(false)
  const toast = useToast()
  const explain = async () => {
    if (!selected) return
    setBusy(true)
    try { const r = await analyticsService.analyze(selected); toast(r.source === 'llm' ? 'AI explanation generated and validated' : 'LLM unavailable - showing rule-based explanation', r.source === 'llm' ? 'success' : 'info'); reloadDetail() }
    catch (e) { toast(errMsg(e), 'error') } finally { setBusy(false) }
  }
  return (
    <>
      <PageHeader title="Root-Cause Intelligence" subtitle="Recurring issue clusters with evidence-backed root-cause hypotheses. Causes are never presented as confirmed." />
      {loading && <Loader />}
      {error && <ErrorState message={error} onRetry={reload} />}
      {list && !list.items.length && <EmptyState title="No clusters yet" hint="Load the demo dataset and run processing on the Dataset page." />}
      {list && list.items.length > 0 && (
        <div className="grid gap-4 lg:grid-cols-[320px_1fr]">
          <div className="card max-h-[75vh] overflow-y-auto p-2">
            {list.items.map((c) => (
              <button key={c.id} onClick={() => setParams({ cluster: c.id })} className={`mb-1 w-full rounded-lg p-2.5 text-left text-sm ${c.id === selected ? 'bg-brand-50' : 'hover:bg-slate-50'}`}>
                <span className="font-medium">{c.title}</span>
                <span className="mt-1 flex items-center gap-2 text-xs text-slate-500">{c.size} complaints <span className={`rounded-full px-1.5 py-0.5 ${riskColor(c.risk_level)}`}>{c.risk_level}</span></span>
              </button>))}
          </div>
          <div className="space-y-4">
            {dl && <Loader />}
            {d && !dl && (
              <>
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div><h2 className="text-lg font-semibold">{d.title}</h2><p className="text-xs text-slate-500">{d.id} · {d.department}</p></div>
                  <Button variant="secondary" disabled={busy} onClick={explain}><Sparkles size={15} /> {busy ? 'Generating...' : 'Generate AI explanation'}</Button>
                </div>
                {d.root_cause && <RootCauseCard rc={d.root_cause} />}
                {d.root_cause && selected && <RootCauseReviewPanel key={selected} clusterId={selected} hypothesis={d.root_cause.hypothesis} />}
                <EvidencePanel c={d} />
                <p className="text-xs text-slate-500">{d.disclaimer}</p>
              </>)}
          </div>
        </div>)}
    </>
  )
}
