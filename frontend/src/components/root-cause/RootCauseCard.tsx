import { Lightbulb } from 'lucide-react'
import type { RootCause } from '../../types/analytics'
import ConfidenceIndicator from './ConfidenceIndicator'

export default function RootCauseCard({ rc }: { rc: RootCause }) {
  const insufficient = rc.hypothesis.key === 'insufficient'
  return (
    <div className={`card border-l-4 p-4 ${insufficient ? 'border-l-slate-400' : 'border-l-brand-600'}`}>
      <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
        <h3 className="flex items-center gap-2 text-sm font-semibold"><Lightbulb size={16} /> Probable root cause (hypothesis)</h3>
        <ConfidenceIndicator level={rc.confidence} score={rc.hypothesis.confidence_score} />
      </div>
      <p className="text-sm">{rc.hypothesis.probable_root_cause}</p>
      <ul className="mt-3 list-disc space-y-1 pl-5 text-sm text-slate-600">
        {rc.hypothesis.evidence_points.map((p, i) => <li key={i}>{p}</li>)}
      </ul>
      <div className="mt-3 rounded-lg bg-slate-50 p-3 text-sm">
        <p className="mb-1 text-xs font-medium uppercase text-slate-500">Explanation ({rc.source === 'llm' ? 'AI-generated, validated' : 'rule-based'})</p>
        <p>{rc.narrative.summary}</p>
        <p className="mt-2 text-xs text-slate-500">{rc.narrative.confidence_rationale}</p>
        <ul className="mt-2 list-disc pl-5 text-xs text-slate-500">{rc.narrative.caveats.map((c, i) => <li key={i}>{c}</li>)}</ul>
      </div>
    </div>
  )
}
