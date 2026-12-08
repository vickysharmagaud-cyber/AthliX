import { useEffect, useState } from 'react'
import api from '../../services/api'
import LoadingSpinner from '../../components/LoadingSpinner'

export default function Models() {
  const [models, setModels] = useState(null)
  useEffect(() => { api.get('/admin/models').then((r) => setModels(r.data)) }, [])
  if (!models) return <LoadingSpinner label="Loading models…" />
  return (
    <div>
      <h1 className="mb-4 text-2xl font-bold text-slate-900">Model Versions</h1>
      {models.length === 0 ? <p className="text-slate-500">No trained models registered yet. Train via ml/training/train_*.py.</p> : (
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {models.map((m) => (
            <div key={m.id} className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
              <div className="flex items-center justify-between"><h4 className="font-semibold text-slate-900">{m.model_name}</h4>{m.is_active && <span className="rounded-full bg-pitch-50 px-2 py-0.5 text-xs text-pitch-600">Active</span>}</div>
              <p className="text-sm text-slate-500">Version {m.version} • Schema {m.feature_schema_version}</p>
              {m.is_demo && <p className="mt-1 text-xs font-medium text-purple-600">Demo / bootstrap dataset</p>}
            </div>))}
        </div>
      )}
    </div>
  )
}
