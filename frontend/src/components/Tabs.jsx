import { useState } from 'react'
export default function Tabs({ tabs }) {
  const [active, setActive] = useState(tabs[0]?.key)
  return (
    <div>
      <div className="mb-4 flex gap-1 overflow-x-auto border-b border-slate-200 dark:border-white/10">
        {tabs.map((t) => (
          <button key={t.key} onClick={() => setActive(t.key)}
            className={`shrink-0 border-b-2 px-4 py-2.5 text-sm font-medium transition ${
              active === t.key ? 'border-brand-500 text-brand-600 dark:text-brand-400' : 'border-transparent text-slate-500 hover:text-slate-800 dark:text-slate-400 dark:hover:text-white'}`}>
            {t.label}
          </button>
        ))}
      </div>
      {tabs.find((t) => t.key === active)?.content}
    </div>
  )
}
