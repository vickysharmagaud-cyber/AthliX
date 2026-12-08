import { Link } from 'react-router-dom'
import {
  ArrowRight,
  ShieldCheck,
  Video,
  Brain,
  LineChart,
  Users,
  BarChart3,
  Trophy,
  Sparkles,
  Play,
  Activity,
  FileText,
} from 'lucide-react'

import MarketingNav from '../../components/MarketingNav'
import CricketHeroArt from '../../components/CricketHeroArt'

const FEATURES = [
  {
    icon: <Video size={20} />,
    title: 'Upload & Track',
    desc: 'Upload a short batting clip and let MediaPipe track 33 body landmarks, frame by frame.',
  },
  {
    icon: <Brain size={20} />,
    title: 'Explainable AI',
    desc: 'XGBoost models score footwork, swing, balance and timing — SHAP explains why.',
  },
  {
    icon: <LineChart size={20} />,
    title: 'Track Progress',
    desc: 'See every analysis over time, with drills mapped to your real weaknesses.',
  },
  {
    icon: <Users size={20} />,
    title: 'Scout Discovery',
    desc: 'Scouts search and filter analyzed players and open a full technical breakdown.',
  },
]

const STEPS = [
  {
    n: '01',
    title: 'Upload a batting clip',
    desc: 'A short, well-lit, full-body video is all that is needed to get started.',
  },
  {
    n: '02',
    title: 'AI does the analysis',
    desc: 'Pose extraction, feature engineering and model inference run automatically.',
  },
  {
    n: '03',
    title: 'Get your report',
    desc: 'Scores, explanation, strengths, weaknesses and personalized drills in one place.',
  },
]

const STATS = [
  ['10+', 'Tracked Metrics', <Video size={20} />],
  ['33', 'Pose Landmarks', <Activity size={20} />],
  ['AI', 'Pose Estimation', <Brain size={20} />],
  ['SHAP', 'Explainable Insights', <FileText size={20} />],
]

export default function Landing() {
  return (
    <div className="min-h-screen overflow-hidden bg-[#FFFDF9] text-navy-900">

      {/* =====================================================
          HERO
      ===================================================== */}

      <section className="relative overflow-hidden">

        {/* Soft abstract background */}
        <div className="pointer-events-none absolute inset-0 overflow-hidden">

          <div
            className="absolute -left-40 -top-40 h-[500px] w-[500px] rounded-full opacity-70"
            style={{
              background:
                'radial-gradient(circle, rgba(251,146,60,0.16) 0%, rgba(255,247,237,0) 70%)',
            }}
          />

          <div
            className="absolute -right-40 top-20 h-[600px] w-[600px] rounded-full opacity-70"
            style={{
              background:
                'radial-gradient(circle, rgba(251,146,60,0.14) 0%, rgba(255,247,237,0) 68%)',
            }}
          />

          <div
            className="absolute bottom-0 left-1/3 h-[400px] w-[700px]"
            style={{
              background:
                'radial-gradient(ellipse, rgba(255,237,213,0.7) 0%, rgba(255,253,249,0) 70%)',
            }}
          />

          {/* decorative dots */}
          <div className="absolute right-10 top-24 hidden opacity-70 sm:block">
            <div className="grid grid-cols-5 gap-2">
              {Array.from({ length: 25 }).map((_, i) => (
                <span
                  key={i}
                  className="h-1.5 w-1.5 rounded-full bg-orange-200"
                />
              ))}
            </div>
          </div>

          <div className="absolute bottom-40 left-8 hidden opacity-60 sm:block">
            <div className="grid grid-cols-5 gap-2">
              {Array.from({ length: 20 }).map((_, i) => (
                <span
                  key={i}
                  className="h-1.5 w-1.5 rounded-full bg-orange-200"
                />
              ))}
            </div>
          </div>

          {/* large curved decorative shape */}
          <div className="absolute -right-48 top-48 h-[650px] w-[650px] rounded-full border-[80px] border-orange-50/80" />

          <div className="absolute -left-72 top-24 h-[500px] w-[500px] rounded-full border-[70px] border-orange-50/70" />
        </div>

        <MarketingNav />

        <div className="relative mx-auto grid max-w-7xl items-center gap-8 px-5 pb-8 pt-12 sm:px-8 lg:grid-cols-2 lg:gap-12 lg:px-10 lg:pb-4 lg:pt-16">

          {/* LEFT */}
          <div className="relative z-10">

            {/* AI badge */}
            <div className="inline-flex items-center gap-2 rounded-full border border-orange-200 bg-orange-50 px-4 py-2 text-xs font-semibold tracking-wide text-orange-600">
              <Sparkles size={14} />
              AI POWERED
            </div>

            {/* Heading */}
            <h1 className="mt-7 max-w-3xl text-5xl font-extrabold leading-[1.02] tracking-[-0.04em] text-navy-900 sm:text-6xl lg:text-[64px]">

              Turn Every Innings
              <br />

              Into{' '}
              <span className="text-brand-500">
                Insights
              </span>
            </h1>

            {/* Description */}
            <p className="mt-6 max-w-xl text-base leading-7 text-slate-500 sm:text-lg">
              Upload your batting video and get AI-powered analysis of your
              technique, footwork, shot type and performance in minutes.
            </p>

            {/* CTA */}
            <div className="mt-8 flex flex-wrap gap-3">

              <Link
                to="/register"
                className="inline-flex items-center gap-2 rounded-xl bg-brand-500 px-7 py-3.5 text-sm font-bold text-white shadow-lg shadow-orange-200 transition hover:-translate-y-0.5 hover:bg-brand-600"
              >
                Get Started
                <ArrowRight size={17} />
              </Link>

              <a
                href="#how-it-works"
                className="inline-flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-7 py-3.5 text-sm font-semibold text-navy-900 shadow-sm transition hover:border-orange-200 hover:bg-orange-50"
              >
                <Play size={14} fill="currentColor" />
                See How It Works
              </a>

            </div>
          </div>

          {/* RIGHT HERO ART */}
          <div className="relative z-10 flex min-h-[440px] items-center justify-center lg:min-h-[570px]">

            <CricketHeroArt
              chips
              className="h-[440px] w-full max-w-[600px] sm:h-[500px] lg:h-[560px]"
            />

          </div>

        </div>

        {/* =====================================================
            STATS
        ===================================================== */}

        <div className="relative mx-auto max-w-6xl px-5 pb-12 sm:px-8 lg:px-10">

          <div className="grid overflow-hidden rounded-3xl border border-orange-100 bg-white/80 shadow-[0_15px_50px_rgba(15,23,42,0.06)] backdrop-blur md:grid-cols-4">

            {STATS.map(([value, label, icon], index) => (
              <div
                key={label}
                className={`flex items-center gap-4 px-6 py-6 sm:px-8 ${
                  index !== STATS.length - 1
                    ? 'border-b border-orange-100 md:border-b-0 md:border-r'
                    : ''
                }`}
              >

                <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full bg-orange-50 text-brand-500">
                  {icon}
                </div>

                <div>
                  <p className="text-2xl font-extrabold text-navy-900">
                    {value}
                  </p>

                  <p className="mt-0.5 text-sm text-slate-500">
                    {label}
                  </p>
                </div>

              </div>
            ))}

          </div>
        </div>

      </section>

      {/* =====================================================
          FEATURES
      ===================================================== */}

      <section
        id="features"
        className="border-t border-orange-100 bg-[#FFF9F3] py-20"
      >
        <div className="mx-auto max-w-7xl px-5 sm:px-8 lg:px-10">

          <div className="mx-auto max-w-2xl text-center">

            <span className="text-sm font-bold uppercase tracking-widest text-brand-500">
              Built for cricket
            </span>

            <h2 className="mt-3 text-3xl font-extrabold tracking-tight text-navy-900 sm:text-4xl">
              Everything a batting analysis needs
            </h2>

            <p className="mt-3 text-slate-500">
              One pipeline, from raw video to explainable, actionable feedback.
            </p>

          </div>

          <div className="mt-12 grid gap-5 sm:grid-cols-2 lg:grid-cols-4">

            {FEATURES.map((feature) => (
              <div
                key={feature.title}
                className="group rounded-2xl border border-orange-100 bg-white p-6 shadow-sm transition hover:-translate-y-1 hover:border-orange-200 hover:shadow-xl hover:shadow-orange-100/50"
              >

                <div className="mb-5 flex h-11 w-11 items-center justify-center rounded-xl bg-orange-50 text-brand-500 transition group-hover:bg-brand-500 group-hover:text-white">
                  {feature.icon}
                </div>

                <h3 className="font-bold text-navy-900">
                  {feature.title}
                </h3>

                <p className="mt-2 text-sm leading-6 text-slate-500">
                  {feature.desc}
                </p>

              </div>
            ))}

          </div>
        </div>
      </section>

      {/* =====================================================
          HOW IT WORKS
      ===================================================== */}

      <section
        id="how-it-works"
        className="bg-white py-20"
      >
        <div className="mx-auto max-w-6xl px-5 sm:px-8">

          <div className="text-center">

            <span className="text-sm font-bold uppercase tracking-widest text-brand-500">
              Simple workflow
            </span>

            <h2 className="mt-3 text-3xl font-extrabold text-navy-900 sm:text-4xl">
              How It Works
            </h2>

          </div>

          <div className="mt-12 grid gap-6 md:grid-cols-3">

            {STEPS.map((step) => (
              <div
                key={step.n}
                className="relative rounded-2xl border border-slate-200 bg-white p-7 shadow-sm"
              >

                <div className="text-4xl font-extrabold text-orange-100">
                  {step.n}
                </div>

                <h3 className="mt-3 font-bold text-navy-900">
                  {step.title}
                </h3>

                <p className="mt-2 text-sm leading-6 text-slate-500">
                  {step.desc}
                </p>

              </div>
            ))}

          </div>
        </div>
      </section>

      {/* =====================================================
          PLAYER / SCOUT
      ===================================================== */}

      <section
        className="border-y border-orange-100 bg-[#FFF9F3] py-20"
      >
        <div className="mx-auto grid max-w-6xl gap-6 px-5 sm:px-8 md:grid-cols-2">

          <div
            id="for-players"
            className="rounded-3xl border border-orange-100 bg-white p-8 shadow-sm"
          >

            <div className="mb-5 flex h-12 w-12 items-center justify-center rounded-xl bg-orange-50 text-brand-500">
              <BarChart3 size={23} />
            </div>

            <h3 className="text-2xl font-extrabold text-navy-900">
              For Players
            </h3>

            <p className="mt-3 text-sm leading-6 text-slate-500">
              Track progress across every analysis, understand why the model
              scored you the way it did, and follow drills mapped to your weak
              points.
            </p>

            <Link
              to="/register"
              className="mt-6 inline-flex items-center gap-2 text-sm font-bold text-brand-500 hover:text-brand-600"
            >
              Join as a Player
              <ArrowRight size={15} />
            </Link>

          </div>

          <div
            id="for-scouts"
            className="rounded-3xl border border-orange-100 bg-white p-8 shadow-sm"
          >

            <div className="mb-5 flex h-12 w-12 items-center justify-center rounded-xl bg-orange-50 text-brand-500">
              <Trophy size={23} />
            </div>

            <h3 className="text-2xl font-extrabold text-navy-900">
              For Scouts
            </h3>

            <p className="mt-3 text-sm leading-6 text-slate-500">
              Search and filter analyzed players by score, city and shot type,
              open a full breakdown, and build a shortlist with notes and
              priority.
            </p>

            <Link
              to="/register"
              className="mt-6 inline-flex items-center gap-2 text-sm font-bold text-brand-500 hover:text-brand-600"
            >
              Join as a Scout
              <ArrowRight size={15} />
            </Link>

          </div>

        </div>
      </section>

      {/* =====================================================
          DISCLAIMER
      ===================================================== */}

      <section
        id="about"
        className="bg-white py-10"
      >
        <div className="mx-auto flex max-w-4xl items-start gap-3 rounded-2xl border border-orange-100 bg-orange-50/50 p-5 text-sm text-slate-500">

          <ShieldCheck
            size={18}
            className="mt-0.5 shrink-0 text-brand-500"
          />

          <p>
            Scores are model estimates from single-camera pose analysis, not
            professional certification, and SHAP explains model contribution
            rather than biomechanical cause. AthliX should never be the sole
            basis for a high-stakes selection decision.
          </p>

        </div>
      </section>

      {/* FOOTER */}

      <footer className="border-t border-slate-200 bg-white py-8 text-center text-sm text-slate-400">
        © {new Date().getFullYear()} AthliX
      </footer>

    </div>
  )
}