function FloodLight({ className = '' }) {
  return (
    <svg viewBox="0 0 60 90" className={`pointer-events-none absolute ${className}`}>
      {[0, 1, 2].map((r) => [0, 1, 2, 3].map((c) => (
        <circle key={`${r}${c}`} cx={10 + c * 13} cy={10 + r * 13} r="4.5" fill="#EAF2FF" opacity="0.95" />
      )))}
      <line x1="30" y1="46" x2="30" y2="90" stroke="#2A4FA8" strokeWidth="3" />
    </svg>
  )
}

/** Deep-blue stadium-at-night backdrop with floodlight glow. */
export default function StadiumBackdrop({ children, className = '', lights = false }) {
  return (
    <div className={`dark relative overflow-hidden bg-navy-950 ${className}`}>
      <div className="pointer-events-none absolute inset-0"
        style={{ background: 'radial-gradient(50% 45% at 80% 8%, rgba(34,119,245,0.42), transparent 70%), radial-gradient(40% 40% at 8% 12%, rgba(76,141,255,0.22), transparent 70%), radial-gradient(70% 45% at 50% 105%, rgba(22,96,219,0.28), transparent 70%)' }} />
      {lights && <><FloodLight className="right-6 top-4 hidden h-28 w-20 lg:block" /><FloodLight className="left-4 bottom-32 hidden h-28 w-20 lg:block opacity-70" /></>}
      <div className="relative">{children}</div>
    </div>
  )
}
