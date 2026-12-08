import { CheckCircle2 } from 'lucide-react'
export default function StrengthCard({ items = [] }) {
  return (
    <div className="rounded-2xl border border-pitch-500/25 bg-pitch-50 p-4 dark:bg-pitch-500/[0.06]">
      <h3 className="mb-2 font-semibold text-pitch-600 dark:text-pitch-400">What went well</h3>
      <ul className="space-y-1.5">{items.map((s, i) => (
        <li key={i} className="flex items-start gap-2 text-sm text-slate-700 dark:text-slate-300"><CheckCircle2 size={16} className="mt-0.5 shrink-0 text-pitch-500" /> {s}</li>))}
      </ul>
    </div>
  )
}
