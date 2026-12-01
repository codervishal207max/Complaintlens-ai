export default function ConfidenceIndicator({ level, score }: { level: string; score?: number }) {
  const map: Record<string, [string, number]> = { High: ['bg-emerald-500', 3], Medium: ['bg-amber-500', 2], Low: ['bg-orange-500', 1], Insufficient: ['bg-slate-400', 0] }
  const [color, bars] = map[level] ?? map.Insufficient
  return (
    <div className="flex items-center gap-2" title={score != null ? `score ${score}` : undefined}>
      <div className="flex gap-0.5" aria-hidden>
        {[1, 2, 3].map((i) => <span key={i} className={`h-3 w-2 rounded-sm ${i <= bars ? color : 'bg-slate-200'}`} />)}
      </div>
      <span className="text-xs font-medium text-slate-600">Confidence: {level}</span>
    </div>
  )
}
