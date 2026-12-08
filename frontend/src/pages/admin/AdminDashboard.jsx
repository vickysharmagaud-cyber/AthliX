import { useEffect, useState } from 'react'
import api from '../../services/api'
import StatCard from '../../components/StatCard'
import LoadingSpinner from '../../components/LoadingSpinner'
import { Users, Video, ClipboardList, AlertTriangle } from 'lucide-react'

export default function AdminDashboard() {
  const [stats, setStats] = useState(null)
  useEffect(() => { api.get('/admin/statistics').then((r) => setStats(r.data)) }, [])
  if (!stats) return <LoadingSpinner label="Loading statistics…" />
  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-slate-900">Admin Overview</h1>
      <div className="grid grid-cols-2 gap-4 xl:grid-cols-4">
        <StatCard label="Total Users" value={stats.total_users} icon={<Users size={20} />} />
        <StatCard label="Total Videos" value={stats.total_videos} icon={<Video size={20} />} accent="pitch" />
        <StatCard label="Total Analyses" value={stats.total_analyses} icon={<ClipboardList size={20} />} accent="purple" />
        <StatCard label="Jobs Failed" value={stats.jobs_failed} icon={<AlertTriangle size={20} />} accent="cherry" />
      </div>
    </div>
  )
}
