import { AlertTriangle } from 'lucide-react'
export default function WeaknessCard({ items = [] }) {
  return (
    <div className="rounded-2xl border border-amber-500/25 bg-amber-50 p-4 dark:bg-amber-500/[0.06]">
      <h3 className="mb-2 font-semibold text-amber-600 dark:text-amber-400">Areas to improve</h3>
      <ul className="space-y-1.5">{items.map((s, i) => (
        <li key={i} className="flex items-start gap-2 text-sm text-slate-700 dark:text-slate-300"><AlertTriangle size={16} className="mt-0.5 shrink-0 text-amber-500" /> {s}</li>))}
      </ul>
    </div>
  )
}
