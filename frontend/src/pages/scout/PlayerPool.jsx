import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { scoutService } from '../../services/scoutService'
import PlayerFilters from '../../components/PlayerFilters'
import PlayerTable from '../../components/PlayerTable'
import LoadingSpinner from '../../components/LoadingSpinner'

export default function PlayerPool() {
  const [params] = useSearchParams()
  const nameParam = params.get('name') || ''
  const [players, setPlayers] = useState(null)
  const [filters, setFilters] = useState({})
  const load = (f) => scoutService.playerPool(f).then(setPlayers)
  useEffect(() => { const f = nameParam ? { name: nameParam } : {}; setFilters(f); load(f) }, [nameParam])
  return (
    <div>
      <h1 className="mb-4 text-2xl font-bold text-slate-900">Player Pool</h1>
      <PlayerFilters onApply={(f) => { setFilters(f); load(f) }} initialName={nameParam} />
      {!players ? <LoadingSpinner label="Loading players…" /> : <PlayerTable players={players} onShortlistChange={() => load(filters)} />}
    </div>
  )
}
