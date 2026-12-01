import type { AreaStat, BoundaryResponse, GeoFeatureProps, Hotspot } from '../../types/geo'
import AreaLayer from './AreaLayer'
import HotspotMarkers from './HotspotMarkers'
import MapShell, { type MapLocation } from './MapShell'

export interface LevelMapProps {
  boundary: BoundaryResponse; stats: Record<string, AreaStat>; hotspots: Hotspot[]
  selectedId?: string | null; tiles: boolean; version: string
  onSelect: (p: GeoFeatureProps) => void
  location?: MapLocation | null
}

/** Level 1: state choropleth for India. */
export default function IndiaMap({ boundary, stats, hotspots, selectedId, tiles, version, location, onSelect }: LevelMapProps) {
  return (
    <MapShell fit={boundary} tiles={tiles} location={location}>
      <AreaLayer data={boundary} stats={stats} selectedId={selectedId} onSelect={onSelect} version={version} />
      <HotspotMarkers hotspots={hotspots} features={boundary.features} idOf={(h) => h.state_id}
        onSelect={(id, name) => onSelect({ area_id: id, name, level: 'state', parent_id: null })} />
    </MapShell>
  )
}
