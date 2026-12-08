import { Link } from 'react-router-dom'
import { formatDate } from '../utils/formatters'
import ShortlistButton from './ShortlistButton'
import ScoreBadge from './ScoreBadge'
import Pill from './Pill'

const initials = (n = '') => n.split(' ').map((w) => w[0]).slice(0, 2).join('').toUpperCase()

export default function PlayerTable({ players, onShortlistChange }) {
  if (!players?.length) return <p className="py-10 text-center text-sm text-slate-500">No players match the current filters.</p>
  return (
    <>
      <div className="hidden overflow-x-auto rounded-2xl border border-slate-200 bg-white shadow-sm md:block">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-slate-200 bg-slate-50 text-xs text-slate-500">
            <tr>{['Player', 'Latest Shot', 'Overall Score', 'Footwork', 'Balance', 'Location', 'Last Analysis', 'Actions'].map((h) => <th key={h} className="px-4 py-3 font-semibold">{h}</th>)}</tr>
          </thead>
          <tbody>
            {players.map((p) => (
              <tr key={p.player_id} className="border-t border-slate-100 hover:bg-slate-50/70">
                <td className="px-4 py-3">
                  <div className="flex items-center gap-3">
                    <span className="flex h-9 w-9 items-center justify-center rounded-full bg-brand-50 text-xs font-bold text-brand-600">{initials(p.name)}</span>
                    <div>
                      <p className="font-semibold text-slate-900">{p.name}</p>
                      <p className="text-xs text-slate-500">Age {p.age ?? '—'} • {p.primary_role ?? '—'}</p>
                    </div>
                  </div>
                </td>
                <td className="px-4 py-3">{p.latest_shot ? <Pill>{p.latest_shot}</Pill> : <span className="text-slate-400">—</span>}</td>
                <td className="px-4 py-3"><ScoreBadge value={p.overall_score} /></td>
                <td className="px-4 py-3 text-slate-600">{p.footwork_score != null ? Math.round(p.footwork_score) : '—'}</td>
                <td className="px-4 py-3 text-slate-600">{p.balance_score != null ? Math.round(p.balance_score) : '—'}</td>
                <td className="px-4 py-3 text-slate-600">{p.city ?? '—'}</td>
                <td className="px-4 py-3 text-slate-500">{formatDate(p.last_analysis_at)}</td>
                <td className="px-4 py-3">
                  <div className="flex items-center gap-2">
                    <Link to={`/scout/players/${p.player_id}`} className="rounded-lg border border-brand-200 px-3 py-1.5 text-xs font-medium text-brand-600 hover:bg-brand-50">View Profile</Link>
                    <ShortlistButton player={p} onChange={onShortlistChange} />
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="space-y-3 md:hidden">
        {players.map((p) => (
          <div key={p.player_id} className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
            <div className="flex items-center justify-between">
              <div>
                <Link to={`/scout/players/${p.player_id}`} className="font-semibold text-slate-900">{p.name}</Link>
                <p className="text-xs text-slate-500">{p.city} • {p.primary_role}</p>
              </div>
              <ScoreBadge value={p.overall_score} />
            </div>
            <div className="mt-3 flex items-center justify-between">
              {p.latest_shot ? <Pill>{p.latest_shot}</Pill> : <span />}
              <ShortlistButton player={p} onChange={onShortlistChange} />
            </div>
          </div>
        ))}
      </div>
    </>
  )
}
