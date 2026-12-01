import { ChevronRight, LocateFixed, Search } from 'lucide-react'
import { Fragment, useState } from 'react'
import { useAsync } from '../../hooks/useAsync'
import { useFilterOptions } from '../../hooks/useDashboard'
import { geoService } from '../../services/geoService'
import type { AreaStat, GeoFeature, GeoFeatureProps, GeoFilterState, GeoLevel } from '../../types/geo'
import { label, pct } from '../../utils/formatters'
import EmptyState, { ErrorState } from '../common/EmptyState'
import Loader from '../common/Loader'
import DistrictMap from './DistrictMap'
import GeographicDetailsPanel from './GeographicDetailsPanel'
import IndiaMap from './IndiaMap'
import MapFilters from './MapFilters'
import MapLegend from './MapLegend'
import StateMap from './StateMap'
import { RISK_COLORS } from './mapUtils'
import type { MapLocation } from './MapShell'

interface Path { stateId?: string; stateName?: string; districtId?: string; districtName?: string }
interface NominatimResult {
  lat: string
  lon: string
  display_name: string
  name?: string
  address?: Record<string, string>
}

const normalizePlace = (value: string) => value.toLowerCase().replace(/[^a-z0-9]/g, '')

function findArea(areas: AreaStat[], candidates: string[]) {
  const names = new Set(candidates.map(normalizePlace).filter(Boolean))
  return areas.find((area) => names.has(normalizePlace(area.name)))
}

export default function GrievanceHotspotMap() {
  const [path, setPath] = useState<Path>({})
  const [filters, setFilters] = useState<GeoFilterState>({})
  const [tiles, setTiles] = useState(true)
  const [selected, setSelected] = useState<{ id: string; name: string } | null>(null)
  const [locationQuery, setLocationQuery] = useState('')
  const [location, setLocation] = useState<MapLocation | null>(null)
  const [searchingLocation, setSearchingLocation] = useState(false)
  const [locationError, setLocationError] = useState('')
  const { data: options } = useFilterOptions()

  const level: GeoLevel = path.districtId ? 'ward' : path.stateId ? 'district' : 'state'
  const parent = level === 'state' ? undefined : level === 'district' ? path.stateId : path.districtId
  const fkey = JSON.stringify(filters)

  // Boundary files load only for the level being viewed.
  const boundary = useAsync(() => level === 'state' ? geoService.states() : level === 'district'
    ? geoService.districts(path.stateId!) : geoService.wards(path.districtId!), [level, path.stateId, path.districtId])
  const outline = useAsync(() => level === 'ward' && path.stateId ? geoService.districts(path.stateId) : Promise.resolve(null),
    [level, path.stateId])
  const summary = useAsync(() => geoService.india(filters), [fkey])
  const stats = useAsync(() => geoService.stats(level, parent, filters), [level, parent, fkey])
  const hotspots = useAsync(() => geoService.hotspots(level, parent, filters), [level, parent, fkey])
  const analysis = useAsync(() => selected ? geoService.analysis(selected.id, filters) : Promise.resolve(null), [selected?.id, fkey])

  const statMap: Record<string, AreaStat> = Object.fromEntries((stats.data?.areas ?? []).map((a) => [a.area_id, a]))
  const version = `${level}|${parent}|${fkey}|${selected?.id}|${stats.data?.areas.length}`
  const hs = hotspots.data?.hotspots ?? []

  const pick = (p: Pick<GeoFeatureProps, 'area_id' | 'name' | 'level'>) => {
    if (p.level === 'state') setPath({ stateId: p.area_id, stateName: p.name })
    else if (p.level === 'district') setPath((prev) => ({ ...prev, districtId: p.area_id, districtName: p.name }))
    setSelected({ id: p.area_id, name: p.name })
  }

  const searchLocation = async () => {
    const query = locationQuery.trim()
    if (!query) return
    setSearchingLocation(true)
    setLocationError('')
    try {
      const queryParts = query.split(',').map((part) => part.trim()).filter(Boolean)
      const fallbacks = queryParts.length > 1
        ? [...queryParts.slice(1).map((part) => `${part}, India`), `${queryParts[queryParts.length - 1]}, India`]
        : []
      const searchTerms = [...new Set([query, ...fallbacks])]
      let first: NominatimResult | undefined
      let usedFallback = false
      for (const term of searchTerms) {
        if (term !== query) await new Promise((resolve) => window.setTimeout(resolve, 1100))
        const url = `https://nominatim.openstreetmap.org/search?format=jsonv2&addressdetails=1&limit=5&countrycodes=in&q=${encodeURIComponent(term)}`
        const response = await fetch(url, { headers: { Accept: 'application/json' } })
        if (!response.ok) throw new Error('Location search failed')
        const results = await response.json() as NominatimResult[]
        if (results.length) {
          first = results[0]
          usedFallback = term !== query
          break
        }
      }
      if (!first) {
        setLocationError('Area not found. Try a district or ward name with the city.')
        return
      }
      setLocation({
        lat: Number(first.lat),
        lng: Number(first.lon),
        label: usedFallback ? `${queryParts[0]}, ${first.display_name} (approximate area)` : first.display_name,
      })

      const addressValues = Object.values(first.address ?? {})
      const displayParts = first.display_name.split(',').map((part) => part.trim())
      const stateStats = await geoService.stats('state', undefined, filters)
      const state = findArea(stateStats.areas, [first.address?.state ?? '', ...displayParts])
      if (!state) {
        setPath({})
        setSelected(null)
        return
      }

      const districtStats = await geoService.stats('district', state.area_id, filters)
      const district = findArea(districtStats.areas, [...addressValues, ...displayParts, ...queryParts])
      if (!district) {
        setPath({ stateId: state.area_id, stateName: state.name })
        setSelected({ id: state.area_id, name: state.name })
        return
      }

      const wardStats = await geoService.stats('ward', district.area_id, filters)
      const ward = findArea(wardStats.areas, [...addressValues, ...displayParts, ...queryParts])
      setPath({ stateId: state.area_id, stateName: state.name, districtId: district.area_id, districtName: district.name })
      setSelected({ id: ward?.area_id ?? district.area_id, name: ward?.name ?? district.name })
    } catch {
      setLocationError('Location search is unavailable. Please check your connection and try again.')
    } finally {
      setSearchingLocation(false)
    }
  }

  const crumbs: { name: string; go: () => void }[] = [{ name: 'India', go: () => { setPath({}); setSelected(null) } }]
  if (path.stateId) crumbs.push({ name: path.stateName ?? path.stateId, go: () => { setPath({ stateId: path.stateId, stateName: path.stateName }); setSelected({ id: path.stateId!, name: path.stateName ?? '' }) } })
  if (path.districtId) crumbs.push({ name: path.districtName ?? path.districtId, go: () => setSelected({ id: path.districtId!, name: path.districtName ?? '' }) })

  const common = { stats: statMap, hotspots: hs, selectedId: selected?.id, tiles, version, location, onSelect: pick }
  const b = boundary.data
  const outlineFeature: GeoFeature | null = outline.data?.features.find((f) => f.properties.area_id === path.districtId) ?? null
  const reloadAll = () => { boundary.reload(); stats.reload(); hotspots.reload(); summary.reload() }
  const err = boundary.error || stats.error

  return (
    <div className="space-y-3">
      <MapFilters value={filters} onChange={setFilters} options={options} tiles={tiles} onTiles={setTiles} />
      <form className="card flex flex-col gap-2 p-3 sm:flex-row sm:items-center"
        onSubmit={(event) => { event.preventDefault(); void searchLocation() }}>
        <div className="flex min-w-0 flex-1 items-center gap-2">
          <LocateFixed size={16} className="shrink-0 text-brand-700" />
          <label htmlFor="location-search" className="sr-only">Search area</label>
          <input id="location-search" className="input" value={locationQuery}
            onChange={(event) => setLocationQuery(event.target.value)}
            placeholder="Search area, for example Ashoka Garden, Bhopal" />
        </div>
        <button type="submit" disabled={searchingLocation}
          className="inline-flex items-center justify-center gap-2 rounded-lg bg-brand-700 px-4 py-2 text-sm font-semibold text-white hover:bg-brand-900 disabled:opacity-50">
          <Search size={15} /> {searchingLocation ? 'Searching...' : 'Search area'}
        </button>
      </form>
      <p className="px-1 text-xs text-slate-500">Place search locates Indian cities and areas using OpenStreetMap. Complaint counts come only from the active uploaded dataset; they are not fetched automatically for the searched city.</p>
      {locationError && <p className="rounded-lg border border-red-500/20 bg-red-500/10 px-3 py-2 text-xs text-red-300">{locationError}</p>}
      <nav aria-label="Map breadcrumb" className="flex flex-wrap items-center gap-1 text-sm">
        {crumbs.map((c, i) => (
          <Fragment key={c.name + i}>
            {i > 0 && <ChevronRight size={14} className="text-slate-400" />}
            <button onClick={c.go} className={`rounded px-1.5 py-0.5 hover:bg-slate-100 ${i === crumbs.length - 1 ? 'font-semibold text-slate-900' : 'text-brand-700 underline'}`}>{c.name}</button>
          </Fragment>))}
        <span className="ml-2 text-xs text-slate-500">Viewing: {level === 'state' ? 'states' : level === 'district' ? 'districts' : 'wards'} · click an area to drill down</span>
      </nav>

      {summary.data && (
        <div className="space-y-1 text-xs text-slate-600">
          {summary.data.synthetic_data && <p className="rounded bg-amber-50 px-2 py-1 text-amber-900">Demo mode: complaint locations are synthetic (real state/district names, synthetic ward labels). Not official data.</p>}
          {summary.data.unmapped.length > 0 && <p>No boundary found for: {summary.data.unmapped.map((u) => `${u.name} (${u.total})`).join(', ')}. They are counted in totals but cannot be drawn.</p>}
          {summary.data.missing_location_complaints > 0 && <p>{summary.data.missing_location_complaints} complaints have missing location fields and appear under "Unspecified".</p>}
        </div>)}

      <div className="space-y-4">
        {(boundary.loading || stats.loading) && !b && <div className="card"><Loader text="Loading map..." /></div>}
        {err && <div className="card"><ErrorState message={err} onRetry={reloadAll} /></div>}
        {!err && b && level !== 'ward' && !b.available && (
          <div className="card"><EmptyState title={`${level === 'state' ? 'State' : 'District'} boundaries unavailable`}
            hint={`${b.message ?? ''} Statistics are still listed below. Run "python -m scripts.fetch_geo_data" (see docs/geo_data.md) to enable the map.`} /></div>)}
        {!err && b && level === 'state' && b.available && <IndiaMap {...common} boundary={b} />}
        {!err && b && level === 'district' && b.available && <StateMap {...common} boundary={b} />}
        {!err && b && level === 'ward' && <DistrictMap {...common} wardBoundary={b} outline={outlineFeature} />}
        {boundary.loading && b && <p className="text-xs text-slate-500">Updating map...</p>}
        <MapLegend legend={stats.data?.legend ?? null} as_of={stats.data?.as_of} />
        <AreaRanking stats={stats.data?.areas ?? []} loading={stats.loading} selectedId={selected?.id} onPick={pick} />
        <p className="text-xs text-slate-500">Boundaries: {summary.data?.availability.sources?.provider ?? 'public GeoJSON (see docs/geo_data.md)'}; may differ from official Survey of India depictions. Base map: &copy; OpenStreetMap contributors.</p>
        {selected && <GeographicDetailsPanel analysis={analysis.data} loading={analysis.loading} error={analysis.error} onRetry={analysis.reload} />}
      </div>
    </div>
  )
}

function AreaRanking({ stats, loading, selectedId, onPick }: { stats: AreaStat[]; loading: boolean; selectedId?: string; onPick: (p: Pick<GeoFeatureProps, 'area_id' | 'name' | 'level'>) => void }) {
  if (loading) return null
  if (!stats.length) return <div className="card"><EmptyState title="No complaints for this view" hint="Adjust the filters or load a dataset." /></div>
  const rows = [...stats].sort((a, b) => b.repeat_rate - a.repeat_rate)
  return (
    <div className="card overflow-x-auto">
      <table className="min-w-full divide-y divide-slate-200 text-sm">
        <caption className="sr-only">Areas ranked by repeat-complaint rate</caption>
        <thead><tr>{['Area', 'Complaints', 'Repeat rate', 'Top issue', 'Risk'].map((h) => <th key={h} className="th">{h}</th>)}</tr></thead>
        <tbody className="divide-y divide-slate-100">{rows.map((a) => (
          <tr key={a.area_id} tabIndex={0} onClick={() => onPick(a)} onKeyDown={(e) => e.key === 'Enter' && onPick(a)}
            className={`cursor-pointer hover:bg-slate-50 ${a.area_id === selectedId ? 'bg-brand-50' : ''} ${a.hidden_by_rate_filter ? 'opacity-40' : ''}`}>
            <td className="td font-medium">{a.name}</td><td className="td">{a.total}</td><td className="td">{pct(a.repeat_rate)}</td>
            <td className="td">{a.top_recurring_issue ? label(a.top_recurring_issue) : '-'}</td>
            <td className="td"><span className="rounded-full px-2 py-0.5 text-xs text-slate-900" style={{ background: RISK_COLORS[a.risk_class] }}>{a.risk_class}</span></td></tr>))}</tbody>
      </table>
    </div>
  )
}
