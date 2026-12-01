import { createContext, useCallback, useContext, useState, type ReactNode } from 'react'

type Kind = 'success' | 'error' | 'info'
type Ctx = (msg: string, kind?: Kind) => void
const ToastCtx = createContext<Ctx>(() => {})
export const useToast = () => useContext(ToastCtx)

export function ToastProvider({ children }: { children: ReactNode }) {
  const [items, setItems] = useState<{ id: number; msg: string; kind: Kind }[]>([])
  const push = useCallback<Ctx>((msg, kind = 'info') => {
    const id = Date.now() + Math.random()
    setItems((s) => [...s, { id, msg, kind }])
    setTimeout(() => setItems((s) => s.filter((i) => i.id !== id)), 4500)
  }, [])
  const color = { success: 'bg-emerald-600', error: 'bg-red-600', info: 'bg-slate-800' }
  return (
    <ToastCtx.Provider value={push}>
      {children}
      <div className="fixed bottom-4 right-4 z-[60] flex flex-col gap-2" aria-live="polite">
        {items.map((i) => <div key={i.id} className={`max-w-sm rounded-lg px-4 py-2 text-sm text-white shadow-lg ${color[i.kind]}`}>{i.msg}</div>)}
      </div>
    </ToastCtx.Provider>
  )
}
