import { useEffect, useState } from 'react'
import { playerService } from '../../services/playerService'
import LoadingSpinner from '../../components/LoadingSpinner'
import PerformanceTrend from '../../components/PerformanceTrend'
import { formatScore } from '../../utils/formatters'

function Bar({ label, value }) {
  const pct = Math.max(0, Math.min(100, value || 0))
  const color = pct >= 80 ? 'bg-pitch-500' : pct >= 60 ? 'bg-brand-500' : 'bg-cherry-500'
  return (
    <div>
      <div className="mb-1 flex justify-between text-sm"><span className="text-slate-600">{label}</span><span className="font-semibold text-slate-900">{formatScore(value)}</span></div>
      <div className="h-2 overflow-hidden rounded-full bg-slate-100"><div className={`h-full rounded-full ${color}`} style={{ width: `${pct}%` }} /></div>
    </div>
  )
}

export default function Progress() {
  const [history, setHistory] = useState(null)
  useEffect(() => { playerService.getHistory().then(setHistory) }, [])
  if (!history) return <LoadingSpinner label="Loading progress…" />
  const points = [...history].reverse().map((h) => ({ date: h.created_at, overall: h.overall_score }))
  const latest = history[0]
  return (
    <div className="space-y-5">
      <h1 className="text-2xl font-bold text-slate-900">Progress</h1>
      <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <h3 className="mb-3 font-semibold text-slate-900">Overall score over time</h3>
        <PerformanceTrend points={points} />
      </div>
      {latest && (
        <div className="space-y-3 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <h3 className="font-semibold text-slate-900">Latest analysis breakdown</h3>
          <Bar label="Footwork" value={latest.footwork_score} />
          <Bar label="Bat Swing" value={latest.bat_swing_score} />
          <Bar label="Balance" value={latest.balance_score} />
        </div>
      )}
    </div>
  )
}
