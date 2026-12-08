export default function Button({ children, variant = 'primary', className = '', ...props }) {
  const base = 'inline-flex items-center justify-center gap-2 rounded-lg px-4 py-2.5 text-sm font-semibold transition disabled:cursor-not-allowed disabled:opacity-50'
  const variants = {
    primary: 'bg-gradient-to-r from-brand-500 to-brand-600 text-white shadow-md shadow-brand-600/25 hover:from-brand-400 hover:to-brand-500',
    secondary: 'border border-brand-200 bg-white text-brand-600 hover:bg-brand-50 dark:border-white/10 dark:bg-white/10 dark:text-slate-200 dark:hover:bg-white/15',
    danger: 'bg-cherry-500 text-white hover:bg-cherry-600',
    ghost: 'text-slate-600 hover:bg-slate-100 dark:text-slate-400 dark:hover:bg-white/5',
  }
  return <button className={`${base} ${variants[variant]} ${className}`} {...props}>{children}</button>
}
