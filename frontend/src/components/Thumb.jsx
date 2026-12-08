import { Play } from 'lucide-react'

/** Illustrated thumbnail: mini batter on a sky/grass scene (no photography). */
export default function Thumb({ className = '', play = false }) {
  return (
    <div className={`relative shrink-0 overflow-hidden rounded-lg bg-gradient-to-b from-sky-300 via-sky-200 to-emerald-500 ${className}`}>
      <div className="absolute inset-x-0 bottom-0 h-1/3 bg-gradient-to-b from-emerald-500 to-emerald-700" />
      <svg viewBox="0 0 100 80" className="absolute inset-0 h-full w-full" preserveAspectRatio="xMidYMax meet">
        <circle cx="52" cy="14" r="6" fill="#1E3A8A" />
        <path d="M46 20 L60 20 L58 46 L48 46Z" fill="#2F6FE0" />
        <path d="M50 46 L46 72 M56 46 L62 70" stroke="#F8FAFC" strokeWidth="6" strokeLinecap="round" />
        <path d="M58 24 L74 12" stroke="#2F6FE0" strokeWidth="4" strokeLinecap="round" />
        <rect x="72" y="0" width="6" height="26" rx="3" fill="#E7C98A" transform="rotate(28 75 13)" />
      </svg>
      {play && <span className="absolute inset-0 flex items-center justify-center"><span className="flex h-9 w-9 items-center justify-center rounded-full bg-black/55 text-white"><Play size={16} fill="currentColor" /></span></span>}
    </div>
  )
}
