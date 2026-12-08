import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Video, Target, Gauge, Trophy } from 'lucide-react'
import { playerService } from '../../services/playerService'
import { drillService } from '../../services/drillService'
import { useAuth } from '../../hooks/useAuth'
import LoadingSpinner from '../../components/LoadingSpinner'
import ErrorMessage from '../../components/ErrorMessage'
import StatCard from '../../components/StatCard'
import Pill from '../../components/Pill'
import ScoreBadge from '../../components/ScoreBadge'
import Thumb from '../../components/Thumb'
import PerformanceTrend from '../../components/PerformanceTrend'
import DrillCard from '../../components/DrillCard'
import Button from '../../components/Button'
import { apiErrorMessage } from '../../services/api'
import { formatDate, formatScore } from '../../utils/formatters'

export default function PlayerDashboard() {
  const { user } = useAuth()
  const [dash, setDash] = useState(null)
  const [history, setHistory] = useState([])
  const [drills, setDrills] = useState([])
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([playerService.getDashboard(), playerService.getHistory(), drillService.mine()])
      .then(([d, h, dr]) => { setDash(d); setHistory(h); setDrills(dr) })
      .catch(setError).finally(() => setLoading(false))
  }, [])

  if (loading) return <LoadingSpinner label="Loading dashboard…" />
  if (error) return <ErrorMessage message={apiErrorMessage(error, 'Could not load dashboard.')} />

  const scored = history.filter((h) => h.overall_score != null)
  const avg = scored.length ? scored.reduce((s, h) => s + h.overall_score, 0) / scored.length : null
  const shotTypes = new Set(history.map((h) => h.predicted_shot).filter(Boolean)).size
  const completed = drills.filter((d) => d.status === 'COMPLETED').length
  const open = drills.filter((d) => d.status !== 'COMPLETED').slice(0, 3)

  return (
    <div className="space-y-7">
      <div className="flex flex-wrap items-end justify-between gap-4 rounded-2xl border border-orange-100 bg-gradient-to-r from-white to-orange-50/40 p-5 shadow-sm">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">Welcome back, {user?.name?.split(' ')[0]}! 👋</h1>
          <p className="text-sm text-slate-500">Keep practicing. Track your progress and improve with AI insights.</p>
        </div>
        <Link to="/player/upload"><Button>Upload New Video</Button></Link>
      </div>

      <div className="grid grid-cols-2 gap-4 xl:grid-cols-4">
        <StatCard label="Videos Analyzed" value={history.length} icon={<Video size={20} />} />
        <StatCard label="Shot Types Detected" value={shotTypes} icon={<Target size={20} />} accent="purple" />
        <StatCard label="Avg Overall Score" value={avg != null ? formatScore(avg) : '—'} icon={<Gauge size={20} />} accent="pitch" />
        <StatCard label="Drills Completed" value={completed} icon={<Trophy size={20} />} accent="amber" />
      </div>

      {history.length === 0 ? (
        <div className="rounded-2xl border border-slate-200 bg-white p-10 text-center shadow-sm">
          <p className="mb-4 text-slate-500">You haven't uploaded a batting video yet.</p>
          <Link to="/player/upload"><Button>Upload Your First Video</Button></Link>
        </div>
      ) : (
        <>
          <div>
            <div className="mb-3 flex items-center justify-between">
              <h3 className="text-lg font-semibold text-slate-900">Recent Analyses</h3>
              <Link to="/player/history" className="text-sm font-semibold text-brand-600 hover:underline">View All →</Link>
            </div>
            <div className="space-y-3">
              {history.slice(0, 4).map((a) => (
                <div key={a.analysis_id} className="flex flex-wrap items-center gap-4 rounded-2xl border border-slate-200/80 bg-white p-3 shadow-sm transition hover:-translate-y-0.5 hover:border-orange-200 hover:shadow-md">
                  <Thumb className="h-16 w-24" />
                  <div className="min-w-0 flex-1">
                    <p className="font-semibold text-slate-900">{a.predicted_shot ? `${a.predicted_shot} Session` : 'Batting Session'}</p>
                    <p className="text-xs text-slate-500">{formatDate(a.created_at)}</p>
                  </div>
                  {a.predicted_shot && <Pill>{a.predicted_shot}</Pill>}
                  <ScoreBadge value={a.overall_score} />
                  <Link to={`/player/analysis/${a.analysis_id}`}><Button variant="secondary">View Report</Button></Link>
                </div>
              ))}
            </div>
          </div>
          <div className="rounded-2xl border border-slate-200/80 bg-white p-5 shadow-sm">
            <h3 className="mb-3 text-lg font-semibold text-slate-900">Performance Trend</h3>
            <PerformanceTrend points={dash.score_trend} />
          </div>
        </>
      )}

      {open.length > 0 && (
        <div>
          <div className="mb-3 flex items-center justify-between">
            <h3 className="text-lg font-semibold text-slate-900">Recommended for You</h3>
            <Link to="/player/drills" className="text-sm font-semibold text-brand-600 hover:underline">View All →</Link>
          </div>
          <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">{open.map((pd) => <DrillCard key={pd.id} drill={pd.drill} progress={pd.progress} />)}</div>
        </div>
      )}
    </div>
  )
}
