import { NavLink, Outlet } from 'react-router-dom'
import TopBar from './TopBar'

export default function AppShell({ items, homePath, searchPlaceholder, onSearch, profilePath }) {
  const link = ({ isActive }) => `flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition ${isActive ? 'bg-brand-50 text-brand-600 ring-1 ring-brand-100' : 'text-slate-600 hover:bg-orange-50/60 hover:text-slate-900'}`
  return (
    <div className="min-h-screen bg-[#FAFAF9]">
      <TopBar homePath={homePath} searchPlaceholder={searchPlaceholder} onSearch={onSearch} profilePath={profilePath} />
      <nav className="scrollbar-none flex gap-1 overflow-x-auto border-b border-slate-200/80 bg-white/95 px-3 py-2 lg:hidden">
        {items.map((i) => <NavLink key={i.to} to={i.to} end={i.end} className={(s) => link(s) + ' shrink-0 !py-1.5'}>{i.icon} {i.label}</NavLink>)}
      </nav>
      <div className="mx-auto flex max-w-[1500px]">
        <aside className="hidden w-60 shrink-0 border-r border-slate-200/80 bg-white lg:block" style={{ minHeight: 'calc(100vh - 61px)' }}>
          <nav className="sticky top-[61px] flex flex-col gap-1 p-4">
            {items.map((i) => <NavLink key={i.to} to={i.to} end={i.end} className={link}>{i.icon} {i.label}</NavLink>)}
          </nav>
        </aside>
        <main className="min-w-0 flex-1 p-4 md:p-6"><Outlet /></main>
      </div>
    </div>
  )
}
