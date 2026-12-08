const TONES = {
  'Cover Drive': 'bg-brand-50 text-brand-600 dark:bg-brand-500/15 dark:text-brand-400',
  'Straight Drive': 'bg-purple-50 text-purple-600 dark:bg-purple-500/15 dark:text-purple-300',
  'Defensive Shot': 'bg-pitch-50 text-pitch-600 dark:bg-pitch-500/15 dark:text-pitch-400',
  'Pull Shot': 'bg-cherry-50 text-cherry-600 dark:bg-cherry-500/15 dark:text-cherry-400',
  'Cut Shot': 'bg-amber-50 text-amber-600 dark:bg-amber-500/15 dark:text-amber-400',
  'Hook Shot': 'bg-slate-100 text-slate-600 dark:bg-white/10 dark:text-slate-300',
  success: 'bg-pitch-50 text-pitch-600 dark:bg-pitch-500/15 dark:text-pitch-400',
}
export default function Pill({ children, tone }) {
  const cls = TONES[tone ?? children] || 'bg-slate-100 text-slate-600 dark:bg-white/10 dark:text-slate-300'
  return <span className={`inline-block whitespace-nowrap rounded-md px-2.5 py-1 text-xs font-medium ${cls}`}>{children}</span>
}
