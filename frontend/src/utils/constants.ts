export const CATEGORY_LABELS: Record<string, string> = {
  water_supply: 'Water supply', streetlight: 'Streetlight', road_damage: 'Road damage',
  garbage_collection: 'Garbage collection', drainage: 'Drainage', electricity: 'Electricity',
  document_delay: 'Document delay', unassigned: 'Unassigned',
}
export const CATEGORY_CODES = Object.keys(CATEGORY_LABELS).filter((c) => c !== 'unassigned')
export const DISCLAIMER =
  'ComplaintLens AI supports human decision-making. Root causes are hypotheses, not confirmed findings. Demo data is synthetic.'
export const CHART_COLORS = ['#1e40af', '#0891b2', '#059669', '#d97706', '#dc2626', '#7c3aed', '#64748b']
