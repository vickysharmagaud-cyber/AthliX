import { useState } from 'react'
import { Search, SlidersHorizontal } from 'lucide-react'

export default function PlayerFilters({ onApply, initialName = '' }) {
  const [form, setForm] = useState({ name: initialName, city: '', min_score: '', max_score: '' })
  const [open, setOpen] = useState(false)
  const update = (k, v) => setForm((f) => ({ ...f, [k]: v }))
  const apply = () => onApply(Object.fromEntries(Object.entries(form).filter(([, v]) => v !== '')))
  const inputCls = 'w-full rounded-lg border border-slate-200 bg-white px-3 py-2.5 text-sm text-slate-800 placeholder:text-slate-400 focus:border-brand-500 focus:outline-none focus:ring-2 focus:ring-brand-500/20'

  return (
    <div className="mb-4 space-y-3">
      <div className="flex gap-3">
        <div className="relative flex-1">
          <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
          <input className={inputCls + ' pl-9'} placeholder="Search players by name..." value={form.name}
            onChange={(e) => update('name', e.target.value)} onKeyDown={(e) => e.key === 'Enter' && apply()} />
        </div>
        <button onClick={() => setOpen(!open)} className="flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 text-sm font-medium text-slate-700 hover:bg-slate-50">
          <SlidersHorizontal size={15} /> Filters
        </button>
        <button onClick={apply} className="rounded-lg bg-brand-500 px-5 text-sm font-semibold text-white hover:bg-brand-600">Search</button>
      </div>
      {open && (
        <div className="grid gap-3 rounded-xl border border-slate-200 bg-white p-4 sm:grid-cols-3">
          <div><label className="mb-1 block text-xs text-slate-500">City</label><input className={inputCls} value={form.city} onChange={(e) => update('city', e.target.value)} /></div>
          <div><label className="mb-1 block text-xs text-slate-500">Min score</label><input type="number" className={inputCls} value={form.min_score} onChange={(e) => update('min_score', e.target.value)} /></div>
          <div><label className="mb-1 block text-xs text-slate-500">Max score</label><input type="number" className={inputCls} value={form.max_score} onChange={(e) => update('max_score', e.target.value)} /></div>
        </div>
      )}
    </div>
  )
}
