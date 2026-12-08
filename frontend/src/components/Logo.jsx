/** AthliX logo — bolt + wordmark */
export default function Logo({
  variant = 'full',
  theme = 'auto',
  size = 'md',
  className = '',
}) {
  const dims = {
    sm: 28,
    md: 34,
    lg: 42,
  }[size] || 34

  const textSize = {
    sm: 'text-xl',
    md: 'text-2xl',
    lg: 'text-3xl',
  }[size] || 'text-2xl'

  const gid = `bolt-${size}`

  const Mark = (
    <svg
      width={dims}
      height={dims}
      viewBox="0 0 32 32"
      className="shrink-0"
      aria-hidden="true"
    >
      <defs>
        <linearGradient
          id={gid}
          x1="8"
          y1="2"
          x2="24"
          y2="30"
          gradientUnits="userSpaceOnUse"
        >
          <stop stopColor="#4C8DFF" />
          <stop offset="1" stopColor="#1660DB" />
        </linearGradient>
      </defs>

      <path
        d="M19 1 L5 18h8l-3 13 17-19h-9z"
        fill={`url(#${gid})`}
      />
    </svg>
  )

  if (variant === 'mark') {
    return Mark
  }

  let wordColor

  if (theme === 'dark') {
    wordColor = 'text-white'
  } else if (theme === 'light') {
    wordColor = 'text-navy-900'
  } else {
    // Auto mode:
    // Works correctly on dark navbar/backgrounds.
    wordColor = 'text-white'
  }

  return (
    <span
      className={`inline-flex items-center gap-1.5 ${className}`}
    >
      {Mark}

      <span
        className={`${textSize} font-extrabold leading-none tracking-tight ${wordColor}`}
      >
        Athli
        <span className="text-[#2277F5]">
          X
        </span>
      </span>
    </span>
  )
}