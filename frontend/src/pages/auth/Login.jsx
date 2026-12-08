import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import {
  Mail,
  Phone,
  Lock,
  ArrowRight,
  BarChart3,
  Users,
  Trophy,
  ShieldCheck,
} from 'lucide-react'

import { useAuth } from '../../hooks/useAuth'
import { apiErrorMessage } from '../../services/api'
import ErrorMessage from '../../components/ErrorMessage'
import Button from '../../components/Button'
import Logo from '../../components/Logo'

export default function Login() {
  const { login } = useAuth()
  const navigate = useNavigate()

  const [mode, setMode] = useState('email') // 'email' | 'phone'
  const [form, setForm] = useState({
    identifier: '',
    password: '',
  })

  const [remember, setRemember] = useState(false)
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(false)

  const submit = async (e) => {
    e.preventDefault()

    setLoading(true)
    setError(null)

    try {
      const user = await login(form)

      const dest =
        {
          PLAYER: '/player/dashboard',
          SCOUT: '/scout/dashboard',
          ADMIN: '/admin/dashboard',
        }[user.role] || '/'

      navigate(dest)
    } catch (e) {
      setError(
        apiErrorMessage(
          e,
          'Invalid email or password.'
        )
      )
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="relative min-h-screen overflow-hidden bg-slate-950">

      {/* =====================================================
          NATURAL CRICKET BACKGROUND
      ====================================================== */}

      <div
        className="absolute inset-0 bg-cover bg-center"
        style={{
          backgroundImage:
            "url('/images/login-illustration.png')",
        }}
      />

      {/* Natural darkening */}
      <div className="absolute inset-0 bg-black/20" />

      {/* Left readability */}
      <div className="absolute inset-0 bg-gradient-to-r from-black/80 via-black/35 to-transparent" />

      {/* Bottom cinematic vignette */}
      <div className="absolute inset-0 bg-gradient-to-t from-black/75 via-transparent to-black/10" />

      {/* Subtle warm tint to match Register */}
      <div className="absolute inset-0 bg-gradient-to-br from-orange-950/15 via-transparent to-amber-950/10" />


      {/* =====================================================
          NAVBAR
      ====================================================== */}

      <header className="relative z-30 mx-auto flex h-[86px] max-w-[1500px] items-center justify-between border-b border-white/15 px-6 lg:px-10">

        {/* Logo */}
        <Link
          to="/"
          className="shrink-0"
        >
          <Logo theme="dark" />
        </Link>


        {/* Navigation */}
        <nav className="hidden items-center gap-8 lg:flex">

          <Link
            to="/"
            className="text-sm font-medium text-white/90 transition hover:text-orange-400"
          >
            Home
          </Link>

          <Link
            to="/features"
            className="text-sm font-medium text-white/90 transition hover:text-orange-400"
          >
            Features
          </Link>

          <Link
            to="/how-it-works"
            className="text-sm font-medium text-white/90 transition hover:text-orange-400"
          >
            How it Works
          </Link>

          <Link
            to="/scouts"
            className="text-sm font-medium text-white/90 transition hover:text-orange-400"
          >
            For Scouts
          </Link>

          <Link
            to="/players"
            className="text-sm font-medium text-white/90 transition hover:text-orange-400"
          >
            For Players
          </Link>

        </nav>


        {/* Sign Up */}
        <Link
          to="/register"
          className="
            rounded-full
            border
            border-orange-400/70
            bg-black/20
            px-6
            py-2.5
            text-sm
            font-semibold
            text-white
            backdrop-blur-md
            transition-all
            hover:border-orange-400
            hover:bg-orange-500
            hover:text-white
          "
        >
          Sign Up
        </Link>

      </header>


      {/* =====================================================
          MAIN
      ====================================================== */}

      <main className="relative z-20 mx-auto grid min-h-[calc(100vh-86px)] max-w-[1500px] items-center gap-10 px-6 py-10 lg:grid-cols-[1fr_500px] lg:px-10 lg:py-12">


        {/* =================================================
            LEFT HERO
        ================================================== */}

        <section className="max-w-2xl">

          {/* Badge */}
          <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-orange-400/30 bg-orange-500/10 px-4 py-2 backdrop-blur-md">

            <span className="text-orange-400">
              ✦
            </span>

            <span className="text-sm font-medium text-white">
              AI Powered Cricket Talent Assessment
            </span>

          </div>


          {/* Heading */}
          <h1 className="max-w-2xl text-5xl font-black leading-[0.98] tracking-tight text-white sm:text-6xl lg:text-[64px]">

            Measure the

            <br />

            game like a

            <br />

            <span className="text-orange-400">
              scout, coach
            </span>

            <br />

            and{' '}

            <span className="text-orange-400">
              analyst
            </span>

            <br />

            combined.

          </h1>


          {/* Description */}
          <p className="mt-7 max-w-xl text-base leading-7 text-slate-100 sm:text-lg">

            Upload a batting clip and get pose-tracked
            footwork, balance and shot analysis in minutes —
            built for players, scouts and academies.

          </p>


          {/* =================================================
              FEATURE CARDS
          ================================================== */}

          <div className="mt-9 grid max-w-2xl grid-cols-3 gap-3">


            {/* AI Analysis */}
            <div className="rounded-2xl border border-white/15 bg-black/30 p-4 backdrop-blur-md transition hover:border-orange-400/40">

              <div className="mb-4 flex h-10 w-10 items-center justify-center rounded-full bg-orange-500/20 text-orange-400">

                <BarChart3 size={21} />

              </div>

              <h3 className="text-sm font-bold text-white">
                AI Analysis
              </h3>

              <p className="mt-1 text-xs leading-5 text-slate-200">
                Pose tracking & shot classification
              </p>

            </div>


            {/* Player Insights */}
            <div className="rounded-2xl border border-white/15 bg-black/30 p-4 backdrop-blur-md transition hover:border-orange-400/40">

              <div className="mb-4 flex h-10 w-10 items-center justify-center rounded-full bg-orange-500/20 text-orange-400">

                <Users size={21} />

              </div>

              <h3 className="text-sm font-bold text-white">
                Player Insights
              </h3>

              <p className="mt-1 text-xs leading-5 text-slate-200">
                Detailed feedback and drills
              </p>

            </div>


            {/* Talent Discovery */}
            <div className="rounded-2xl border border-white/15 bg-black/30 p-4 backdrop-blur-md transition hover:border-orange-400/40">

              <div className="mb-4 flex h-10 w-10 items-center justify-center rounded-full bg-orange-500/20 text-orange-400">

                <Trophy size={21} />

              </div>

              <h3 className="text-sm font-bold text-white">
                Talent Discovery
              </h3>

              <p className="mt-1 text-xs leading-5 text-slate-200">
                Help scouts find hidden talent
              </p>

            </div>

          </div>


          {/* =================================================
              TECHNOLOGY STATS
          ================================================== */}

          <div className="mt-8 flex max-w-2xl overflow-hidden rounded-2xl border border-white/15 bg-black/35 backdrop-blur-md">

            <div className="flex-1 px-4 py-4 text-center">

              <p className="text-2xl font-black text-white">
                10+
              </p>

              <p className="mt-1 text-[10px] uppercase tracking-wider text-slate-300">
                Tracked Metrics
              </p>

            </div>


            <div className="my-3 w-px bg-white/15" />


            <div className="flex-1 px-4 py-4 text-center">

              <p className="text-lg font-black text-white">
                MediaPipe
              </p>

              <p className="mt-1 text-[10px] uppercase tracking-wider text-slate-300">
                Pose Estimation
              </p>

            </div>


            <div className="my-3 w-px bg-white/15" />


            <div className="flex-1 px-4 py-4 text-center">

              <p className="text-lg font-black text-white">
                XGBoost
              </p>

              <p className="mt-1 text-[10px] uppercase tracking-wider text-slate-300">
                Shot Classification
              </p>

            </div>

          </div>

        </section>


        {/* =================================================
            GLASSMORPHISM LOGIN CARD
        ================================================== */}

        <section className="w-full">

          <div
            className="
              mx-auto
              w-full
              max-w-[500px]

              rounded-[30px]

              border
              border-white/40

              bg-white/70

              p-7
              sm:p-9
              lg:p-10

              backdrop-blur-2xl

              shadow-[0_30px_100px_rgba(0,0,0,0.45)]

              ring-1
              ring-white/10

              transition-all
              duration-300

              hover:border-orange-300/40
            "
          >

            {/* =================================================
                HEADER
            ================================================== */}

            <div className="mb-7 text-center">

              {/* Security icon */}
              <div className="mx-auto mb-4 flex h-12 w-12 items-center justify-center rounded-2xl border border-orange-200/70 bg-orange-50/75 text-orange-500 shadow-lg shadow-orange-500/10">

                <ShieldCheck size={23} />

              </div>


              {/* Heading */}
              <h2 className="text-3xl font-black tracking-tight text-slate-950">

                Welcome{' '}

                <span className="text-orange-400">
                  Back
                </span>

              </h2>


              <p className="mt-2 text-sm text-slate-500">
                Sign in to your AthliX account
              </p>

            </div>


            {/* =================================================
                FORM
            ================================================== */}

            <form
              onSubmit={submit}
              className="space-y-4"
            >


              {/* =================================================
                  EMAIL / MOBILE NUMBER
              ================================================== */}

              <div>

                <div className="mb-2 flex items-center justify-between">
                  <label
                    htmlFor="login-identifier"
                    className="block text-sm font-semibold text-slate-700"
                  >
                    {mode === 'phone' ? 'Mobile Number' : 'Email'}
                  </label>

                  <div className="flex overflow-hidden rounded-full border border-slate-300/70 bg-white/50 text-[11px] font-semibold">
                    <button
                      type="button"
                      onClick={() => setMode('email')}
                      className={`px-3 py-1 transition ${mode === 'email' ? 'bg-orange-500 text-white' : 'text-slate-500 hover:text-slate-700'}`}
                    >
                      Email
                    </button>
                    <button
                      type="button"
                      onClick={() => setMode('phone')}
                      className={`px-3 py-1 transition ${mode === 'phone' ? 'bg-orange-500 text-white' : 'text-slate-500 hover:text-slate-700'}`}
                    >
                      Mobile
                    </button>
                  </div>
                </div>

                <div className="relative">

                  {mode === 'phone' ? (
                    <Phone
                      size={18}
                      className="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2 text-slate-400"
                    />
                  ) : (
                    <Mail
                      size={18}
                      className="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2 text-slate-400"
                    />
                  )}

                  <input
                    id="login-identifier"
                    type={mode === 'phone' ? 'tel' : 'email'}
                    required
                    autoComplete={mode === 'phone' ? 'tel' : 'email'}
                    placeholder={mode === 'phone' ? '9876543210' : 'player@athlix.demo'}
                    value={form.identifier}
                    onChange={(e) =>
                      setForm({
                        ...form,
                        identifier: e.target.value,
                      })
                    }
                    className="
                      h-12
                      w-full
                      rounded-xl

                      border
                      border-white/20

                      bg-white/10

                      pl-11
                      pr-4

                      text-sm
                      text-slate-900

                      outline-none

                      placeholder:text-slate-400

                      backdrop-blur-md

                      transition

                      hover:border-orange-300/30

                      focus:border-orange-400

                      focus:bg-white/15

                      focus:ring-4
                      focus:ring-orange-500/15
                    "
                  />

                </div>

              </div>


              {/* =================================================
                  PASSWORD
              ================================================== */}

              <div>

                <label
                  htmlFor="login-password"
                  className="mb-2 block text-sm font-semibold text-slate-700"
                >
                  Password
                </label>

                <div className="relative">

                  <Lock
                    size={18}
                    className="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2 text-white/50"
                  />

                  <input
                    id="login-password"
                    type="password"
                    required
                    autoComplete="current-password"
                    placeholder="Enter your password"
                    value={form.password}
                    onChange={(e) =>
                      setForm({
                        ...form,
                        password: e.target.value,
                      })
                    }
                    className="
                      h-12
                      w-full
                      rounded-xl

                      border
                      border-white/20

                      bg-white/10

                      pl-11
                      pr-4

                      text-sm
                      text-slate-900

                      outline-none

                      placeholder:text-slate-400

                      backdrop-blur-md

                      transition

                      hover:border-orange-300/30

                      focus:border-orange-400

                      focus:bg-white/15

                      focus:ring-4
                      focus:ring-orange-500/15
                    "
                  />

                </div>

              </div>


              {/* =================================================
                  REMEMBER / FORGOT
              ================================================== */}

              <div className="flex items-center justify-between pt-1">

                <label className="flex cursor-pointer items-center gap-2 text-sm text-slate-600">

                  <input
                    type="checkbox"
                    checked={remember}
                    onChange={(e) =>
                      setRemember(e.target.checked)
                    }
                    className="
                      h-4
                      w-4
                      rounded
                      border-white/30
                      bg-white/10
                      accent-orange-500
                    "
                  />

                  Remember me

                </label>


                <span
                  title="Password reset is not available yet"
                  className="cursor-not-allowed text-sm font-semibold text-orange-500"
                >
                  Forgot password?
                </span>

              </div>


              {/* =================================================
                  ERROR
              ================================================== */}

              <ErrorMessage message={error} />


              {/* =================================================
                  LOGIN BUTTON
              ================================================== */}

              <Button
                type="submit"
                disabled={loading}
                className="
                  !h-12
                  w-full
                  !rounded-xl

                  !bg-orange-500

                  text-sm
                  font-bold
                  text-white

                  shadow-lg
                  shadow-orange-500/25

                  transition-all
                  duration-200

                  hover:-translate-y-0.5
                  hover:!bg-orange-600
                  hover:shadow-orange-500/35

                  disabled:opacity-50
                "
              >

                {loading ? (

                  <span className="flex items-center justify-center gap-2">

                    <span className="h-4 w-4 animate-spin rounded-full border-2 border-white/30 border-t-white" />

                    Signing in…

                  </span>

                ) : (

                  <span className="flex items-center justify-center gap-2">

                    Sign In

                    <ArrowRight size={17} />

                  </span>

                )}

              </Button>

            </form>


            {/* =================================================
                DIVIDER
            ================================================== */}

            <div className="my-6 flex items-center gap-3">

              <div className="h-px flex-1 bg-white/15" />

              <span className="text-[10px] font-semibold uppercase tracking-wider text-white/45">
                Or continue with
              </span>

              <div className="h-px flex-1 bg-slate-300/70" />

            </div>


            {/* =================================================
                SOCIAL BUTTONS
            ================================================== */}

            <div className="grid grid-cols-2 gap-3">

              {/* Google */}
              <button
                type="button"
                className="
                  flex
                  h-11
                  items-center
                  justify-center
                  gap-2

                  rounded-xl

                  border
                  borderslate-300/70

                  bg-white/55

                  text-sm
                  font-semibold
                  text-slate-700

                  backdrop-blur-md

                  transition

                  hover:border-orange-300
                  hover:bg-white/75
                "
              >

                <span className="font-bold text-red-500">
                  G
                </span>

                Google

              </button>


              {/* GitHub */}
              <button
                type="button"
                className="
                  flex
                  h-11
                  items-center
                  justify-center
                  gap-2

                  rounded-xl

                  border
                  border-slate-300/70

                  bg-white/55

                  text-sm
                  font-semibold
                  text-slate-700

                  backdrop-blur-md

                  transition

                  hover:border-orange-300
                  hover:bg-white/75
                "
              >

                <span className="font-bold text-slate-900">
                  Git
                </span>

                GitHub

              </button>

            </div>


            {/* =================================================
                REGISTER
            ================================================== */}

            <p className="mt-6 text-center text-sm text-white/60">

              Don't have an account?{' '}

              <Link
                to="/register"
                className="font-bold text-orange-500 transition hover:text-orange-600 hover:underline"
              >
                Register
              </Link>

            </p>


            {/* =================================================
                SECURITY
            ================================================== */}

            <div className="mt-6 flex items-center justify-center gap-2 text-[11px] text-white/35">

              <Lock size={12} />

              Secure account authentication

            </div>

          </div>

        </section>

      </main>

    </div>
  )
}