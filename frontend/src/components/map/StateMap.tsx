import AreaLayer from './AreaLayer'
import HotspotMarkers from './HotspotMarkers'
import type { LevelMapProps } from './IndiaMap'
import MapShell from './MapShell'

/** Level 2: district choropleth + hotspot markers inside one state. */
export default function StateMap({ boundary, stats, hotspots, selectedId, tiles, version, location, onSelect }: LevelMapProps) {
  return (
    <MapShell fit={boundary} tiles={tiles} location={location}>
      <AreaLayer data={boundary} stats={stats} selectedId={selectedId} onSelect={onSelect} version={version} />
      <HotspotMarkers hotspots={hotspots} features={boundary.features} idOf={(h) => h.district_id}
        onSelect={(id, name) => onSelect({ area_id: id, name, level: 'district', parent_id: null })} />
    </MapShell>
  )
}
