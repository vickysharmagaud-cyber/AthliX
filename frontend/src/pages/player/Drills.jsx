import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { drillService } from '../../services/drillService'
import LoadingSpinner from '../../components/LoadingSpinner'
import DrillCard from '../../components/DrillCard'

export default function Drills() {
  const [drills, setDrills] = useState(null)
  const [params] = useSearchParams()
  const q = (params.get('q') || '').toLowerCase()
  const load = () => drillService.mine().then(setDrills)
  useEffect(() => { load() }, [])
  if (!drills) return <LoadingSpinner label="Loading drills…" />
  const shown = drills.filter((d) => !q || `${d.drill.name} ${d.drill.description}`.toLowerCase().includes(q))
  return (
    <div>
      <h1 className="mb-1 text-2xl font-bold text-slate-900">Recommended Drills</h1>
      {q && <p className="mb-3 text-sm text-slate-500">Showing results for “{q}”</p>}
      {shown.length === 0 ? <p className="mt-3 text-slate-500">{q ? 'No drills match your search.' : "No drills assigned yet — they're generated automatically from your analyses."}</p> : (
        <div className="mt-4 grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
          {shown.map((pd) => <DrillCard key={pd.id} drill={pd.drill} progress={pd.progress} onComplete={() => drillService.complete(pd.drill.id).then(load)} />)}
        </div>
      )}
    </div>
  )
}
