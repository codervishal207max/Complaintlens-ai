import { ArrowLeft, LogOut } from 'lucide-react'
import { signOut } from 'firebase/auth'
import { Link, NavLink } from 'react-router-dom'
import { useAuth } from '../../auth/AuthProvider'
import { getFirebaseAuth } from '../../auth/firebase'
import { useToast } from '../common/Toast'
import ProfileId from './ProfileId'

export default function Header() {
  const { user } = useAuth()
  const toast = useToast()
  const logout = async () => {
    try {
      await signOut(getFirebaseAuth())
    } catch {
      toast('Could not sign out. Please try again.', 'error')
    }
  }

  return (
    <header className="border-b border-slate-200 bg-white px-4 py-2 text-xs backdrop-blur">
      <div className="flex items-center justify-between gap-3">
        <span className="truncate text-slate-500">{user?.email}</span>
        <div className="flex shrink-0 items-center gap-2">
        <ProfileId />
        <Link to="/" className="inline-flex shrink-0 items-center gap-1.5 rounded-lg border border-slate-700 px-3 py-1.5 font-medium text-slate-300 transition hover:border-brand-600 hover:bg-brand-50 hover:text-brand-700">
          <ArrowLeft size={14} /> Back 
        </Link>
          <button type="button" onClick={() => { void logout() }} className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 px-3 py-1.5 font-medium text-slate-600 transition hover:border-red-300 hover:bg-red-50 hover:text-red-700">
            <LogOut size={14} /> Sign out
          </button>
        </div>
      </div>
      <nav className="mt-2 flex gap-3 overflow-x-auto md:hidden">
        {[['/dashboard', 'Overview'], ['/dashboard/complaint-portal', 'Submit / track'], ['/dashboard/grievances', 'Grievances'], ['/dashboard/root-cause', 'Root cause'], ['/dashboard/repeat', 'Repeat'], ['/dashboard/actions', 'Actions'], ['/dashboard/interventions', 'Impact'], ['/dashboard/upload', 'Data']].map(([to, l]) => (
          <NavLink key={to} to={to} className="whitespace-nowrap underline">{l}</NavLink>))}
      </nav>
    </header>
  )
}
