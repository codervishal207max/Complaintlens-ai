import { CircleMarker, Tooltip } from 'react-leaflet'
import type { GeoFeature, Hotspot } from '../../types/geo'
import { HOTSPOT_COLORS, centerOf } from './mapUtils'

/** Aggregated hotspot markers (one per drawn area). `idOf` picks which area a hotspot belongs to. */
export default function HotspotMarkers({ hotspots, features, idOf, onSelect }: {
  hotspots: Hotspot[]; features: GeoFeature[]; idOf: (h: Hotspot) => string; onSelect: (id: string, name: string) => void
}) {
  const groups = new Map<string, Hotspot[]>()
  hotspots.forEach((h) => groups.set(idOf(h), [...(groups.get(idOf(h)) ?? []), h]))
  return (
    <>
      {features.map((f) => {
        const hs = groups.get(f.properties.area_id)
        const c = hs && centerOf(f)
        if (!hs || !c) return null
        const worst = hs.some((h) => h.risk_level === 'High risk') ? 'High risk' : hs[0].risk_level
        return (
          <CircleMarker key={f.properties.area_id} center={c} radius={Math.min(7 + Math.sqrt(hs.length) * 3, 20)}
            pathOptions={{ color: '#0f172a', weight: 1.5, fillColor: HOTSPOT_COLORS[worst] ?? '#64748b', fillOpacity: 0.95 }}
            eventHandlers={{ click: () => onSelect(f.properties.area_id, f.properties.name) }}>
            <Tooltip>
              <strong>{hs.length} recurring hotspot{hs.length > 1 ? 's' : ''}</strong> in {f.properties.name}<br />
              {hs.slice(0, 3).map((h) => <div key={h.cluster_id}>{h.category_label}: {h.complaints} complaints{h.ward ? ` (${h.ward})` : ''}</div>)}
            </Tooltip>
          </CircleMarker>
        )
      })}
    </>
  )
}
