import type { LucideIcon } from 'lucide-react'

export default function StatCard({ label, value, icon: Icon, tone = 'text-brand-700' }: { label: string; value: string; icon: LucideIcon; tone?: string }) {
  return (
    <div className="card flex items-center gap-3 p-4">
      <div className={`rounded-lg bg-slate-100 p-2 ${tone}`}><Icon size={20} /></div>
      <div>
        <p className="text-xs uppercase tracking-wide text-slate-500">{label}</p>
        <p className="text-xl font-semibold">{value}</p>
      </div>
    </div>
  )
}
