import { Sparkles, CheckCircle2, TrendingUp, Dumbbell, Info, RefreshCw, Target } from 'lucide-react'
import { useCoaching } from '../hooks/useCoaching'
import { formatPercent } from '../utils/formatters'

/** "Balance score · 88.4/100", "Stride length proxy · 0.312 torso lengths" */
function evidenceText(ref) {
  if (ref.value == null) return ref.label
  const unit = ref.unit === 'out of 100' ? '/100' : ref.unit ? ` ${ref.unit}` : ''
  return `${ref.label} · ${ref.value}${unit}`
}

function EvidenceChips({ items = [] }) {
  if (!items.length) return null
  return (
    <div className="mt-2 flex flex-wrap gap-1.5">
      {items.map((ref) => (
        <span key={ref.key} title={ref.key}
          className="rounded-md bg-slate-100 px-2 py-0.5 text-[11px] font-medium text-slate-600">
          {evidenceText(ref)}
        </span>
      ))}
    </div>
  )
}

function PointList({ title, tone, icon, items }) {
  const tones = {
    green: 'border-pitch-500/25 bg-pitch-50 text-pitch-600',
    amber: 'border-amber-500/25 bg-amber-50 text-amber-600',
  }[tone]
  return (
    <div className={`rounded-2xl border p-4 ${tones}`}>
      <h4 className="mb-2 flex items-center gap-2 text-sm font-semibold">{icon} {title}</h4>
      {items.length === 0 ? (
        <p className="text-sm text-slate-500">Nothing here is clearly supported by your measurements yet.</p>
      ) : (
        <ul className="space-y-3">
          {items.map((p, i) => (
            <li key={i} className="text-sm text-slate-700">
              <p className="font-semibold text-slate-900">{p.title}</p>
              <p className="mt-0.5">{p.explanation}</p>
              <EvidenceChips items={p.evidence} />
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}

function Skeleton() {
  return (
    <div className="animate-pulse space-y-3" aria-hidden="true">
      <div className="h-4 w-2/3 rounded bg-slate-100" />
      <div className="h-4 w-full rounded bg-slate-100" />
      <div className="h-4 w-5/6 rounded bg-slate-100" />
    </div>
  )
}

function Feedback({ fb }) {
  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-start gap-3 rounded-2xl border border-slate-200 bg-slate-50 p-4">
        <div className="min-w-0 flex-1">
          <p className="text-xs font-medium text-slate-500">Shot type</p>
          <p className="text-lg font-bold text-slate-900">
            {fb.shot.reliable ? fb.shot.label : 'Not identified with enough confidence'}
          </p>
          <p className="mt-1 text-sm text-slate-600">{fb.shot.explanation}</p>
        </div>
        {fb.shot.confidence != null && (
          <span className={`rounded-md px-2.5 py-1 text-xs font-medium ${
            fb.shot.reliable ? 'bg-pitch-50 text-pitch-600' : 'bg-amber-50 text-amber-600'}`}>
            {formatPercent(fb.shot.confidence)} classifier confidence
          </span>
        )}
      </div>

      <div className="rounded-2xl border border-brand-200 bg-brand-50 p-4">
        <p className="text-xs font-semibold text-brand-600">Your coaching summary</p>
        <p className="mt-1 text-sm leading-relaxed text-slate-800">{fb.coaching_summary}</p>
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <PointList title="Key strengths" tone="green" icon={<CheckCircle2 size={16} />} items={fb.strengths} />
        <PointList title="Areas to improve" tone="amber" icon={<TrendingUp size={16} />} items={fb.improvements} />
      </div>

      {fb.measurement_notes.length > 0 && (
        <div className="rounded-2xl border border-slate-200 p-4">
          <h4 className="mb-2 flex items-center gap-2 text-sm font-semibold text-slate-900">
            <Info size={16} className="text-brand-500" /> What these measurements mean
          </h4>
          <ul className="space-y-2">
            {fb.measurement_notes.map((n, i) => (
              <li key={i} className="text-sm text-slate-700">
                <span className="font-medium text-slate-900">{evidenceText(n.metric)}</span> — {n.plain_language}
              </li>
            ))}
          </ul>
        </div>
      )}

      <div>
        <h4 className="mb-3 flex items-center gap-2 text-sm font-semibold text-slate-900">
          <Dumbbell size={16} className="text-brand-500" /> Practice drills for you
        </h4>
        {fb.drills.length === 0 ? (
          <p className="text-sm text-slate-500">
            No drills are suggested because your measurements do not point to a specific area to practise.
          </p>
        ) : (
          <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
            {fb.drills.map((d, i) => (
              <div key={i} className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
                <p className="font-semibold text-slate-900">{d.name}</p>
                <p className="mt-1 text-sm text-slate-600">{d.purpose}</p>
                <p className="mt-2 inline-flex items-center gap-1 rounded-md bg-brand-50 px-2 py-0.5 text-[11px] font-medium text-brand-600">
                  <Target size={11} /> {d.target_metric.label}
                </p>
                <ol className="mt-3 list-decimal space-y-1 pl-5 text-sm text-slate-700">
                  {d.steps.map((s, j) => <li key={j}>{s}</li>)}
                </ol>
                <p className="mt-3 text-xs font-medium text-slate-500">{d.reps_or_duration}</p>
              </div>
            ))}
          </div>
        )}
      </div>

      <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
        <h4 className="mb-2 text-sm font-semibold text-slate-900">Limitations of this analysis</h4>
        <ul className="list-disc space-y-1 pl-5 text-xs text-slate-600">
          {fb.limitations.map((l, i) => <li key={i}>{l}</li>)}
        </ul>
      </div>

      <p className="text-xs text-slate-400">{fb.disclaimer}</p>
    </div>
  )
}

export default function CoachingFeedback({ analysisId }) {
  const { data, loading, busy, requestError, forbidden, retry } = useCoaching(analysisId)
  const status = data?.status

  let body
  if (loading) {
    body = <Skeleton />
  } else if (status === 'READY' && data.feedback) {
    body = <Feedback fb={data.feedback} />
  } else if (busy || status === 'GENERATING') {
    body = (
      <div role="status" aria-live="polite" className="flex items-center gap-3 text-sm text-slate-600">
        <div className="h-5 w-5 animate-spin rounded-full border-2 border-slate-200 border-t-brand-500" />
        Your AI coach is reviewing your measurements. This can take up to a minute…
      </div>
    )
  } else if (status === 'UNAVAILABLE') {
    body = <p className="text-sm text-slate-500">AI coaching feedback is not enabled on this server.</p>
  } else if (status === 'FAILED' || requestError) {
    body = (
      <div role="alert" className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-red-200 bg-red-50 p-4">
        <p className="text-sm text-red-700">{requestError || data?.error?.message || 'AI feedback could not be generated.'}</p>
        {!forbidden && data?.error?.code !== 'LLM_ATTEMPTS_EXHAUSTED' && (
          <button onClick={retry} disabled={busy}
            className="flex items-center gap-2 rounded-lg bg-brand-500 px-4 py-2 text-sm font-semibold text-white hover:bg-brand-600 disabled:opacity-50">
            <RefreshCw size={14} /> Try again
          </button>
        )}
      </div>
    )
  } else {
    body = (
      <p className="text-sm text-slate-500">
        {forbidden
          ? 'AI coaching feedback has not been generated for this analysis yet. Only its owner can request it.'
          : 'AI coaching feedback has not been generated for this analysis yet.'}
      </p>
    )
  }

  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm" aria-label="AI coach feedback">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
        <h3 className="flex items-center gap-2 text-lg font-semibold text-slate-900">
          <span className="flex h-8 w-8 items-center justify-center rounded-full bg-brand-50 text-brand-600"><Sparkles size={16} /></span>
          AI Coach Feedback
        </h3>
        <span className="rounded-full bg-navy-900 px-3 py-1 text-[11px] font-medium text-white">
          AI-generated · explains your scores, never changes them
        </span>
      </div>
      {body}
    </section>
  )
}
