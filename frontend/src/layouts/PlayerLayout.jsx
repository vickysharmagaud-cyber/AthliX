import { useNavigate } from 'react-router-dom'
import { LayoutDashboard, UploadCloud, History, Dumbbell, TrendingUp, Settings } from 'lucide-react'
import AppShell from '../components/AppShell'

const items = [
  { to: '/player/dashboard', label: 'Dashboard', icon: <LayoutDashboard size={17} />, end: true },
  { to: '/player/upload', label: 'My Uploads', icon: <UploadCloud size={17} /> },
  { to: '/player/history', label: 'Analysis History', icon: <History size={17} /> },
  { to: '/player/drills', label: 'Recommended Drills', icon: <Dumbbell size={17} /> },
  { to: '/player/progress', label: 'Progress', icon: <TrendingUp size={17} /> },
  { to: '/player/profile', label: 'Profile & Settings', icon: <Settings size={17} /> },
]

export default function PlayerLayout() {
  const navigate = useNavigate()
  return <AppShell items={items} homePath="/player/dashboard" profilePath="/player/profile"
    searchPlaceholder="Search for drills, analysis, or help..." onSearch={(q) => navigate(`/player/drills${q ? `?q=${encodeURIComponent(q)}` : ''}`)} />
}
