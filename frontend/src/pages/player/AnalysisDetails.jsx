import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { CheckCircle2, AlertTriangle, Sparkles, Share2, Download } from 'lucide-react'
import api, { apiErrorMessage } from '../../services/api'
import { analysisService } from '../../services/analysisService'
import LoadingSpinner from '../../components/LoadingSpinner'
import ErrorMessage from '../../components/ErrorMessage'
import PerformanceRadar from '../../components/PerformanceRadar'
import ShapContributionChart from '../../components/ShapContributionChart'
import AnalysisSummary from '../../components/AnalysisSummary'
import DrillCard from '../../components/DrillCard'
import CircularScore from '../../components/CircularScore'
import Tabs from '../../components/Tabs'
import Thumb from '../../components/Thumb'
import CoachingFeedback from '../../components/CoachingFeedback'
import { formatPercent, formatDate, formatScore } from '../../utils/formatters'

const METRICS = [['footwork', 'Footwork'], ['bat_swing', 'Bat Swing'], ['balance', 'Balance'], ['head_stability', 'Head Position'], ['timing', 'Timing']]

function Row({ label, value }) {
  const color = value >= 80 ? 'text-pitch-600' : value >= 60 ? 'text-amber-600' : 'text-cherry-600'
  return <div className="flex items-center justify-between text-sm"><span className="text-slate-600">{label}</span><span className={`font-semibold ${color}`}>{formatScore(value)}</span></div>
}

function Panel({ tone, icon, title, children }) {
  const t = { green: 'border-pitch-500/25 bg-pitch-50 text-pitch-600', amber: 'border-amber-500/25 bg-amber-50 text-amber-600', brand: 'border-brand-500/25 bg-brand-50 text-brand-600' }[tone]
  return (
    <div className={`rounded-2xl border p-4 ${t}`}>
      <h4 className="mb-2 flex items-center gap-2 text-sm font-semibold">{icon} {title}</h4>
      <div className="text-sm text-slate-700">{children}</div>
    </div>
  )
}

export default function AnalysisDetails() {
  const { analysisId } = useParams()
  const [report, setReport] = useState(null)
  const [videoUrl, setVideoUrl] = useState(null)
  const [videoError, setVideoError] = useState(null)
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(true)
  const [copied, setCopied] = useState(false)

  useEffect(() => {
    analysisService.getReport(analysisId).then(setReport).catch(setError).finally(() => setLoading(false))
    let url
    api.get(`/analyses/${analysisId}/video`, { responseType: 'blob' })
      .then((r) => { url = URL.createObjectURL(r.data); setVideoUrl(url) })
      .catch(async (e) => {
        // The backend returns a JSON error even for a blob request; parse it
        // so a real problem (e.g. the file missing from storage) is visible
        // instead of silently falling back to a placeholder thumbnail.
        let message = 'Video could not be loaded.'
        try {
          const text = await e?.response?.data?.text?.()
          if (text) message = JSON.parse(text)?.error?.message || message
        } catch { /* keep default message */ }
        setVideoError(message)
      })
    return () => { if (url) URL.revokeObjectURL(url) }
  }, [analysisId])

  if (loading) return <LoadingSpinner label="Loading analysis…" />
  if (error) return <ErrorMessage message={apiErrorMessage(error, 'Could not load analysis.')} />
  if (!report) return null

  const share = async () => { await navigator.clipboard?.writeText(window.location.href); setCopied(true); setTimeout(() => setCopied(false), 1800) }
  const download = () => {
    const blob = new Blob([JSON.stringify(report, null, 2)], { type: 'application/json' })
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = `athlix-analysis-${report.analysis_id}.json`; a.click()
  }

  const topPos = report.shap.positive?.[0]
  const topNeg = report.shap.negative?.[0]

  const insights = (
    <div className="grid gap-4 lg:grid-cols-3">
      <Panel tone="green" icon={<CheckCircle2 size={16} />} title="What You Did Well"><ul className="space-y-1.5">{report.strengths.map((s, i) => <li key={i}>• {s}</li>)}</ul></Panel>
      <Panel tone="amber" icon={<AlertTriangle size={16} />} title="Areas to Improve"><ul className="space-y-1.5">{report.weaknesses.map((s, i) => <li key={i}>• {s}</li>)}</ul></Panel>
      <Panel tone="brand" icon={<Sparkles size={16} />} title="AI Feedback">
        {topPos || topNeg ? (
          <p>
            {topPos && <>The feature <b>{topPos.feature}</b> contributed most positively to the model's prediction. </>}
            {topNeg && <>The feature <b>{topNeg.feature}</b> contributed most negatively. </>}
            <span className="text-slate-500">This reflects the model's reasoning, not a proven cause.</span>
          </p>
        ) : <p className="text-slate-500">No SHAP explanation is available for this analysis.</p>}
      </Panel>
    </div>
  )

  const tabs = [
    { key: 'insights', label: 'Key Insights', content: insights },
    { key: 'pose', label: 'Pose Breakdown', content: <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm"><PerformanceRadar scores={report.scores} /></div> },
    { key: 'metrics', label: 'Metrics', content: (
      <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <h4 className="mb-3 text-sm font-semibold text-slate-900">Why this score? (AI explanation)</h4>
        <ShapContributionChart positive={report.shap.positive} negative={report.shap.negative} />
      </div>) },
    { key: 'recs', label: 'Recommendations', content: report.recommendations.length === 0
      ? <p className="text-sm text-slate-500">No specific drills recommended — solid all-round performance.</p>
      : <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">{report.recommendations.map((r) => (
          <DrillCard key={r.drill_id} drill={{ name: r.name, description: r.reason, difficulty: r.difficulty, duration_minutes: r.duration_minutes }} />))}</div> },
  ]

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Analysis Report</h1>
          <p className="text-sm text-slate-500">{report.shot?.label ? `${report.shot.label} Session` : 'Batting Session'} • {formatDate(report.created_at)}</p>
        </div>
        <div className="flex gap-2">
          <button onClick={share} className="flex items-center gap-2 rounded-lg border border-brand-200 bg-white px-4 py-2 text-sm font-medium text-brand-600 hover:bg-brand-50"><Share2 size={15} /> {copied ? 'Link copied' : 'Share Report'}</button>
          <button onClick={download} className="flex items-center gap-2 rounded-lg bg-brand-500 px-4 py-2 text-sm font-semibold text-white hover:bg-brand-600"><Download size={15} /> Download</button>
        </div>
      </div>

      <AnalysisSummary report={report} />

      <div className="grid gap-4 lg:grid-cols-[1.4fr_1fr]">
        <div className="overflow-hidden rounded-2xl border border-slate-200 bg-black shadow-sm">
          {videoUrl ? (
            <video controls src={videoUrl} className="max-h-[420px] w-full" />
          ) : videoError ? (
            <div className="flex h-72 w-full flex-col items-center justify-center gap-2 bg-navy-900 px-6 text-center">
              <p className="text-sm font-medium text-red-400">Video unavailable</p>
              <p className="text-xs text-slate-400">{videoError}</p>
            </div>
          ) : (
            <Thumb className="h-72 w-full rounded-none" />
          )}
        </div>
        <div className="space-y-4">
          <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
            <p className="text-xs text-slate-500">Detected Shot</p>
            <p className="mt-1 text-2xl font-bold text-slate-900">{report.shot?.label || 'Unclassified'}</p>
            {report.shot?.confidence != null && <span className="mt-2 inline-flex items-center gap-1 rounded-md bg-pitch-50 px-2.5 py-1 text-xs font-medium text-pitch-600"><CheckCircle2 size={12} /> {formatPercent(report.shot.confidence)} Confidence</span>}
          </div>
          <div className="grid grid-cols-[auto_1fr] items-center gap-5 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
            <CircularScore value={report.scores.overall} size={120} />
            <div className="space-y-2.5">{METRICS.map(([k, l]) => <Row key={k} label={l} value={report.scores[k]} />)}</div>
          </div>
        </div>
      </div>

      <Tabs tabs={tabs} />

      <CoachingFeedback analysisId={analysisId} />

      <div className="rounded-xl border border-slate-200 bg-white p-4 text-xs text-slate-500">
        Performance scores are model estimates, not professional certification. SHAP values explain the model's prediction, not a biomechanical cause. Single-camera pose analysis has limitations and should not be the sole basis for high-stakes selection decisions.
      </div>
    </div>
  )
}
