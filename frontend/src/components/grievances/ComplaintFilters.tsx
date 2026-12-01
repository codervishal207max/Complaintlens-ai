import type { FilterOptions } from '../../types/analytics'
import { label } from '../../utils/formatters'

export interface FilterState { search?: string; department?: string; district?: string; category?: string; status?: string; date_from?: string; date_to?: string }

export default function ComplaintFilters({ value, onChange, options, showStatus = false, showSearch = false }: {
  value: FilterState; onChange: (v: FilterState) => void; options: FilterOptions | null; showStatus?: boolean; showSearch?: boolean
}) {
  const set = (k: keyof FilterState, v: string) => onChange({ ...value, [k]: v || undefined })
  const sel = (k: keyof FilterState, name: string, items: string[], fmt: (s: string) => string = (s) => s) => (
    <div><label className="label" htmlFor={`f-${k}`}>{name}</label>
      <select id={`f-${k}`} className="input" value={value[k] ?? ''} onChange={(e) => set(k, e.target.value)}>
        <option value="">All</option>{items.map((i) => <option key={i} value={i}>{fmt(i)}</option>)}</select></div>
  )
  return (
    <div className="card mb-4 grid grid-cols-2 gap-3 p-4 md:grid-cols-4 lg:grid-cols-7">
      {showSearch && <div className="col-span-2"><label className="label" htmlFor="f-search">Search</label>
        <input id="f-search" className="input" placeholder="Text or ID" value={value.search ?? ''} onChange={(e) => set('search', e.target.value)} /></div>}
      {sel('department', 'Department', options?.departments ?? [])}
      {sel('district', 'District', options?.districts ?? [])}
      {sel('category', 'Service', options?.categories ?? [], label)}
      {showStatus && sel('status', 'Status', ['Open', 'Resolved', 'Reopened'])}
      <div><label className="label" htmlFor="f-from">From</label><input id="f-from" type="date" className="input" value={value.date_from ?? ''} onChange={(e) => set('date_from', e.target.value)} /></div>
      <div><label className="label" htmlFor="f-to">To</label><input id="f-to" type="date" className="input" value={value.date_to ?? ''} onChange={(e) => set('date_to', e.target.value)} /></div>
    </div>
  )
}
