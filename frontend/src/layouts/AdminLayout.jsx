import { LayoutDashboard, Users, ListChecks, Boxes } from 'lucide-react'
import AppShell from '../components/AppShell'

const items = [
  { to: '/admin/dashboard', label: 'Overview', icon: <LayoutDashboard size={17} />, end: true },
  { to: '/admin/users', label: 'Users', icon: <Users size={17} /> },
  { to: '/admin/analyses', label: 'Analysis Jobs', icon: <ListChecks size={17} /> },
  { to: '/admin/models', label: 'Models', icon: <Boxes size={17} /> },
]

export default function AdminLayout() { return <AppShell items={items} homePath="/admin/dashboard" /> }
