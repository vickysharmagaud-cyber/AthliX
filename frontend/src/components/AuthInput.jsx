import { useState } from 'react'
import { Eye, EyeOff } from 'lucide-react'

export default function AuthInput({ icon: Icon, type = 'text', ...props }) {
  const [show, setShow] = useState(false)
  const isPw = type === 'password'
  return (
    <div className="relative">
      <Icon size={17} className="pointer-events-none absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-500" />
      <input
        type={isPw && show ? 'text' : type}
        className="w-full rounded-lg border border-slate-200 bg-slate-100/70 py-3 pl-10 pr-10 text-sm text-slate-800 placeholder:text-slate-400 focus:border-brand-500 focus:bg-white focus:outline-none focus:ring-2 focus:ring-brand-500/20"
        {...props}
      />
      {isPw && (
        <button type="button" onClick={() => setShow(!show)} className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600">
          {show ? <EyeOff size={17} /> : <Eye size={17} />}
        </button>
      )}
    </div>
  )
}
