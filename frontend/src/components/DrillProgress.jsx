export default function DrillProgress({ playerDrills = [] }) {
  if (!playerDrills.length) return <p className="text-sm text-slate-500">No drills assigned yet.</p>
  return (
    <div className="space-y-3">
      {playerDrills.map((pd) => (
        <div key={pd.id} className="flex items-center justify-between rounded-xl border border-slate-200 bg-white p-3">
          <div><p className="text-sm font-medium text-slate-900">{pd.drill.name}</p><p className="text-xs text-slate-500">{pd.reason}</p></div>
          <span className={`rounded-full px-2 py-1 text-xs font-medium ${pd.status === 'COMPLETED' ? 'bg-pitch-50 text-pitch-600' : 'bg-amber-50 text-amber-600'}`}>{pd.progress}%</span>
        </div>
      ))}
    </div>
  )
}
