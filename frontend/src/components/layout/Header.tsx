import { ArrowLeft } from 'lucide-react'
import { Link, NavLink } from 'react-router-dom'

export default function Header() {
  return (
    <header className="border-b border-slate-200 bg-white px-4 py-2 text-xs backdrop-blur">
      <div className="flex justify-end">
        <Link to="/" className="inline-flex shrink-0 items-center gap-1.5 rounded-lg border border-slate-700 px-3 py-1.5 font-medium text-slate-300 transition hover:border-brand-600 hover:bg-brand-50 hover:text-brand-700">
          <ArrowLeft size={14} /> Back 
        </Link>
      </div>
      <nav className="mt-2 flex gap-3 overflow-x-auto md:hidden">
        {[['/dashboard', 'Overview'], ['/dashboard/grievances', 'Grievances'], ['/dashboard/root-cause', 'Root cause'], ['/dashboard/repeat', 'Repeat'], ['/dashboard/actions', 'Actions'], ['/dashboard/interventions', 'Impact'], ['/dashboard/upload', 'Data']].map(([to, l]) => (
          <NavLink key={to} to={to} className="whitespace-nowrap underline">{l}</NavLink>))}
      </nav>
    </header>
  )
}
