import { useState } from 'react'
import { Link } from 'react-router-dom'
import { Trash2 } from 'lucide-react'
import { scoutService } from '../services/scoutService'
import { formatDate } from '../utils/formatters'

const PRIORITIES = ['LOW', 'MEDIUM', 'HIGH']

export default function ShortlistTable({ entries, onChange }) {
  const [notesDraft, setNotesDraft] = useState({})
  const updatePriority = async (id, priority) => { await scoutService.updateShortlist(id, { priority }); onChange?.() }
  const saveNotes = async (id) => { await scoutService.updateShortlist(id, { notes: notesDraft[id] }); onChange?.() }
  const remove = async (id) => { await scoutService.removeShortlist(id); onChange?.() }

  if (!entries?.length) return <p className="py-10 text-center text-sm text-slate-500">Your shortlist is empty.</p>
  return (
    <div className="space-y-3">
      {entries.map((e) => (
        <div key={e.id} className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <Link to={`/scout/players/${e.player_id}`} className="font-semibold text-brand-600 hover:underline">{e.player_name}</Link>
            <div className="flex items-center gap-2">
              <select value={e.priority} onChange={(ev) => updatePriority(e.id, ev.target.value)}
                className="rounded-lg border border-slate-200 bg-white px-2 py-1 text-xs text-slate-700">
                {PRIORITIES.map((p) => <option key={p} value={p}>{p.charAt(0) + p.slice(1).toLowerCase()} priority</option>)}
              </select>
              <button onClick={() => remove(e.id)} className="text-slate-400 hover:text-cherry-500"><Trash2 size={16} /></button>
            </div>
          </div>
          <p className="mt-1 text-xs text-slate-400">Added {formatDate(e.created_at)}</p>
          <textarea className="mt-2 w-full rounded-lg border border-slate-200 px-3 py-2 text-sm text-slate-800 placeholder:text-slate-400"
            placeholder="Scout notes…" defaultValue={e.notes || ''}
            onChange={(ev) => setNotesDraft((d) => ({ ...d, [e.id]: ev.target.value }))} onBlur={() => saveNotes(e.id)} />
        </div>
      ))}
    </div>
  )
}
