import { useState } from 'react'
import { Link } from 'react-router-dom'
import { Menu, X } from 'lucide-react'
import Logo from './Logo'

const LINKS = [
  { href: '/#features', label: 'Features' },
  { href: '/#for-players', label: 'For Players' },
  { href: '/#for-scouts', label: 'For Scouts' },
  { href: '/#how-it-works', label: 'How it Works' },
  { href: '/#about', label: 'About' },
]

export default function MarketingNav() {
  const [open, setOpen] = useState(false)

  const outline =
    'rounded-lg border border-slate-600 px-5 py-2.5 text-sm font-semibold text-white transition hover:border-slate-400 hover:bg-white/5'

  const solid =
    'rounded-lg bg-brand-500 px-5 py-2.5 text-sm font-bold text-white shadow-md shadow-orange-900/20 transition hover:bg-brand-600'

  return (
    <header className="relative z-50 border-b border-white/10 bg-[#07101F]">

      <div className="mx-auto flex max-w-7xl items-center justify-between px-5 py-4 sm:px-8 lg:px-10">

        {/* Logo */}
        <Link
          to="/"
          className="shrink-0"
          onClick={() => setOpen(false)}
        >
          <Logo
            size="lg"
            theme="dark"
          />
        </Link>

        {/* Desktop Navigation */}
        <nav className="hidden items-center gap-8 lg:flex">

          <Link
            to="/"
            className="text-sm font-semibold text-white transition hover:text-orange-400"
          >
            Home
          </Link>

          {LINKS.map((link) => (
            <a
              key={link.label}
              href={link.href}
              className="text-sm font-medium text-slate-300 transition hover:text-white"
            >
              {link.label}
            </a>
          ))}

        </nav>

        {/* Desktop Buttons */}
        <div className="hidden items-center gap-3 lg:flex">

          <Link
            to="/login"
            className={outline}
          >
            Login
          </Link>

          <Link
            to="/register"
            className={solid}
          >
            Sign Up
          </Link>

        </div>

        {/* Mobile menu button */}
        <button
          type="button"
          aria-label="Toggle navigation"
          className="rounded-lg p-2 text-white hover:bg-white/10 lg:hidden"
          onClick={() => setOpen(!open)}
        >
          {open ? (
            <X size={24} />
          ) : (
            <Menu size={24} />
          )}
        </button>

      </div>

      {/* Mobile Menu */}
      {open && (
        <div className="border-t border-white/10 bg-[#07101F] px-5 py-5 lg:hidden">

          <nav className="flex flex-col gap-4">

            <Link
              to="/"
              onClick={() => setOpen(false)}
              className="text-sm font-semibold text-white"
            >
              Home
            </Link>

            {LINKS.map((link) => (
              <a
                key={link.label}
                href={link.href}
                onClick={() => setOpen(false)}
                className="text-sm font-medium text-slate-300 hover:text-white"
              >
                {link.label}
              </a>
            ))}

            <div className="mt-2 flex gap-3 border-t border-white/10 pt-4">

              <Link
                to="/login"
                onClick={() => setOpen(false)}
                className={outline}
              >
                Login
              </Link>

              <Link
                to="/register"
                onClick={() => setOpen(false)}
                className={solid}
              >
                Sign Up
              </Link>

            </div>

          </nav>

        </div>
      )}

    </header>
  )
}