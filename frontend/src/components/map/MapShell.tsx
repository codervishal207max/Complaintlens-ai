import 'leaflet/dist/leaflet.css'
import L from 'leaflet'
import { useEffect, type ReactNode } from 'react'
import { CircleMarker, MapContainer, Popup, TileLayer, Tooltip, useMap } from 'react-leaflet'
import type { BoundaryResponse } from '../../types/geo'

function FitBounds({ data }: { data: BoundaryResponse | null }) {
  const map = useMap()
  useEffect(() => {
    if (!data || !data.features.length) return
    const b = L.geoJSON(data as never).getBounds()
    if (b.isValid()) map.fitBounds(b, { padding: [16, 16] })
  }, [data, map])
  return null
}

export interface MapLocation { lat: number; lng: number; label: string }

function FlyToLocation({ location }: { location: MapLocation | null }) {
  const map = useMap()
  useEffect(() => {
    if (!location) return
    map.flyTo([location.lat, location.lng], 13, { duration: 1.2 })
  }, [location, map])
  if (!location) return null
  return (
    <CircleMarker center={[location.lat, location.lng]} radius={10}
      pathOptions={{ color: '#eef5ff', weight: 2, fillColor: '#ef6b73', fillOpacity: 0.95 }}>
      <Tooltip permanent direction="top" offset={[0, -10]}>{location.label}</Tooltip>
      <Popup>{location.label}</Popup>
    </CircleMarker>
  )
}

/** Shared Leaflet container: OSM tiles (optional), zoom/pan controls, auto-fit to the current boundaries. */
export default function MapShell({ fit, tiles, location, children }: { fit: BoundaryResponse | null; tiles: boolean; location?: MapLocation | null; children: ReactNode }) {
  return (
    <MapContainer center={[22.5, 79]} zoom={4} scrollWheelZoom={false} minZoom={3}
      className="z-0 h-[460px] w-full rounded-xl border border-slate-200 bg-slate-100 md:h-[680px] xl:h-[760px]" aria-label="Interactive grievance map">
      {tiles && <TileLayer attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
        url="https://tile.openstreetmap.org/{z}/{x}/{y}.png" />}
      <FitBounds data={fit} />
      <FlyToLocation location={location ?? null} />
      {children}
    </MapContainer>
  )
}
