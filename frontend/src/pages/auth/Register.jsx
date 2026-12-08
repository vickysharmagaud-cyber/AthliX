import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import {
  User,
  Mail,
  Phone,
  Lock,
  Users,
  UserRound,
  ArrowRight,
  Sparkles,
} from 'lucide-react'

import { useAuth } from '../../hooks/useAuth'
import {
  isValidEmail,
  isStrongEnoughPassword,
} from '../../utils/validators'

import { apiErrorMessage } from '../../services/api'
import ErrorMessage from '../../components/ErrorMessage'
import Button from '../../components/Button'
import Logo from '../../components/Logo'

const isValidPhone = (v) => /^\+?[0-9]{7,15}$/.test(v)

export default function Register() {
  const { register, login } = useAuth()
  const navigate = useNavigate()

  const [mode, setMode] = useState('email') // 'email' | 'phone'
  const [form, setForm] = useState({
    name: '',
    identifier: '',
    password: '',
    role: 'PLAYER',
  })

  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(false)

  const submit = async (e) => {
    e.preventDefault()

    if (mode === 'email' && !isValidEmail(form.identifier)) {
      return setError('Please enter a valid email address.')
    }
    if (mode === 'phone' && !isValidPhone(form.identifier)) {
      return setError('Please enter a valid mobile number.')
    }

    if (!isStrongEnoughPassword(form.password)) {
      return setError('Password must be at least 8 characters.')
    }

    setLoading(true)
    setError(null)

    try {
      await register({
        name: form.name,
        password: form.password,
        role: form.role,
        email: mode === 'email' ? form.identifier : undefined,
        phone: mode === 'phone' ? form.identifier : undefined,
      })

      const user = await login({
        identifier: form.identifier,
        password: form.password,
      })

      const dest =
        {
          PLAYER: '/player/dashboard',
          SCOUT: '/scout/dashboard',
        }[user.role] || '/'

      navigate(dest)
    } catch (e) {
      setError(
        apiErrorMessage(
          e,
          'Could not create account.'
        )
      )
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="relative min-h-screen overflow-hidden bg-slate-950">

      {/* =====================================================
          BACKGROUND IMAGE
      ====================================================== */}

      <div
        className="absolute inset-0 bg-cover bg-center"
        style={{
          backgroundImage:
            "url('/images/register-illustration.png')",
        }}
      />

      {/* Natural image overlay */}
      <div className="absolute inset-0 bg-black/15" />

      {/* Left side readability */}
      <div className="absolute inset-0 bg-gradient-to-r from-black/70 via-black/20 to-transparent" />

      {/* Bottom cinematic vignette */}
      <div className="absolute inset-0 bg-gradient-to-t from-black/55 via-transparent to-transparent" />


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
            className="text-sm font-medium text-white/90 transition hover:text-white"
          >
            Home
          </Link>

          <Link
            to="/features"
            className="text-sm font-medium text-white/90 transition hover:text-white"
          >
            Features
          </Link>

          <Link
            to="/how-it-works"
            className="text-sm font-medium text-white/90 transition hover:text-white"
          >
            How it Works
          </Link>

          <Link
            to="/scouts"
            className="text-sm font-medium text-white/90 transition hover:text-white"
          >
            For Scouts
          </Link>

          <Link
            to="/players"
            className="text-sm font-medium text-white/90 transition hover:text-white"
          >
            For Players
          </Link>

        </nav>


        {/* Sign In */}
        <Link
          to="/login"
          className="
            rounded-full
            border border-white/50
            bg-white/5
            px-6 py-2.5
            text-sm font-semibold
            text-white
            backdrop-blur-md
            transition
            hover:bg-white
            hover:text-orange-500
          "
        >
          Sign In
        </Link>

      </header>


      {/* =====================================================
          MAIN CONTENT
      ====================================================== */}

      <main
        className="
          relative z-20
          mx-auto grid
          min-h-[calc(100vh-86px)]
          max-w-[1500px]
          items-center
          gap-10
          px-6 py-10
          lg:grid-cols-[1fr_500px]
          lg:px-10
          lg:py-12
        "
      >

        {/* =================================================
            LEFT HERO
        ================================================== */}

        <section className="max-w-2xl">

          {/* Badge */}
          <div
            className="
              mb-6 inline-flex
              items-center gap-2
              rounded-full
              border border-orange-400/40
              bg-orange-500/10
              px-4 py-2
              shadow-lg
              backdrop-blur-md
            "
          >

            <Sparkles
              size={15}
              className="text-orange-400"
            />

            <span className="text-sm font-medium text-white">
              AI Powered Cricket Talent Assessment
            </span>

          </div>


          {/* Main Heading */}
          <h1
            className="
              max-w-2xl
              text-5xl
              font-black
              leading-[0.98]
              tracking-tight
              text-white
              sm:text-6xl
              lg:text-[64px]
            "
          >

            Join as a

            <br />

            <span className="text-orange-400">
              player
            </span>

            {' '}or a

            <br />

            <span className="text-orange-400">
              scout
            </span>

            , and start with

            <br />

            your first

            <br />

            analysis.

          </h1>


          {/* Description */}
          <p
            className="
              mt-7
              max-w-xl
              text-base
              leading-7
              text-slate-100
              sm:text-lg
            "
          >
            Players get a full biomechanical breakdown
            of every innings. Scouts get a searchable,
            ranked pool of tracked talent.
          </p>


          {/* =================================================
              PLAYER / SCOUT INFO CARDS
          ================================================== */}

          <div className="mt-9 grid max-w-xl grid-cols-2 gap-3">

            {/* Player */}
            <div
              className="
                rounded-2xl
                border border-white/20
                bg-black/25
                p-5
                shadow-lg
                backdrop-blur-md
                transition
                hover:-translate-y-1
                hover:bg-black/35
              "
            >

              <div
                className="
                  mb-4 flex h-11 w-11
                  items-center justify-center
                  rounded-full
                  border border-orange-400/20
                  bg-orange-500/20
                  text-orange-400
                  backdrop-blur-md
                "
              >
                <UserRound size={22} />
              </div>

              <h3 className="text-lg font-bold text-white">
                Players
              </h3>

              <p className="mt-2 text-sm leading-6 text-slate-200">
                Track progress, get feedback and
                showcase your talent.
              </p>

              <div
                className="
                  mt-5 flex h-8 w-8
                  items-center justify-center
                  rounded-full
                  border border-orange-400/50
                  text-orange-400
                "
              >
                →
              </div>

            </div>


            {/* Scout */}
            <div
              className="
                rounded-2xl
                border border-white/20
                bg-black/25
                p-5
                shadow-lg
                backdrop-blur-md
                transition
                hover:-translate-y-1
                hover:bg-black/35
              "
            >

              <div
                className="
                  mb-4 flex h-11 w-11
                  items-center justify-center
                  rounded-full
                  border border-orange-400/20
                  bg-orange-500/20
                  text-orange-400
                  backdrop-blur-md
                "
              >
                <Users size={22} />
              </div>

              <h3 className="text-lg font-bold text-white">
                Scouts
              </h3>

              <p className="mt-2 text-sm leading-6 text-slate-200">
                Discover and compare emerging talent
                with AI insights.
              </p>

              <div
                className="
                  mt-5 flex h-8 w-8
                  items-center justify-center
                  rounded-full
                  border border-orange-400/50
                  text-orange-400
                "
              >
                →
              </div>

            </div>

          </div>


          {/* Bottom statement */}
          <div className="mt-6 max-w-xl text-sm text-slate-300">
            Every prediction traces back to real
            performance data and model features.
          </div>

        </section>


        {/* =================================================
            REGISTER CARD
        ================================================== */}

        <section className="w-full">

          {/* GLASSMORPHISM CARD */}
          <div
            className="
              relative
              mx-auto
              w-full
              max-w-[500px]
              overflow-hidden
              rounded-[30px]
              border border-white/45
              bg-white/70
              p-7
              shadow-[0_30px_100px_rgba(0,0,0,0.40)]
              backdrop-blur-2xl
              sm:p-9
              lg:p-10
            "
          >

            {/* Glass top highlight */}
            <div
              className="
                pointer-events-none
                absolute
                inset-x-8
                top-0
                h-px
                bg-gradient-to-r
                from-transparent
                via-white
                to-transparent
                opacity-90
              "
            />

            {/* Subtle orange glow */}
            <div
              className="
                pointer-events-none
                absolute
                -right-20
                -top-20
                h-40
                w-40
                rounded-full
                bg-orange-400/10
                blur-3xl
              "
            />


            {/* =================================================
                CARD HEADER
            ================================================== */}

            <div className="relative z-10 mb-6 text-center">

              <div
                className="
                  mx-auto mb-4
                  flex h-12 w-12
                  items-center justify-center
                  rounded-2xl
                  border border-orange-200/70
                  bg-orange-50/75
                  text-orange-500
                  shadow-sm
                  backdrop-blur-md
                "
              >
                <Sparkles size={22} />
              </div>


              <h2
                className="
                  text-3xl
                  font-black
                  tracking-tight
                  text-slate-950
                "
              >
                Create Your{' '}

                <span className="text-orange-500">
                  Account
                </span>
              </h2>


              <p className="mt-2 text-sm text-slate-500">
                Join AthliX as a player or scout
              </p>

            </div>


            {/* =================================================
                FORM
            ================================================== */}

            <form
              onSubmit={submit}
              className="relative z-10 space-y-4"
            >

              {/* FULL NAME */}
              <div>

                <label
                  htmlFor="register-name"
                  className="
                    mb-2 block
                    text-sm font-semibold
                    text-slate-700
                  "
                >
                  Full Name
                </label>

                <div className="relative">

                  <User
                    size={18}
                    className="
                      pointer-events-none
                      absolute left-4 top-1/2
                      -translate-y-1/2
                      text-slate-400
                    "
                  />

                  <input
                    id="register-name"
                    type="text"
                    required
                    autoComplete="name"
                    placeholder="Your full name"
                    value={form.name}
                    onChange={(e) =>
                      setForm({
                        ...form,
                        name: e.target.value,
                      })
                    }
                    className="
                      h-12
                      w-full
                      rounded-xl
                      border border-slate-300/70
                      bg-white/55
                      pl-11 pr-4
                      text-sm
                      text-slate-900
                      outline-none
                      backdrop-blur-md
                      transition
                      placeholder:text-slate-400
                      hover:border-orange-300
                      hover:bg-white/70
                      focus:border-orange-500
                      focus:bg-white/80
                      focus:ring-4
                      focus:ring-orange-500/10
                    "
                  />

                </div>

              </div>


              {/* EMAIL / MOBILE NUMBER */}
              <div>

                <div className="mb-2 flex items-center justify-between">
                  <label
                    htmlFor="register-identifier"
                    className="block text-sm font-semibold text-slate-700"
                  >
                    {mode === 'phone' ? 'Mobile Number' : 'Email Address'}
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
                      className="
                        pointer-events-none
                        absolute left-4 top-1/2
                        -translate-y-1/2
                        text-slate-400
                      "
                    />
                  ) : (
                    <Mail
                      size={18}
                      className="
                        pointer-events-none
                        absolute left-4 top-1/2
                        -translate-y-1/2
                        text-slate-400
                      "
                    />
                  )}

                  <input
                    id="register-identifier"
                    type={mode === 'phone' ? 'tel' : 'email'}
                    required
                    autoComplete={mode === 'phone' ? 'tel' : 'email'}
                    placeholder={mode === 'phone' ? '9876543210' : 'you@example.com'}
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
                      border border-slate-300/70
                      bg-white/55
                      pl-11 pr-4
                      text-sm
                      text-slate-900
                      outline-none
                      backdrop-blur-md
                      transition
                      placeholder:text-slate-400
                      hover:border-orange-300
                      hover:bg-white/70
                      focus:border-orange-500
                      focus:bg-white/80
                      focus:ring-4
                      focus:ring-orange-500/10
                    "
                  />

                </div>

              </div>


              {/* PASSWORD */}
              <div>

                <label
                  htmlFor="register-password"
                  className="
                    mb-2 block
                    text-sm font-semibold
                    text-slate-700
                  "
                >
                  Password
                </label>

                <div className="relative">

                  <Lock
                    size={18}
                    className="
                      pointer-events-none
                      absolute left-4 top-1/2
                      -translate-y-1/2
                      text-slate-400
                    "
                  />

                  <input
                    id="register-password"
                    type="password"
                    required
                    autoComplete="new-password"
                    placeholder="At least 8 characters"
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
                      border border-slate-300/70
                      bg-white/55
                      pl-11 pr-4
                      text-sm
                      text-slate-900
                      outline-none
                      backdrop-blur-md
                      transition
                      placeholder:text-slate-400
                      hover:border-orange-300
                      hover:bg-white/70
                      focus:border-orange-500
                      focus:bg-white/80
                      focus:ring-4
                      focus:ring-orange-500/10
                    "
                  />

                </div>

              </div>


              {/* ROLE */}
              <div>

                <label
                  className="
                    mb-2 block
                    text-sm font-semibold
                    text-slate-700
                  "
                >
                  I am a...
                </label>


                <div className="grid grid-cols-2 gap-3">

                  {/* PLAYER */}
                  <button
                    type="button"
                    onClick={() =>
                      setForm({
                        ...form,
                        role: 'PLAYER',
                      })
                    }
                    className={`relative rounded-2xl border-2 p-4 text-left backdrop-blur-md transition ${
                      form.role === 'PLAYER'
                        ? 'border-orange-500 bg-orange-50/80 shadow-lg shadow-orange-500/10'
                        : 'border-slate-300/70 bg-white/45 hover:border-orange-300 hover:bg-white/65'
                    }`}
                  >

                    {form.role === 'PLAYER' && (
                      <span
                        className="
                          absolute
                          right-3 top-3
                          flex h-5 w-5
                          items-center justify-center
                          rounded-full
                          bg-orange-500
                          text-[10px]
                          font-bold
                          text-white
                          shadow-md
                        "
                      >
                        ✓
                      </span>
                    )}

                    <div
                      className={`mb-3 flex h-10 w-10 items-center justify-center rounded-full ${
                        form.role === 'PLAYER'
                          ? 'bg-orange-100 text-orange-500'
                          : 'bg-slate-100 text-slate-600'
                      }`}
                    >
                      <UserRound size={20} />
                    </div>

                    <p className="font-bold text-slate-900">
                      Player
                    </p>

                    <p className="mt-1 text-xs leading-5 text-slate-500">
                      Upload videos,
                      <br />
                      get analysis
                    </p>

                  </button>


                  {/* SCOUT */}
                  <button
                    type="button"
                    onClick={() =>
                      setForm({
                        ...form,
                        role: 'SCOUT',
                      })
                    }
                    className={`relative rounded-2xl border-2 p-4 text-left backdrop-blur-md transition ${
                      form.role === 'SCOUT'
                        ? 'border-orange-500 bg-orange-50/80 shadow-lg shadow-orange-500/10'
                        : 'border-slate-300/70 bg-white/45 hover:border-orange-300 hover:bg-white/65'
                    }`}
                  >

                    {form.role === 'SCOUT' && (
                      <span
                        className="
                          absolute
                          right-3 top-3
                          flex h-5 w-5
                          items-center justify-center
                          rounded-full
                          bg-orange-500
                          text-[10px]
                          font-bold
                          text-white
                          shadow-md
                        "
                      >
                        ✓
                      </span>
                    )}

                    <div
                      className={`mb-3 flex h-10 w-10 items-center justify-center rounded-full ${
                        form.role === 'SCOUT'
                          ? 'bg-orange-100 text-orange-500'
                          : 'bg-slate-100 text-slate-600'
                      }`}
                    >
                      <Users size={20} />
                    </div>

                    <p className="font-bold text-slate-900">
                      Scout
                    </p>

                    <p className="mt-1 text-xs leading-5 text-slate-500">
                      Discover talent,
                      <br />
                      view rankings
                    </p>

                  </button>

                </div>

              </div>


              {/* ERROR */}
              <ErrorMessage message={error} />


              {/* CREATE ACCOUNT */}
              <Button
                type="submit"
                disabled={loading}
                className="
                  !h-12
                  w-full
                  !rounded-xl
                  !bg-blue-600
                  text-sm
                  font-bold
                  shadow-lg
                  shadow-blue-500/20
                  transition
                  hover:-translate-y-0.5
                  hover:!bg-blue-700
                "
              >

                {loading ? (

                  <span className="flex items-center justify-center gap-2">

                    <span
                      className="
                        h-4 w-4
                        animate-spin
                        rounded-full
                        border-2
                        border-white/30
                        border-t-white
                      "
                    />

                    Creating…

                  </span>

                ) : (

                  <span className="flex items-center justify-center gap-2">

                    Create Account

                    <ArrowRight size={17} />

                  </span>

                )}

              </Button>

            </form>


            {/* =================================================
                DIVIDER
            ================================================== */}

            <div
              className="
                relative z-10
                my-6
                flex items-center gap-3
              "
            >

              <div className="h-px flex-1 bg-slate-300/70" />

              <span
                className="
                  text-[10px]
                  font-semibold
                  uppercase
                  tracking-wider
                  text-slate-500
                "
              >
                Or continue with
              </span>

              <div className="h-px flex-1 bg-slate-300/70" />

            </div>


            {/* =================================================
                SOCIAL BUTTONS
            ================================================== */}

            <div
              className="
                relative z-10
                grid grid-cols-2 gap-3
              "
            >

              {/* Google */}
              <button
                type="button"
                className="
                  flex h-11
                  items-center justify-center gap-2
                  rounded-xl
                  border border-slate-300/70
                  bg-white/55
                  text-sm font-semibold
                  text-slate-700
                  shadow-sm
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
                  flex h-11
                  items-center justify-center gap-2
                  rounded-xl
                  border border-slate-300/70
                  bg-white/55
                  text-sm font-semibold
                  text-slate-700
                  shadow-sm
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
                SIGN IN
            ================================================== */}

            <p
              className="
                relative z-10
                mt-6
                text-center
                text-sm
                text-slate-600
              "
            >

              Already have an account?{' '}

              <Link
                to="/login"
                className="
                  font-bold
                  text-orange-500
                  transition
                  hover:text-orange-600
                  hover:underline
                "
              >
                Sign In
              </Link>

            </p>


            {/* Bottom glass glow */}
            <div
              className="
                pointer-events-none
                absolute
                bottom-0
                left-1/2
                h-24
                w-3/4
                -translate-x-1/2
                rounded-full
                bg-orange-400/5
                blur-3xl
              "
            />

          </div>

        </section>

      </main>

    </div>
  )
}