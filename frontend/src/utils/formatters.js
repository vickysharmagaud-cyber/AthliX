export function formatScore(value) {
  if (value === null || value === undefined) return '—'
  return Math.round(value * 10) / 10
}

export function formatDate(iso) {
  if (!iso) return '—'
  return new Date(iso).toLocaleDateString(undefined, { year: 'numeric', month: 'short', day: 'numeric' })
}

export function formatPercent(value) {
  if (value === null || value === undefined) return '—'
  return `${Math.round(value * 100)}%`
}

export function reliabilityColor(level) {
  switch (level) {
    case 'HIGH': return 'text-green-600 bg-green-50'
    case 'MEDIUM': return 'text-amber-600 bg-amber-50'
    case 'LOW': return 'text-red-600 bg-red-50'
    default: return 'text-slate-500 bg-slate-50'
  }
}
