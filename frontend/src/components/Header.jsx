import BackendStatus from './BackendStatus'

function Header() {
  return (
    <header className="border-b border-slate-800 bg-slate-950">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-4 px-6 py-5">
        <div className="flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-xl border border-teal-500/30 bg-teal-500/10">
            <svg
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="1.7"
              strokeLinecap="round"
              strokeLinejoin="round"
              className="h-6 w-6 text-teal-400"
              aria-hidden="true"
            >
              <path d="M12 3 3 7v5c0 5 9 9 9 9s9-4 9-9V7l-9-4Z" />
              <path d="m9 12 2 2 4-4" />
            </svg>
          </div>

          <div>
            <p className="text-lg font-bold text-white">
              ShipGuard <span className="text-teal-400">AI</span>
            </p>
            <p className="text-xs text-slate-500">
              Automated website testing
            </p>
          </div>
        </div>

        <BackendStatus />
      </div>
    </header>
  )
}

export default Header
