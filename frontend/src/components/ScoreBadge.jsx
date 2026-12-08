import { formatScore } from '../utils/formatters'

/** Tinted rounded-square score badge (green ≥80, amber ≥60, red below). */
export default function ScoreBadge({ value, size = 'md' }) {
  const v = value == null ? null : Number(value)
  const tone = v == null ? 'bg-slate-100 text-slate-400'
    : v >= 80 ? 'bg-pitch-100 text-pitch-600' : v >= 60 ? 'bg-amber-100 text-amber-600' : 'bg-cherry-50 text-cherry-600'
  const dim = size === 'lg' ? 'h-14 w-14 text-xl' : 'h-11 w-11 text-base'
  return <span className={`inline-flex ${dim} items-center justify-center rounded-xl font-bold ${tone}`}>{formatScore(v)}</span>
}
