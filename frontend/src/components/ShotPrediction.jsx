import { formatPercent, formatDate } from '../utils/formatters'
export default function ShotPrediction({ shot, createdAt }) {
  if (!shot?.label) return <div className="rounded-2xl border border-slate-200 bg-white p-4 text-sm text-slate-500">Shot could not be classified with sufficient confidence for this video.</div>
  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-4">
      <p className="text-xs text-slate-500">Latest shot</p>
      <p className="mt-1 text-2xl font-bold text-slate-900">{shot.label}</p>
      <p className="text-sm text-slate-500">Confidence: {formatPercent(shot.confidence)} • {formatDate(createdAt)}</p>
    </div>
  )
}
