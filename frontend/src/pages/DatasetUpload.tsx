import { Database, Play, Upload } from 'lucide-react'
import { useRef, useState } from 'react'
import Button from '../components/common/Button'
import Loader from '../components/common/Loader'
import { useToast } from '../components/common/Toast'
import PageHeader from '../components/layout/PageHeader'
import { analyticsService } from '../services/analyticsService'
import type { EvaluationResult } from '../types/analytics'
import { errMsg, pct } from '../utils/formatters'

export default function DatasetUpload() {
  const file = useRef<HTMLInputElement>(null)
  const [replace, setReplace] = useState(false)
  const [busy, setBusy] = useState('')
  const [result, setResult] = useState<unknown>(null)
  const [ev, setEv] = useState<EvaluationResult | null>(null)
  const toast = useToast()
  const run = async (name: string, fn: () => Promise<unknown>, ok: string) => {
    setBusy(name)
    try { setResult(await fn()); toast(ok, 'success') } catch (e) { toast(errMsg(e), 'error') } finally { setBusy('') }
  }
  const m = ev?.measured as { classification?: Record<string, number | string>; similarity?: Record<string, number | string | null>; note?: string } | undefined
  const reviews = ev?.requires_human_review_or_deployment.root_cause_review_acceptance as {
    status?: string; reviewed?: number; accepted?: number; rejected?: number; needs_revision?: number
    acceptance_rate?: number | null
  } | undefined
  return (
    <>
      <PageHeader title="Dataset Upload & Processing" subtitle="Load the bundled SYNTHETIC demo dataset or upload your own de-identified CSV, then run the analytics pipeline." />
      <div className="grid gap-4 lg:grid-cols-2">
        <div className="card space-y-3 p-4">
          <h3 className="flex items-center gap-2 text-sm font-semibold"><Database size={16} /> Demo dataset</h3>
          <p className="text-sm text-slate-600">About 1,500 synthetic complaints (Hindi / English / Hinglish). Not official government data.</p>
          <Button disabled={!!busy} onClick={() => run('demo', analyticsService.loadDemo, 'Demo data loaded and analyzed')}>Load demo data & analyze</Button>
        </div>
        <div className="card space-y-3 p-4">
          <h3 className="flex items-center gap-2 text-sm font-semibold"><Upload size={16} /> Upload CSV</h3>
          <p className="text-xs text-slate-500">Required columns: description, district, ward, complaint_date. Optional: complaint_id, state, language, category, department, status, resolution_date, resolution_action, reopen_count, is_synthetic. Use one complaint per row, aggregated locations, ISO dates (YYYY-MM-DD), and de-identified text.</p>
          <input ref={file} type="file" accept=".csv" className="text-sm" aria-label="CSV file" />
          <label className="flex items-center gap-2 text-sm"><input type="checkbox" checked={replace} onChange={(e) => setReplace(e.target.checked)} /> Replace existing data</label>
          <Button disabled={!!busy} onClick={() => { const f = file.current?.files?.[0]; if (!f) return toast('Choose a CSV file first', 'error'); void run('upload', () => analyticsService.upload(f, replace), 'Upload processed') }}>Upload & analyze</Button>
        </div>
      </div>
      <div className="mt-4 flex gap-2">
        <Button variant="secondary" disabled={!!busy} onClick={() => run('process', analyticsService.process, 'Processing complete')}><Play size={15} /> Re-run processing</Button>
        <Button variant="secondary" disabled={!!busy} onClick={async () => { setBusy('eval'); try { setEv(await analyticsService.evaluation(true)) } catch (e) { toast(errMsg(e), 'error') } finally { setBusy('') } }}>Run evaluation</Button>
      </div>
      {busy && <Loader text={busy === 'eval' ? 'Evaluating...' : 'Processing - embeddings and clustering can take a minute...'} />}
      {result != null && !busy && <pre className="card mt-4 overflow-x-auto p-4 text-xs">{JSON.stringify(result, null, 2)}</pre>}
      {ev && (
        <div className="card mt-4 space-y-3 p-4 text-sm">
          <h3 className="font-semibold">Evaluation</h3>
          <p className="rounded-lg bg-amber-50 p-2 text-xs text-amber-900">{ev.disclaimer} Classification and similarity were measured on synthetic template-generated text, so scores are optimistic.</p>
          {m?.note && <p>{m.note}</p>}
          {m?.classification && <p>Classification (macro): precision {pct(Number(m.classification.precision_macro), 1)}, recall {pct(Number(m.classification.recall_macro), 1)}, F1 {pct(Number(m.classification.f1_macro), 1)} on {m.classification.n} held-out rows.</p>}
          {m?.similarity && <p>Similar-complaint retrieval ({String(m.similarity.backend)}): precision@{String(m.similarity.k)} {pct(Number(m.similarity.precision_at_k_same_category), 1)}; cross-language {pct(Number(m.similarity.cross_language_precision), 1)}.</p>}
          <p>Repeat complaint rate: {pct(ev.computed_from_data.repeat_complaint_rate, 1)} · Intervention closure: {ev.computed_from_data.intervention_closure.rate == null ? 'n/a' : pct(ev.computed_from_data.intervention_closure.rate)} ({ev.computed_from_data.intervention_closure.closed}/{ev.computed_from_data.intervention_closure.total})</p>
          <p>Root-cause review acceptance: {reviews?.reviewed ? `${pct(reviews.acceptance_rate ?? 0, 1)} (${reviews.accepted}/${reviews.reviewed} latest cluster reviews)` : 'No officer reviews recorded yet'}.</p>
          <p className="text-slate-500">Time to identify recurring issues still requires real pilot timing data. Feedback is not linked to verified officer identities in this prototype.</p>
        </div>)}
    </>
  )
}
