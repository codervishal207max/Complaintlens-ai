import L from 'leaflet'
import type { GeoFeature, RiskClass } from '../../types/geo'

export const RISK_COLORS: Record<RiskClass, string> = {
  Low: '#16a34a', Moderate: '#eab308', High: '#f97316', Critical: '#dc2626', 'Insufficient data': '#cbd5e1',
}
export const HOTSPOT_COLORS: Record<string, string> = { 'High risk': '#dc2626', 'Moderate risk': '#f97316', 'Low risk': '#16a34a' }

/** Escape text before putting it into Leaflet tooltip/popup HTML. */
export const esc = (s: string) =>
  s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;')

/** Visual centre of a boundary feature (computed from the real geometry, never hardcoded). */
export const centerOf = (f: GeoFeature): [number, number] | null => {
  const b = L.geoJSON(f as never).getBounds()
  return b.isValid() ? [b.getCenter().lat, b.getCenter().lng] : null
}
