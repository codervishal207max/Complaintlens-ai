import { Copy } from 'lucide-react'
import { useAuth } from '../../auth/AuthProvider'
import { useToast } from '../common/Toast'

export default function ProfileId() {
  const { user } = useAuth()
  const toast = useToast()

  if (!user) return null

  const copyId = async () => {
    try {
      await navigator.clipboard.writeText(user.uid)
      toast('Profile ID copied.', 'success')
    } catch {
      toast('Could not copy the profile ID.', 'error')
    }
  }

  return (
    <button
      type="button"
      onClick={() => { void copyId() }}
      title={`Copy profile ID: ${user.uid}`}
      aria-label={`Copy full profile ID ${user.uid}`}
      className="inline-flex max-w-40 items-center gap-1.5 rounded-lg border border-slate-700 px-2.5 py-1.5 font-medium text-slate-300 transition hover:border-brand-600 hover:text-brand-700"
    >
      <span>ID</span>
      <code className="truncate">{user.uid.slice(0, 8)}…</code>
      <Copy size={13} />
    </button>
  )
}
