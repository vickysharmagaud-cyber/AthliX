export default function StatCard({ label, value, icon, accent = 'brand' }) {
  const ring = {
    brand: 'bg-brand-50 text-brand-600 dark:bg-brand-500/15 dark:text-brand-400',
    pitch: 'bg-pitch-50 text-pitch-600 dark:bg-pitch-500/15 dark:text-pitch-400',
    amber: 'bg-amber-50 text-amber-600 dark:bg-amber-500/15 dark:text-amber-400',
    cherry: 'bg-cherry-50 text-cherry-600 dark:bg-cherry-500/15 dark:text-cherry-400',
    purple: 'bg-orange-50 text-orange-600 dark:bg-orange-500/15 dark:text-orange-300',
  }[accent]
  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm dark:border-white/10 dark:bg-navy-900 dark:shadow-black/20">
      <div className="flex items-center gap-3">
        {icon && <div className={`flex h-11 w-11 shrink-0 items-center justify-center rounded-xl ${ring}`}>{icon}</div>}
        <div className="min-w-0">
          <p className="text-2xl font-bold leading-none text-slate-900 dark:text-white">{value}</p>
          <p className="mt-1 truncate text-xs text-slate-500 dark:text-slate-400">{label}</p>
        </div>
      </div>
    </div>
  )
}
