import { useEffect, useState } from 'react'
import api from '../../services/api'
import LoadingSpinner from '../../components/LoadingSpinner'

export default function AnalysisJobs() {
  const [jobs, setJobs] = useState(null)
  useEffect(() => { api.get('/admin/jobs').then((r) => setJobs(r.data)) }, [])
  if (!jobs) return <LoadingSpinner label="Loading jobs…" />
  return (
    <div>
      <h1 className="mb-4 text-2xl font-bold text-slate-900">Analysis Jobs</h1>
      <div className="overflow-x-auto rounded-2xl border border-slate-200 bg-white shadow-sm">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-slate-200 bg-slate-50 text-xs text-slate-500"><tr>{['ID', 'Video', 'Status', 'Stage', 'Progress', 'Error'].map((h) => <th key={h} className="px-4 py-3 font-semibold">{h}</th>)}</tr></thead>
          <tbody>{jobs.map((j) => (
            <tr key={j.id} className="border-t border-slate-100 text-slate-600"><td className="px-4 py-3">{j.id}</td><td className="px-4 py-3">{j.video_id}</td><td className="px-4 py-3">{j.status}</td><td className="px-4 py-3">{j.current_stage}</td><td className="px-4 py-3">{j.progress}%</td><td className="px-4 py-3 text-cherry-600">{j.error_message || '—'}</td></tr>))}</tbody>
        </table>
      </div>
    </div>
  )
}
