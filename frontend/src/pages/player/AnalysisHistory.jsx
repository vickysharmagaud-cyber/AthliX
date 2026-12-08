import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { playerService } from '../../services/playerService'
import LoadingSpinner from '../../components/LoadingSpinner'
import Pill from '../../components/Pill'
import ScoreBadge from '../../components/ScoreBadge'
import { formatDate } from '../../utils/formatters'

export default function AnalysisHistory() {
  const [history, setHistory] = useState(null)
  useEffect(() => { playerService.getHistory().then(setHistory) }, [])
  if (!history) return <LoadingSpinner label="Loading history…" />
  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold text-slate-900">Analysis History</h1>
      {history.length === 0 ? <p className="text-slate-500">No analyses yet — upload a video to get started.</p> : (
        <div className="overflow-x-auto rounded-2xl border border-slate-200 bg-white shadow-sm">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-200 bg-orange-50/60 text-xs text-slate-500">
              <tr>{['Date', 'Shot', 'Overall', 'Footwork', 'Bat Swing', 'Balance', ''].map((h) => <th key={h} className="px-4 py-3 font-semibold">{h}</th>)}</tr>
            </thead>
            <tbody>
              {history.map((a) => (
                <tr key={a.analysis_id} className="border-t border-slate-100 hover:bg-orange-50/40">
                  <td className="px-4 py-3 text-slate-600">{formatDate(a.created_at)}</td>
                  <td className="px-4 py-3">{a.predicted_shot ? <Pill>{a.predicted_shot}</Pill> : <span className="text-slate-400">—</span>}</td>
                  <td className="px-4 py-3"><ScoreBadge value={a.overall_score} /></td>
                  <td className="px-4 py-3 text-slate-600">{a.footwork_score != null ? Math.round(a.footwork_score) : '—'}</td>
                  <td className="px-4 py-3 text-slate-600">{a.bat_swing_score != null ? Math.round(a.bat_swing_score) : '—'}</td>
                  <td className="px-4 py-3 text-slate-600">{a.balance_score != null ? Math.round(a.balance_score) : '—'}</td>
                  <td className="px-4 py-3"><Link to={`/player/analysis/${a.analysis_id}`} className="rounded-lg border border-brand-200 px-3 py-1.5 text-xs font-medium text-brand-600 hover:bg-brand-50">View Report</Link></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
