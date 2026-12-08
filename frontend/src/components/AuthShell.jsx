import { Link } from 'react-router-dom'
import Logo from './Logo'
import StadiumBackdrop from './StadiumBackdrop'

export default function AuthShell({
  left,
  art,
  form,
  backgroundImage,
}) {
  return (
    <div className="grid min-h-screen lg:grid-cols-2">

      {/* LEFT SIDE */}
      <div
        className="relative min-h-[520px] overflow-hidden bg-cover bg-center lg:min-h-screen"
        style={{
          backgroundImage: `url(${backgroundImage})`,
        }}
      >

        {/* dark overlay */}
        <div className="absolute inset-0 bg-slate-950/35" />

        {/* blue overlay */}
        <div className="absolute inset-0 bg-gradient-to-br from-blue-950/60 via-transparent to-blue-900/30" />

        <div className="relative z-10 px-6 pt-6 sm:px-10">
          {/* your logo */}
        </div>

        <div className="relative z-10 flex min-h-[calc(100vh-90px)] items-center px-6 pb-10 sm:px-10">
          {left}
        </div>

      </div>


      {/* RIGHT SIDE */}
      <div className="flex min-h-screen items-center justify-center bg-slate-100 px-5 py-10 sm:px-8">

        <div className="w-full max-w-[480px]">

          {/* AUTH CARD */}
          <div className="rounded-[28px] border border-slate-200/80 bg-white p-8 shadow-[0_25px_70px_rgba(15,23,42,0.14)] sm:p-10">

            {form}

          </div>

        </div>

      </div>

    </div>
  )
}