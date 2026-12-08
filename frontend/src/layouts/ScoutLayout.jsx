import { useNavigate } from 'react-router-dom'
import { LayoutDashboard, Users, Star } from 'lucide-react'
import AppShell from '../components/AppShell'

const items = [
  { to: '/scout/dashboard', label: 'Dashboard', icon: <LayoutDashboard size={17} />, end: true },
  { to: '/scout/players', label: 'Player Pool', icon: <Users size={17} /> },
  { to: '/scout/shortlist', label: 'Shortlist', icon: <Star size={17} /> },
]

export default function ScoutLayout() {
  const navigate = useNavigate()
  return <AppShell items={items} homePath="/scout/dashboard"
    searchPlaceholder="Search players by name, location or academy..." onSearch={(q) => navigate(`/scout/players${q ? `?name=${encodeURIComponent(q)}` : ''}`)} />
}
