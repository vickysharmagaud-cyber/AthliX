import { formatScore } from '../utils/formatters'

export default function ScoreCard({ label, value, suffix = '', accent = 'brand' }) {
  const text = {
    brand: 'text-brand-600 dark:text-brand-400', green: 'text-pitch-600 dark:text-pitch-400',
    amber: 'text-amber-600 dark:text-amber-400', cherry: 'text-cherry-600 dark:text-cherry-400',
  }[accent] || 'text-brand-600'
  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm dark:border-white/10 dark:bg-navy-900">
      <p className="text-xs capitalize text-slate-500 dark:text-slate-400">{label}</p>
      <p className={`mt-1 text-3xl font-bold leading-none ${text}`}>
        {formatScore(value)}<span className="text-base text-slate-400">{suffix}</span>
      </p>
    </div>
  )
}
