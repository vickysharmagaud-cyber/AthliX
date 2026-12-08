import { Clock } from 'lucide-react'
import Button from './Button'
import Thumb from './Thumb'

const cap = (s) => (s ? s.charAt(0) + s.slice(1).toLowerCase() : s)

export default function DrillCard({ drill, progress, onComplete }) {
  return (
    <div className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm dark:border-white/10 dark:bg-navy-900">
      <Thumb play className="h-32 w-full rounded-none" />
      <div className="p-4">
        <h4 className="font-semibold text-slate-900 dark:text-white">{drill.name}</h4>
        <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">{drill.description}</p>
        <p className="mt-2 flex items-center gap-1 text-xs text-slate-400">
          <Clock size={12} /> {drill.duration_minutes} min • {cap(drill.difficulty)}
        </p>
        {progress !== undefined && (
          <div className="mt-3 h-1.5 overflow-hidden rounded-full bg-slate-100 dark:bg-white/10">
            <div className="h-full rounded-full bg-brand-500" style={{ width: `${progress}%` }} />
          </div>
        )}
        {onComplete && <Button variant="secondary" className="mt-3 w-full" onClick={onComplete}>Mark Complete</Button>}
      </div>
    </div>
  )
}
