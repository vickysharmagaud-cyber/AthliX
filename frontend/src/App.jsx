import { Routes, Route, Navigate } from 'react-router-dom'

import ProtectedRoute from './components/ProtectedRoute'
import RoleGuard from './components/RoleGuard'

import Landing from './pages/marketing/Landing'
import Login from './pages/auth/Login'
import Register from './pages/auth/Register'

import PlayerLayout from './layouts/PlayerLayout'
import PlayerDashboard from './pages/player/PlayerDashboard'
import UploadAnalysis from './pages/player/UploadAnalysis'
import AnalysisDetails from './pages/player/AnalysisDetails'
import AnalysisHistory from './pages/player/AnalysisHistory'
import Drills from './pages/player/Drills'
import Progress from './pages/player/Progress'
import Profile from './pages/player/Profile'

import ScoutLayout from './layouts/ScoutLayout'
import ScoutDashboard from './pages/scout/ScoutDashboard'
import PlayerPool from './pages/scout/PlayerPool'
import PlayerDetails from './pages/scout/PlayerDetails'
import Shortlist from './pages/scout/Shortlist'

import AdminLayout from './layouts/AdminLayout'
import AdminDashboard from './pages/admin/AdminDashboard'
import Users from './pages/admin/Users'
import AnalysisJobs from './pages/admin/AnalysisJobs'
import Models from './pages/admin/Models'

import { useAuth } from './hooks/useAuth'

function Home() {
  const { user } = useAuth()
  if (!user) return <Landing />
  const dest = { PLAYER: '/player/dashboard', SCOUT: '/scout/dashboard', ADMIN: '/admin/dashboard' }[user.role]
  return <Navigate to={dest || '/login'} replace />
}

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Home />} />
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />

      <Route
        path="/player"
        element={
          <ProtectedRoute>
            <RoleGuard allow={['PLAYER']}><PlayerLayout /></RoleGuard>
          </ProtectedRoute>
        }
      >
        <Route path="dashboard" element={<PlayerDashboard />} />
        <Route path="upload" element={<UploadAnalysis />} />
        <Route path="analysis/:analysisId" element={<AnalysisDetails />} />
        <Route path="history" element={<AnalysisHistory />} />
        <Route path="drills" element={<Drills />} />
        <Route path="progress" element={<Progress />} />
        <Route path="profile" element={<Profile />} />
      </Route>

      <Route
        path="/scout"
        element={
          <ProtectedRoute>
            <RoleGuard allow={['SCOUT']}><ScoutLayout /></RoleGuard>
          </ProtectedRoute>
        }
      >
        <Route path="dashboard" element={<ScoutDashboard />} />
        <Route path="players" element={<PlayerPool />} />
        <Route path="players/:playerId" element={<PlayerDetails />} />
        <Route path="shortlist" element={<Shortlist />} />
      </Route>

      <Route
        path="/admin"
        element={
          <ProtectedRoute>
            <RoleGuard allow={['ADMIN']}><AdminLayout /></RoleGuard>
          </ProtectedRoute>
        }
      >
        <Route path="dashboard" element={<AdminDashboard />} />
        <Route path="users" element={<Users />} />
        <Route path="analyses" element={<AnalysisJobs />} />
        <Route path="models" element={<Models />} />
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}
