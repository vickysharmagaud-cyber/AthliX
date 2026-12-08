import { formatScore } from '../utils/formatters'
const REL = {
  HIGH: 'bg-pitch-50 text-pitch-600 dark:bg-pitch-500/15 dark:text-pitch-400',
  MEDIUM: 'bg-amber-50 text-amber-600 dark:bg-amber-500/15 dark:text-amber-400',
  LOW: 'bg-cherry-50 text-cherry-600 dark:bg-cherry-500/15 dark:text-cherry-400',
}
export default function AnalysisSummary({ report }) {
  if (!report) return null
  const { quality, model } = report
  return (
    <div className="flex flex-wrap items-center gap-3 rounded-2xl border border-slate-200 bg-white p-4 text-sm dark:border-white/10 dark:bg-navy-900">
      <span className={`rounded-full px-3 py-1 font-medium ${REL[quality?.analysis_reliability] || 'bg-slate-100 text-slate-600'}`}>
        Reliability: {quality?.analysis_reliability || 'Unknown'}
      </span>
      <span className="text-slate-500 dark:text-slate-400">Pose quality: {formatScore((quality?.pose_quality || 0) * 100)}%</span>
      {model?.is_demo && <span className="rounded-full bg-purple-50 px-3 py-1 font-medium text-purple-600 dark:bg-purple-500/15 dark:text-purple-300">Demo model — not trained on real coach-labeled data</span>}
      {model?.version && <span className="text-slate-400">Model {model.version}</span>}
    </div>
  )
}
