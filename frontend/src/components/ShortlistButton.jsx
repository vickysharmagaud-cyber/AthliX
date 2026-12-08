import { useState } from 'react'
import { Star } from 'lucide-react'
import { scoutService } from '../services/scoutService'

export default function ShortlistButton({ player, onChange }) {
  const [busy, setBusy] = useState(false)
  const [shortlisted, setShortlisted] = useState(player.is_shortlisted)
  const toggle = async () => {
    setBusy(true)
    try {
      if (!shortlisted) {
        await scoutService.addShortlist({ player_id: player.player_id, priority: 'MEDIUM' })
        setShortlisted(true)
      }
      onChange?.()
    } finally { setBusy(false) }
  }
  return (
    <button onClick={toggle} disabled={busy || shortlisted}
      className={`flex items-center gap-1 rounded-lg px-3 py-1.5 text-xs font-medium transition ${
        shortlisted ? 'bg-amber-50 text-amber-600' : 'bg-slate-100 text-slate-600 hover:bg-slate-200'}`}>
      <Star size={13} fill={shortlisted ? 'currentColor' : 'none'} />
      {shortlisted ? 'Shortlisted' : 'Shortlist'}
    </button>
  )
}
