import { Link } from 'react-router-dom'
import ScoreBadge from './ScoreBadge'

export default function PlayerCard({ player }) {
  return (
    <Link to={`/scout/players/${player.player_id}`} className="flex items-center justify-between rounded-2xl border border-slate-200 bg-white p-4 shadow-sm hover:border-brand-300">
      <div>
        <h4 className="font-semibold text-slate-900">{player.name}</h4>
        <p className="text-sm text-slate-500">{player.city} • {player.primary_role} • Age {player.age ?? '—'}</p>
      </div>
      <ScoreBadge value={player.overall_score} />
    </Link>
  )
}
