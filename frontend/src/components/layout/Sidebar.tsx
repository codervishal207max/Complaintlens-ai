import { BarChart3, Database, FileSearch, Lightbulb, Repeat, Send, ShieldCheck, TrendingDown } from 'lucide-react'
import { NavLink } from 'react-router-dom'

const links = [
  { to: '/dashboard', label: 'Overview', icon: BarChart3 },
  { to: '/dashboard/complaint-portal', label: 'Submit / Track Demo', icon: Send },
  { to: '/dashboard/grievances', label: 'Grievance Explorer', icon: FileSearch },
  { to: '/dashboard/root-cause', label: 'Root-Cause Intelligence', icon: ShieldCheck },
  { to: '/dashboard/repeat', label: 'Repeat Complaints', icon: Repeat },
  { to: '/dashboard/actions', label: 'Preventive Actions', icon: Lightbulb },
  { to: '/dashboard/interventions', label: 'Intervention Impact', icon: TrendingDown },
  { to: '/dashboard/upload', label: 'Dataset & Processing', icon: Database },
]
export default function Sidebar() {
  return (
    <aside className="hidden w-60 shrink-0 border-r border-slate-200 bg-white md:block">
      <div className="flex h-16 items-center gap-3 border-b border-slate-200 px-5">
        <div className="grid h-9 w-9 place-items-center rounded-xl border border-brand-600/30 bg-brand-50">
          <img src="/logo.svg" alt="" className="h-5 w-5" />
        </div>
        <div>
          <div className="text-sm font-semibold text-brand-900">ComplaintLens</div>
          <div className="text-[10px] font-semibold uppercase tracking-[0.18em] text-slate-500">Intelligence</div>
        </div>
      </div>
      <nav className="space-y-1 px-3 py-4">
        {links.map(({ to, label, icon: Icon }) => (
          <NavLink key={to} to={to} end={to === '/dashboard'}
            className={({ isActive }) => `flex items-center gap-3 rounded-lg px-3 py-2 text-sm ${isActive ? 'bg-brand-50 font-medium text-brand-700' : 'text-slate-600 hover:bg-slate-100'}`}>
            <Icon size={17} /> {label}
          </NavLink>
        ))}
      </nav>
    </aside>
  )
}
