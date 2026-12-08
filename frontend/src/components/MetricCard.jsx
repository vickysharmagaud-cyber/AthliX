export default function MetricCard({ title, value, icon }) {
  return (
    <div className="flex items-center gap-3 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm dark:border-white/10 dark:bg-navy-900">
      {icon && <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-brand-50 text-brand-600 dark:bg-brand-500/15 dark:text-brand-400">{icon}</div>}
      <div className="min-w-0">
        <p className="truncate text-xs text-slate-500 dark:text-slate-400">{title}</p>
        <p className="text-xl font-semibold text-slate-900 dark:text-white">{value}</p>
      </div>
    </div>
  )
}
