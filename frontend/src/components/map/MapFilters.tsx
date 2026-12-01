import type { FilterOptions } from '../../types/analytics'
import type { GeoFilterState } from '../../types/geo'
import { label } from '../../utils/formatters'

export default function MapFilters({ value, onChange, options, tiles, onTiles }: {
  value: GeoFilterState; onChange: (v: GeoFilterState) => void; options: FilterOptions | null; tiles: boolean; onTiles: (b: boolean) => void
}) {
  const set = (k: keyof GeoFilterState, v: string | number | undefined) => onChange({ ...value, [k]: v === '' ? undefined : v })
  const sel = (k: 'department' | 'category' | 'status', name: string, items: string[], fmt: (s: string) => string = (s) => s) => (
    <div><label className="label" htmlFor={`m-${k}`}>{name}</label>
      <select id={`m-${k}`} className="input" value={value[k] ?? ''} onChange={(e) => set(k, e.target.value)}>
        <option value="">All</option>{items.map((i) => <option key={i} value={i}>{fmt(i)}</option>)}</select></div>
  )
  const rate = Math.round((value.min_repeat_rate ?? 0) * 100)
  return (
    <div className="card grid grid-cols-2 gap-3 p-3 md:grid-cols-4 xl:grid-cols-7">
      {sel('department', 'Department', options?.departments ?? [])}
      {sel('category', 'Category', options?.categories ?? [], label)}
      {sel('status', 'Status', ['Open', 'Resolved', 'Reopened'])}
      <div><label className="label" htmlFor="m-from">From</label><input id="m-from" type="date" className="input" value={value.date_from ?? ''} onChange={(e) => set('date_from', e.target.value)} /></div>
      <div><label className="label" htmlFor="m-to">To</label><input id="m-to" type="date" className="input" value={value.date_to ?? ''} onChange={(e) => set('date_to', e.target.value)} /></div>
      <div><label className="label" htmlFor="m-rate">Min repeat rate: {rate}%</label>
        <input id="m-rate" type="range" min={0} max={100} step={5} className="w-full" value={rate} onChange={(e) => set('min_repeat_rate', Number(e.target.value) ? Number(e.target.value) / 100 : undefined)} /></div>
      <div className="flex items-end gap-2 pb-2 text-sm"><input id="m-tiles" type="checkbox" checked={tiles} onChange={(e) => onTiles(e.target.checked)} /><label htmlFor="m-tiles">Base map tiles</label></div>
    </div>
  )
}
