const STAGES = {
  UPLOADED: 'Uploaded', VALIDATING: 'Validating video', EXTRACTING_POSE: 'Detecting pose (MediaPipe)',
  EXTRACTING_FEATURES: 'Extracting biomechanical features', RUNNING_ML: 'Running XGBoost models',
  GENERATING_EXPLANATION: 'Generating SHAP explanation', GENERATING_FEEDBACK: 'Generating feedback & drills',
  SAVING_RESULTS: 'Saving results', COMPLETED: 'Completed', FAILED: 'Failed',
}
export default function AnalysisStatus({ status }) {
  if (!status) return null
  const failed = status.status === 'FAILED'
  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
      <div className="mb-2 flex items-center justify-between">
        <span className="font-medium text-slate-900">{STAGES[status.current_stage] || status.current_stage}</span>
        <span className="text-sm text-slate-500">{status.progress}%</span>
      </div>
      <div className="h-2 overflow-hidden rounded-full bg-slate-100">
        <div className={`h-full rounded-full transition-all ${failed ? 'bg-cherry-500' : 'bg-brand-500'}`} style={{ width: `${status.progress}%` }} />
      </div>
      {failed && status.error_message && <p className="mt-3 text-sm text-cherry-600">{status.error_message}</p>}
    </div>
  )
}
