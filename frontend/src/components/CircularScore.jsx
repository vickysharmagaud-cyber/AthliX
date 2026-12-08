export default function CircularScore({ value = 0, max = 100, size = 130, label = 'Overall Score' }) {
  const r = (size - 14) / 2
  const c = 2 * Math.PI * r
  const pct = Math.max(0, Math.min(1, (value || 0) / max))
  const color = value >= 80 ? '#22C55E' : value >= 60 ? '#F2AB0D' : '#EF4444'
  return (
    <div className="relative flex flex-col items-center">
      <div className="relative" style={{ width: size, height: size }}>
        <svg width={size} height={size} className="-rotate-90">
          <circle cx={size / 2} cy={size / 2} r={r} stroke="rgba(148,163,184,0.25)" strokeWidth="10" fill="none" />
          <circle cx={size / 2} cy={size / 2} r={r} stroke={color} strokeWidth="10" fill="none" strokeLinecap="round"
            strokeDasharray={c} strokeDashoffset={c * (1 - pct)} style={{ transition: 'stroke-dashoffset .6s ease' }} />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className="text-3xl font-bold text-slate-900 dark:text-white">{value != null ? Math.round(value) : '—'}</span>
          <span className="text-[11px] text-slate-400">/ {max}</span>
        </div>
      </div>
      <p className="mt-2 text-sm font-medium text-slate-600 dark:text-slate-300">{label}</p>
    </div>
  )
}
