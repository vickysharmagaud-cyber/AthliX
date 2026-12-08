/**
 * AthliX landing-page cricket illustration.
 *
 * Theme:
 * - Orange = primary brand accent
 * - Navy = AthliX secondary color
 * - X in AthliX logo remains blue through Logo.jsx
 */

const PALETTES = {
  orange: {
    shirt1: '#FF8A1F',
    shirt2: '#F97316',

    helmet1: '#233A63',
    helmet2: '#07152D',

    pad: '#F8FAFC',
    padShade: '#CBD5E1',

    glove: '#F8FAFC',

    shoe: '#07152D',

    arm: '#F97316',

    bat1: '#F5D9A6',
    bat2: '#D59A4A',

    arc1: '#FDBA74',
    arc2: '#FB923C',

    op: 1,
  },
}

export default function BatterArt({
  className = '',
  variant = 'orange',
  chips = false,
}) {
  const c = PALETTES[variant] || PALETTES.orange

  const uid = Math.random()
    .toString(36)
    .slice(2, 9)

  return (
    <div className={`relative ${className}`}>

      <svg
        viewBox="0 -30 460 540"
        className="mx-auto h-full w-full"
        style={{ opacity: c.op }}
      >

        <defs>

          {/* Shirt */}
          <linearGradient
            id={`shirt-${uid}`}
            x1="0"
            y1="0"
            x2="0"
            y2="1"
          >
            <stop
              offset="0"
              stopColor={c.shirt1}
            />

            <stop
              offset="1"
              stopColor={c.shirt2}
            />
          </linearGradient>

          {/* Helmet */}
          <linearGradient
            id={`helmet-${uid}`}
            x1="0"
            y1="0"
            x2="1"
            y2="1"
          >
            <stop
              offset="0"
              stopColor={c.helmet1}
            />

            <stop
              offset="1"
              stopColor={c.helmet2}
            />
          </linearGradient>

          {/* Bat */}
          <linearGradient
            id={`bat-${uid}`}
            x1="0"
            y1="0"
            x2="1"
            y2="0"
          >
            <stop
              offset="0"
              stopColor={c.bat1}
            />

            <stop
              offset="1"
              stopColor={c.bat2}
            />
          </linearGradient>

          {/* Orange swing arc */}
          <linearGradient
            id={`arc-${uid}`}
            x1="0"
            y1="1"
            x2="1"
            y2="0"
          >
            <stop
              offset="0"
              stopColor={c.arc1}
              stopOpacity="0"
            />

            <stop
              offset="0.5"
              stopColor={c.arc2}
              stopOpacity="0.8"
            />

            <stop
              offset="1"
              stopColor="#FED7AA"
              stopOpacity="0.15"
            />
          </linearGradient>

        </defs>

        {/* =========================================
            ORANGE SWING ARCS
        ========================================= */}

        <path
          d="M40 460 C 20 300, 130 110, 360 70"
          stroke={`url(#arc-${uid})`}
          strokeWidth="28"
          strokeLinecap="round"
          fill="none"
          opacity="0.45"
        />

        <path
          d="M70 470 C 60 330, 160 150, 380 110"
          stroke={`url(#arc-${uid})`}
          strokeWidth="9"
          strokeLinecap="round"
          fill="none"
          opacity="0.55"
        />

        {/* Ground shadow */}
        <ellipse
          cx="220"
          cy="492"
          rx="140"
          ry="12"
          fill="#0F172A"
          opacity="0.12"
        />

        {/* =========================================
            BAT
        ========================================= */}

        <g transform="rotate(26 300 150)">

          <rect
            x="287"
            y="-50"
            width="28"
            height="160"
            rx="11"
            fill={`url(#bat-${uid})`}
          />

          <rect
            x="294"
            y="108"
            width="14"
            height="48"
            rx="6"
            fill="#17233B"
          />

        </g>

        {/* =========================================
            LEGS / PADS
        ========================================= */}

        <path
          d="M156 300 L146 386 L124 472"
          stroke={c.padShade}
          strokeWidth="36"
          strokeLinecap="round"
          fill="none"
        />

        <path
          d="M220 300 L246 378 L268 464"
          stroke={c.padShade}
          strokeWidth="36"
          strokeLinecap="round"
          fill="none"
        />

        <path
          d="M152 390 L128 464"
          stroke={c.pad}
          strokeWidth="28"
          strokeLinecap="round"
        />

        <path
          d="M248 382 L268 458"
          stroke={c.pad}
          strokeWidth="28"
          strokeLinecap="round"
        />

        {/* Shoes */}

        <ellipse
          cx="118"
          cy="478"
          rx="26"
          ry="10"
          fill={c.shoe}
        />

        <ellipse
          cx="276"
          cy="470"
          rx="26"
          ry="10"
          fill={c.shoe}
        />

        {/* =========================================
            TORSO
        ========================================= */}

        <path
          d="M146 162 Q196 140 248 158 L240 308 Q198 324 152 308 Z"
          fill={`url(#shirt-${uid})`}
        />

        {/* Shirt highlight */}

        <path
          d="M168 166 Q198 151 229 163"
          stroke="#FDBA74"
          strokeWidth="6"
          strokeLinecap="round"
          opacity="0.4"
        />

        {/* =========================================
            ARMS
        ========================================= */}

        <path
          d="M154 170 Q182 234 202 234 L298 158"
          stroke={c.arm}
          strokeWidth="26"
          strokeLinecap="round"
          strokeLinejoin="round"
          fill="none"
        />

        <path
          d="M240 164 Q270 192 298 154"
          stroke={c.shirt2}
          strokeWidth="24"
          strokeLinecap="round"
          fill="none"
        />

        {/* Gloves */}

        <circle
          cx="298"
          cy="154"
          r="18"
          fill={c.glove}
        />

        {/* =========================================
            HELMET
        ========================================= */}

        <ellipse
          cx="186"
          cy="110"
          rx="40"
          ry="37"
          fill={`url(#helmet-${uid})`}
        />

        <path
          d="M210 114 Q234 120 230 146 L196 144 Q202 124 210 114Z"
          fill="#07152D"
          opacity="0.95"
        />

        {[124, 131, 138].map((y) => (
          <line
            key={y}
            x1="202"
            y1={y}
            x2="228"
            y2={y + 2}
            stroke="#94A3B8"
            strokeWidth="2"
          />
        ))}

        <rect
          x="154"
          y="82"
          width="64"
          height="10"
          rx="5"
          fill="#94A3B8"
          opacity="0.35"
        />

        {/* =========================================
            CRICKET BALL
        ========================================= */}

        <circle
          cx="400"
          cy="210"
          r="15"
          fill="#E11D2E"
        />

        <path
          d="M389 204 Q400 210 411 204 M389 216 Q400 210 411 216"
          stroke="#FCA5A5"
          strokeWidth="1.5"
          fill="none"
        />

      </svg>

      {/* =========================================
          ANALYTICS CHIPS
      ========================================= */}

      {chips && (
        <>

          <Chip
            className="left-0 top-8"
            label="Backlift Angle"
            value="42°"
            orange
          />

          <Chip
            className="right-0 top-28"
            label="Shot Type"
            value="Cover Drive"
            orange
          />

          <Chip
            className="left-2 top-72"
            label="Footwork"
            value="Good"
            green
          />

        </>
      )}

    </div>
  )
}

function Chip({
  className = '',
  label,
  value,
  orange = false,
  green = false,
}) {
  return (
    <div
      className={`
        absolute hidden rounded-xl
        border border-orange-100
        bg-white/95 px-4 py-3
        shadow-[0_12px_30px_rgba(15,23,42,0.08)]
        backdrop-blur
        sm:block
        ${className}
      `}
    >

      <p className="text-xs font-medium text-slate-500">
        {label}
      </p>

      <p
        className={`
          mt-0.5 text-sm font-bold
          ${
            green
              ? 'text-emerald-500'
              : orange
              ? 'text-brand-500'
              : 'text-navy-900'
          }
        `}
      >
        {value}
      </p>

    </div>
  )
}


/* =====================================================
   STUMPS ART
===================================================== */

export function StumpsArt({
  className = '',
}) {
  return (
    <svg
      viewBox="0 0 420 420"
      className={className}
    >

      <defs>

        <linearGradient
          id="st-bat-orange"
          x1="0"
          y1="0"
          x2="1"
          y2="0"
        >
          <stop
            offset="0"
            stopColor="#FDBA74"
          />

          <stop
            offset="1"
            stopColor="#F97316"
          />
        </linearGradient>

        <linearGradient
          id="st-grass"
          x1="0"
          y1="0"
          x2="0"
          y2="1"
        >
          <stop
            offset="0"
            stopColor="#65A30D"
          />

          <stop
            offset="1"
            stopColor="#365314"
          />
        </linearGradient>

      </defs>

      {/* Ground */}

      <ellipse
        cx="210"
        cy="392"
        rx="200"
        ry="26"
        fill="url(#st-grass)"
      />

      <ellipse
        cx="210"
        cy="392"
        rx="120"
        ry="12"
        fill="#84CC16"
        opacity="0.35"
      />

      {/* Stumps */}

      {[262, 290, 318].map((x) => (
        <rect
          key={x}
          x={x}
          y="200"
          width="12"
          height="180"
          rx="5"
          fill="#F1E3C4"
        />
      ))}

      <rect
        x="258"
        y="196"
        width="38"
        height="8"
        rx="4"
        fill="#E7C98A"
      />

      <rect
        x="298"
        y="196"
        width="36"
        height="8"
        rx="4"
        fill="#E7C98A"
      />

      {/* Bat */}

      <g transform="rotate(18 130 300)">

        <rect
          x="100"
          y="60"
          width="62"
          height="250"
          rx="26"
          fill="url(#st-bat-orange)"
        />

        <rect
          x="120"
          y="292"
          width="22"
          height="88"
          rx="9"
          fill="#17233B"
        />

        <rect
          x="112"
          y="80"
          width="10"
          height="200"
          rx="5"
          fill="#fff"
          opacity="0.18"
        />

      </g>

      {/* Ball */}

      <circle
        cx="372"
        cy="150"
        r="20"
        fill="#E11D2E"
      />

      <path
        d="M357 142 Q372 150 387 142 M357 158 Q372 150 387 158"
        stroke="#FCA5A5"
        strokeWidth="2"
        fill="none"
      />

    </svg>
  )
}