import { AlertTriangle, Inbox } from 'lucide-react'
import type { ReactNode } from 'react'

export default function EmptyState({ title, hint, action }: { title: string; hint?: string; action?: ReactNode }) {
  return (
    <div className="flex flex-col items-center gap-2 py-12 text-center">
      <Inbox className="text-slate-400" size={32} />
      <p className="font-medium">{title}</p>
      {hint && <p className="max-w-md text-sm text-slate-500">{hint}</p>}
      {action}
    </div>
  )
}

export function ErrorState({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div className="flex flex-col items-center gap-2 py-10 text-center" role="alert">
      <AlertTriangle className="text-red-500" size={28} />
      <p className="text-sm text-red-700">{message}</p>
      <p className="text-xs text-slate-500">Check that the backend is running and VITE_API_URL is correct.</p>
      {onRetry && <button className="text-sm text-brand-700 underline" onClick={onRetry}>Retry</button>}
    </div>
  )
}
