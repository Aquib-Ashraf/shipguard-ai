import { useState } from 'react'

function ScanForm() {
  const [websiteUrl, setWebsiteUrl] = useState('')
  const [requirements, setRequirements] = useState('')

  return (
    <section
      aria-labelledby="scan-heading"
      className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6 shadow-xl sm:p-8"
    >
      <div className="mb-8">
        <p className="mb-2 text-xs font-semibold uppercase tracking-widest text-teal-400">
          New scan
        </p>

        <h2 id="scan-heading" className="text-2xl font-bold text-white">
          Configure a new scan
        </h2>

        <p className="mt-2 text-sm leading-relaxed text-slate-400">
          Provide a target website and describe its expected behavior.
        </p>
      </div>

      <form
        className="space-y-6"
        onSubmit={(event) => event.preventDefault()}
      >
        <div>
          <label
            htmlFor="website-url"
            className="mb-2 block text-sm font-medium text-slate-200"
          >
            Website URL <span className="text-teal-400">*</span>
          </label>

          <input
            id="website-url"
            name="websiteUrl"
            type="url"
            required
            value={websiteUrl}
            onChange={(event) => setWebsiteUrl(event.target.value)}
            placeholder="https://example.com"
            className="w-full rounded-lg border border-slate-700 bg-slate-950 px-4 py-3 text-sm text-white outline-none transition placeholder:text-slate-600 focus:border-teal-500 focus:ring-2 focus:ring-teal-500/20"
          />

          <p className="mt-2 text-xs text-slate-500">
            Only authorized testing environments will be supported.
          </p>
        </div>

        <div>
          <label
            htmlFor="requirements"
            className="mb-2 block text-sm font-medium text-slate-200"
          >
            Expected functionality
            <span className="ml-2 font-normal text-slate-500">
              (optional)
            </span>
          </label>

          <textarea
            id="requirements"
            name="requirements"
            rows={5}
            maxLength={2000}
            value={requirements}
            onChange={(event) => setRequirements(event.target.value)}
            placeholder="Describe expected login behavior, product search, shopping cart operations or navigation..."
            className="w-full resize-y rounded-lg border border-slate-700 bg-slate-950 px-4 py-3 text-sm leading-relaxed text-white outline-none transition placeholder:text-slate-600 focus:border-teal-500 focus:ring-2 focus:ring-teal-500/20"
          />

          <p className="mt-2 text-right text-xs text-slate-500">
            {requirements.length}/2000 characters
          </p>
        </div>

        <button
          type="submit"
          disabled
          aria-describedby="scan-unavailable"
          className="flex w-full cursor-not-allowed items-center justify-center gap-2 rounded-lg border border-teal-500/20 bg-teal-500/10 px-5 py-3.5 text-sm font-semibold text-teal-500/50"
        >
          <svg
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="1.8"
            className="h-4 w-4"
            aria-hidden="true"
          >
            <path d="m8 5 12 7-12 7V5Z" />
          </svg>

          Start Scan
        </button>

        <p
          id="scan-unavailable"
          className="text-center text-xs leading-relaxed text-slate-500"
        >
          Scanning will be enabled when the testing engine is available.
        </p>
      </form>
    </section>
  )
}

export default ScanForm
