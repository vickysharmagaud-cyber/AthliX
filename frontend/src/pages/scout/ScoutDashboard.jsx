import { useEffect, useState, useMemo } from 'react'
import { Users, ClipboardCheck, Star, TrendingUp } from 'lucide-react'
import { scoutService } from '../../services/scoutService'
import StatCard from '../../components/StatCard'
import LoadingSpinner from '../../components/LoadingSpinner'
import PlayerTable from '../../components/PlayerTable'
import PlayerFilters from '../../components/PlayerFilters'

export default function ScoutDashboard() {
  const [players, setPlayers] = useState(null)
  const [shortlist, setShortlist] = useState(null)
  const load = (filters = {}) => scoutService.playerPool(filters).then(setPlayers)
  const refresh = () => { load(); scoutService.getShortlist().then(setShortlist) }
  useEffect(() => { refresh() }, [])

  const cities = useMemo(() => {
    const counts = {}
    ;(players || []).forEach((p) => { if (p.city) counts[p.city] = (counts[p.city] || 0) + 1 })
    return Object.entries(counts).sort((a, b) => b[1] - a[1]).slice(0, 6)
  }, [players])

  if (!players || !shortlist) return <LoadingSpinner label="Loading…" />
  const analyzed = players.filter((p) => p.overall_score !== null).length
  const top = players.filter((p) => (p.overall_score ?? 0) >= 80).length
  const max = cities[0]?.[1] || 1

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Discover Emerging Talent</h1>
        <p className="text-sm text-slate-500">Find and analyze the next generation of cricket talent. Scores are a data view of model-derived metrics — not a selection recommendation.</p>
      </div>
      <div className="grid grid-cols-2 gap-4 xl:grid-cols-4">
        <StatCard label="Players" value={players.length} icon={<Users size={20} />} />
        <StatCard label="Analyzed" value={analyzed} icon={<ClipboardCheck size={20} />} accent="pitch" />
        <StatCard label="Scoring 80+" value={top} icon={<TrendingUp size={20} />} accent="purple" />
        <StatCard label="Shortlisted" value={shortlist.length} icon={<Star size={20} />} accent="amber" />
      </div>

      <div>
        <PlayerFilters onApply={load} />
        <PlayerTable players={players} onShortlistChange={refresh} />
      </div>

      <div>
        <h3 className="mb-3 text-lg font-semibold text-slate-900">Talent Map</h3>
        <div className="dark grid gap-4 rounded-2xl bg-navy-900 p-5 md:grid-cols-[1.4fr_1fr]">
          <div className="relative min-h-[220px] overflow-hidden rounded-xl border border-white/10 bg-navy-950/70 p-4">
            {cities.length === 0 ? <p className="text-sm text-slate-500">No location data yet.</p> : (
              <div className="flex h-full flex-wrap content-center items-center justify-center gap-5">
                {cities.map(([city, n]) => {
                  const d = 44 + (n / max) * 44
                  return (
                    <div key={city} className="flex flex-col items-center gap-1">
                      <span className="flex items-center justify-center rounded-full bg-brand-500/30 text-sm font-bold text-white ring-2 ring-brand-500" style={{ width: d, height: d }}>{n}</span>
                      <span className="text-xs text-slate-300">{city}</span>
                    </div>
                  )
                })}
              </div>
            )}
          </div>
          <div className="rounded-xl border border-white/10 bg-navy-950/70 p-4">
            <p className="mb-3 text-sm font-semibold text-white">Top Locations</p>
            <div className="space-y-3">
              {cities.map(([city, n]) => (
                <div key={city}>
                  <div className="mb-1 flex justify-between text-xs"><span className="text-white">{city}</span><span className="text-slate-400">{n} player{n > 1 ? 's' : ''}</span></div>
                  <div className="h-1.5 overflow-hidden rounded-full bg-white/10"><div className="h-full rounded-full bg-brand-500" style={{ width: `${(n / max) * 100}%` }} /></div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
