import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { scoutService } from '../../services/scoutService'
import api from '../../services/api'
import LoadingSpinner from '../../components/LoadingSpinner'
import ScoreCard from '../../components/ScoreCard'
import PerformanceRadar from '../../components/PerformanceRadar'
import ShapContributionChart from '../../components/ShapContributionChart'
import StrengthCard from '../../components/StrengthCard'
import WeaknessCard from '../../components/WeaknessCard'
import ShortlistButton from '../../components/ShortlistButton'
import Pill from '../../components/Pill'
import ScoreBadge from '../../components/ScoreBadge'
import Thumb from '../../components/Thumb'
import { formatDate } from '../../utils/formatters'

export default function PlayerDetails() {
  const { playerId } = useParams()
  const [data, setData] = useState(null)
  const [activeId, setActiveId] = useState(null)
  const [videoUrl, setVideoUrl] = useState(null)
  const [videoError, setVideoError] = useState(null)

  useEffect(() => {
    scoutService.playerDetails(playerId).then((d) => {
      setData(d)
      if (d.latest_report) setActiveId(d.latest_report.analysis_id)
    })
  }, [playerId])

  // Loads the video for whichever analysis is selected (defaults to the
  // player's latest one; clicking a row in "Analysis History" switches it).
  useEffect(() => {
    if (!activeId) return
    let url
    setVideoUrl(null)
    setVideoError(null)
    api.get(`/analyses/${activeId}/video`, { responseType: 'blob' })
      .then((r) => { url = URL.createObjectURL(r.data); setVideoUrl(url) })
      .catch(async (e) => {
        let message = 'Video could not be loaded.'
        try {
          const text = await e?.response?.data?.text?.()
          if (text) message = JSON.parse(text)?.error?.message || message
        } catch { /* keep default message */ }
        setVideoError(message)
      })
    return () => { if (url) URL.revokeObjectURL(url) }
  }, [activeId])

  if (!data) return <LoadingSpinner label="Loading player…" />
  const { player, history, latest_report } = data

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">{player.name}</h1>
          <p className="text-sm text-slate-500">{player.city} • Age {player.age ?? '—'} • {player.primary_role}</p>
        </div>
        <ShortlistButton player={{ player_id: player.id, is_shortlisted: false }} />
      </div>

      {!latest_report ? (
        <p className="text-slate-500">No analyses available for this player yet.</p>
      ) : (
        <>
          <div className="overflow-hidden rounded-2xl border border-slate-200 bg-black shadow-sm">
            {videoUrl ? (
              <video controls src={videoUrl} className="max-h-[420px] w-full" />
            ) : videoError ? (
              <div className="flex h-64 w-full flex-col items-center justify-center gap-2 bg-navy-900 px-6 text-center">
                <p className="text-sm font-medium text-red-400">Video unavailable</p>
                <p className="text-xs text-slate-400">{videoError}</p>
              </div>
            ) : (
              <Thumb className="h-64 w-full rounded-none" />
            )}
          </div>

          <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
            {Object.entries(latest_report.scores).map(([k, v]) => <ScoreCard key={k} label={k.replace('_', ' ')} value={v} />)}
          </div>
          <div className="grid gap-4 lg:grid-cols-2">
            <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm"><h3 className="mb-2 font-semibold text-slate-900">Performance Breakdown</h3><PerformanceRadar scores={latest_report.scores} /></div>
            <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm"><h3 className="mb-3 font-semibold text-slate-900">Why this score?</h3><ShapContributionChart positive={latest_report.shap.positive} negative={latest_report.shap.negative} /></div>
          </div>
          <div className="grid gap-4 sm:grid-cols-2"><StrengthCard items={latest_report.strengths} /><WeaknessCard items={latest_report.weaknesses} /></div>
        </>
      )}

      <div>
        <h3 className="mb-2 font-semibold text-slate-900">Analysis History</h3>
        <p className="mb-2 text-xs text-slate-400">Click a row to load that session's video above.</p>
        <div className="overflow-x-auto rounded-2xl border border-slate-200 bg-white shadow-sm">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-200 bg-slate-50 text-xs text-slate-500"><tr><th className="px-4 py-3">Date</th><th className="px-4 py-3">Shot</th><th className="px-4 py-3">Overall</th></tr></thead>
            <tbody>{history.map((h) => (
              <tr key={h.analysis_id} onClick={() => setActiveId(h.analysis_id)}
                className={`cursor-pointer border-t border-slate-100 hover:bg-orange-50/60 ${activeId === h.analysis_id ? 'bg-orange-50/70' : ''}`}>
                <td className="px-4 py-2 text-slate-600">{formatDate(h.created_at)}</td>
                <td className="px-4 py-2">{h.predicted_shot ? <Pill>{h.predicted_shot}</Pill> : <span className="text-slate-400">—</span>}</td>
                <td className="px-4 py-2"><ScoreBadge value={h.overall_score} /></td>
              </tr>))}</tbody>
          </table>
        </div>
      </div>
      <Link to="/scout/players" className="text-sm font-medium text-brand-600 hover:underline">← Back to Player Pool</Link>
    </div>
  )
}
