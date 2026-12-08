import { useEffect, useState } from 'react'
import { scoutService } from '../../services/scoutService'
import ShortlistTable from '../../components/ShortlistTable'
import LoadingSpinner from '../../components/LoadingSpinner'

export default function Shortlist() {
  const [entries, setEntries] = useState(null)
  const load = () => scoutService.getShortlist().then(setEntries)
  useEffect(() => { load() }, [])
  return (
    <div>
      <h1 className="mb-4 text-2xl font-bold text-slate-900">My Shortlist</h1>
      {!entries ? <LoadingSpinner label="Loading shortlist…" /> : <ShortlistTable entries={entries} onChange={load} />}
    </div>
  )
}
