import { Info } from 'lucide-react'
import type { BoundaryResponse, GeoFeature } from '../../types/geo'
import AreaLayer from './AreaLayer'
import HotspotMarkers from './HotspotMarkers'
import type { LevelMapProps } from './IndiaMap'
import MapShell from './MapShell'

/** Level 3: ward choropleth when ward boundaries exist; otherwise the district outline with aggregated hotspots. */
export default function DistrictMap({ wardBoundary, outline, stats, hotspots, selectedId, tiles, version, location, onSelect }:
  Omit<LevelMapProps, 'boundary'> & { wardBoundary: BoundaryResponse | null; outline: GeoFeature | null }) {
  const wardsOk = !!wardBoundary?.available
  const shape: BoundaryResponse | null = wardsOk ? wardBoundary : outline
    ? { available: true, type: 'FeatureCollection', features: [outline] } : null
  return (
    <div className="space-y-2">
      {!wardsOk && (
        <div className="flex gap-2 rounded-lg border border-sky-200 bg-sky-50 p-3 text-sm text-sky-900" role="note">
          <Info size={16} className="mt-0.5 shrink-0" />
          <span>{wardBoundary?.message ?? 'Ward-level boundary data is not available for this district.'} Showing the district outline with aggregated hotspots; ward statistics are listed below.</span>
        </div>)}
      <MapShell fit={shape} tiles={tiles} location={location}>
        {shape && wardsOk && <AreaLayer data={shape} stats={stats} selectedId={selectedId} onSelect={onSelect} version={version} />}
        {shape && !wardsOk && <AreaLayer data={shape} stats={{}} selectedId={selectedId} onSelect={onSelect} version={version} />}
        {shape && <HotspotMarkers hotspots={hotspots} features={shape.features}
          idOf={(h) => (wardsOk ? h.ward_id : h.district_id)}
          onSelect={(id, name) => onSelect({ area_id: id, name, level: wardsOk ? 'ward' : 'district', parent_id: null })} />}
      </MapShell>
    </div>
  )
}
