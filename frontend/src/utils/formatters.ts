export const pct = (v: number | null | undefined, digits = 0) =>
  v == null ? '-' : `${(v * 100).toFixed(digits)}%`
export const num = (v: number | null | undefined) => (v == null ? '-' : v.toLocaleString('en-IN'))
export const label = (s: string | null | undefined) =>
  s ? s.replace(/_/g, ' ').replace(/^\w/, (c) => c.toUpperCase()) : '-'
export const shortDate = (d: string) =>
  new Date(d).toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' })
export const errMsg = (e: unknown): string => {
  const any = e as { response?: { data?: { detail?: unknown } }; message?: string }
  const d = any.response?.data?.detail
  if (typeof d === 'string') return d
  if (Array.isArray(d)) return d.map((x: { msg?: string }) => x.msg).join('; ')
  if (d && typeof d === 'object' && 'message' in d) return String((d as { message: string }).message)
  return any.message ?? 'Something went wrong'
}
