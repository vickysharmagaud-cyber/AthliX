import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import VideoUploader from '../../components/VideoUploader'
import AnalysisStatus from '../../components/AnalysisStatus'
import { useAnalysisPolling } from '../../hooks/useAnalysis'

export default function UploadAnalysis() {
  const [uploadResult, setUploadResult] = useState(null)
  const { status } = useAnalysisPolling(uploadResult?.analysis_job_id)
  const navigate = useNavigate()
  if (status?.status === 'COMPLETED' && status?.analysis_id) setTimeout(() => navigate(`/player/analysis/${status.analysis_id}`), 500)

  return (
    <div className="mx-auto max-w-xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Upload Batting Video</h1>
        <p className="text-sm text-slate-500">A short, full-body, well-lit clip works best.</p>
      </div>
      {!uploadResult ? <VideoUploader onUploaded={setUploadResult} /> : (
        <div className="space-y-4"><p className="text-sm text-slate-500">Video uploaded. Running AI analysis…</p><AnalysisStatus status={status} /></div>
      )}
    </div>
  )
}
