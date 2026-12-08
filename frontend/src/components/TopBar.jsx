import { useState } from 'react'
import { Link } from 'react-router-dom'
import { Search, Bell, ChevronDown, LogOut, User } from 'lucide-react'
import { useAuth } from '../hooks/useAuth'
import Logo from './Logo'

const roleLabel = (r = '') => r.charAt(0) + r.slice(1).toLowerCase()

export default function TopBar({ homePath, searchPlaceholder, onSearch, profilePath }) {
  const { user, logout } = useAuth()
  const [q, setQ] = useState('')
  const [open, setOpen] = useState(false)

  return (
    <header className="dark sticky top-0 z-40 border-b border-white/10 bg-[#0B1020]">
      <div className="mx-auto flex max-w-[1500px] items-center gap-4 px-4 py-3">
        <Link to={homePath || '/'} className="shrink-0"><Logo size="md" /></Link>

        {searchPlaceholder ? (
          <form onSubmit={(e) => { e.preventDefault(); onSearch?.(q.trim()) }} className="relative mx-auto hidden w-full max-w-md sm:block">
            <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
            <input value={q} onChange={(e) => setQ(e.target.value)} placeholder={searchPlaceholder}
              className="w-full rounded-lg border border-white/10 bg-white/5 py-2 pl-9 pr-3 text-sm text-white placeholder:text-slate-500 focus:border-brand-400 focus:outline-none" />
          </form>
        ) : <div className="flex-1" />}

        <div className="ml-auto flex items-center gap-3">
          <button className="rounded-full p-2 text-slate-400 hover:bg-white/5 hover:text-white" title="No new notifications"><Bell size={18} /></button>
          <div className="relative">
            <button onClick={() => setOpen(!open)} className="flex items-center gap-2 rounded-lg px-1.5 py-1 hover:bg-white/5">
              <span className="flex h-8 w-8 items-center justify-center rounded-full bg-gradient-to-br from-[#8B5CF6] to-brand-500 text-sm font-bold text-white">{user?.name?.[0]?.toUpperCase() || '?'}</span>
              <span className="hidden text-left leading-tight sm:block">
                <span className="block text-sm font-medium text-white">{user?.name?.split(' ')[0]}</span>
                <span className="block text-[11px] text-slate-400">{roleLabel(user?.role)}</span>
              </span>
              <ChevronDown size={14} className="text-slate-400" />
            </button>
            {open && (
              <div className="absolute right-0 mt-2 w-44 overflow-hidden rounded-lg border border-slate-200 bg-white py-1 text-sm shadow-xl" onMouseLeave={() => setOpen(false)}>
                {profilePath && <Link to={profilePath} onClick={() => setOpen(false)} className="flex items-center gap-2 px-4 py-2 text-slate-700 hover:bg-slate-50"><User size={15} /> Profile</Link>}
                <button onClick={logout} className="flex w-full items-center gap-2 px-4 py-2 text-left text-cherry-600 hover:bg-slate-50"><LogOut size={15} /> Logout</button>
              </div>
            )}
          </div>
        </div>
      </div>
    </header>
  )
}
