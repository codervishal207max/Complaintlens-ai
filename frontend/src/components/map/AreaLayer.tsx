import type { Layer } from 'leaflet'
import { GeoJSON } from 'react-leaflet'
import type { AreaStat, BoundaryResponse, GeoFeature, GeoFeatureProps } from '../../types/geo'
import { label, pct } from '../../utils/formatters'
import { RISK_COLORS, esc } from './mapUtils'

interface Props {
  data: BoundaryResponse
  stats: Record<string, AreaStat>
  selectedId?: string | null
  onSelect: (p: GeoFeatureProps) => void
  version: string
}

/** Choropleth layer: fill colour = risk class calculated by the backend from real repeat-complaint rates. */
export default function AreaLayer({ data, stats, selectedId, onSelect, version }: Props) {
  const style = (f?: { properties?: GeoFeatureProps }) => {
    const id = f?.properties?.area_id ?? ''
    const s = stats[id]
    const hidden = s?.hidden_by_rate_filter
    return {
      fillColor: RISK_COLORS[s?.risk_class ?? 'Insufficient data'], fillOpacity: hidden ? 0.08 : s ? 0.72 : 0.25,
      color: id === selectedId ? '#0f172a' : '#475569', weight: id === selectedId ? 3 : 1, dashArray: hidden ? '4 4' : undefined,
    }
  }
  return (
    <GeoJSON key={version} data={data as never} style={style as never}
      onEachFeature={(f: unknown, layer: Layer) => {
        const p = (f as GeoFeature).properties
        const s = stats[p.area_id]
        const body = s
          ? `${s.total.toLocaleString('en-IN')} complaints &middot; repeat ${pct(s.repeat_rate)}<br/>${esc(s.risk_class)}${s.top_recurring_issue ? ` &middot; ${esc(label(s.top_recurring_issue))}` : ''}`
          : 'No complaints in the current filters'
        layer.bindTooltip(`<strong>${esc(p.name)}</strong><br/>${body}`, { sticky: true })
        layer.on({ click: () => onSelect(p) })
      }} />
  )
}
