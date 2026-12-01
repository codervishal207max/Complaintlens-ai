import { useState } from 'react'
import { useAsync } from '../../hooks/useAsync'
import { analyticsService } from '../../services/analyticsService'
import type { Hypothesis, RootCauseReview } from '../../types/analytics'
import { errMsg } from '../../utils/formatters'
import { useToast } from '../common/Toast'
import { ErrorState } from '../common/EmptyState'
import Loader from '../common/Loader'

const decisions: { value: RootCauseReview['decision']; label: string; style: string }[] = [
  { value: 'accepted', label: 'Accept hypothesis', style: 'border-emerald-500/30 text-emerald-300 hover:bg-emerald-500/10' },
  { value: 'rejected', label: 'Not supported', style: 'border-red-500/30 text-red-300 hover:bg-red-500/10' },
  { value: 'needs_revision', label: 'Needs revision', style: 'border-amber-500/30 text-amber-200 hover:bg-amber-500/10' },
]

export default function RootCauseReviewPanel({ clusterId, hypothesis }: { clusterId: string; hypothesis: Hypothesis }) {
  const { data: review, loading, error, reload, setData } = useAsync(
    () => analyticsService.rootCauseReview(clusterId), [clusterId],
  )
  const [note, setNote] = useState('')
  const [busy, setBusy] = useState(false)
  const toast = useToast()
  const reviewIsCurrent = !review || JSON.stringify(review.hypothesis_snapshot) === JSON.stringify(hypothesis)

  const submit = async (decision: RootCauseReview['decision']) => {
    setBusy(true)
    try {
      const saved = await analyticsService.submitRootCauseReview(clusterId, decision, note)
      setData(saved)
      setNote('')
      toast('Review feedback saved', 'success')
    } catch (e) {
      toast(errMsg(e), 'error')
    } finally {
      setBusy(false)
    }
  }

  return (
    <section className="card space-y-3 p-4" aria-labelledby="root-cause-review-title">
      <div>
        <h3 id="root-cause-review-title" className="text-sm font-semibold">Officer review feedback</h3>
        <p className="mt-1 text-xs text-slate-500">Review this as a hypothesis, not a confirmed finding. Notes are scrubbed for common PII patterns.</p>
      </div>
      {loading && <Loader text="Loading review..." />}
      {error && <ErrorState message={error} onRetry={() => { void reload() }} />}
      {review && (
        <div className="rounded-lg border border-slate-700 bg-slate-900/40 p-3 text-sm">
          <p>Latest review: <span className="font-semibold">{review.decision.replace('_', ' ')}</span>
            <span className="ml-2 text-xs text-slate-500">{new Date(review.created_at).toLocaleString()}</span></p>
          {!reviewIsCurrent && <p className="mt-1 text-xs text-amber-300">This review is for an earlier hypothesis version; submit a new review for the current one.</p>}
          {review.note && <p className="mt-2 text-slate-400">{review.note}</p>}
        </div>
      )}
      {!loading && !error && (
        <>
          <label htmlFor="root-cause-review-note" className="label">Optional review note</label>
          <textarea id="root-cause-review-note" className="input min-h-20 resize-y"
            maxLength={2000} value={note} onChange={(event) => setNote(event.target.value)}
            placeholder="Add evidence or context that supports your review. Do not include personal details." />
          <div className="flex flex-wrap gap-2">
            {decisions.map((item) => (
              <button key={item.value} type="button" disabled={busy}
                onClick={() => { void submit(item.value) }}
                className={`rounded-lg border px-3 py-2 text-xs font-medium transition disabled:opacity-50 ${item.style}`}>
                {busy ? 'Saving...' : item.label}
              </button>))}
          </div>
          <p className="text-xs text-amber-300/80">Prototype only: reviewer identity is not verified. Do not use this as an official sign-off.</p>
        </>
      )}
    </section>
  )
}
