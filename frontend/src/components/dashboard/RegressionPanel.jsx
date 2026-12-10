import { getDemoTarget } from "../../utils/demoTargets";

import { useState } from "react";

function getDemoUrl(version) {

return getDemoTarget(version);
}

export default function RegressionPanel({
  report,
  onRun,
  loading = false,
  disabled = false,
  error = null,
}) {
  const isExternal =
    report?.target_url === "https://judgedesk.onrender.com/";

  const [url, setUrl] = useState(
    () => isExternal
      ? report.target_url
      : getDemoUrl("fixed")
  );

  if (
    !report?.persisted ||
    report.scan_type === "regression" ||
    !report.execution
  ) {
    return null;
  }

  const busy = loading || disabled;

  function handleSubmit(event) {
    event.preventDefault();

    if (busy || !url.trim()) return;

    onRun(
      report.scan_id,
      isExternal ? report.target_url : url.trim()
    );
  }

  return (
    <section
      className="space-y-4 rounded-2xl border border-slate-800 bg-slate-900/60 p-5"
      data-testid="regression-panel"
    >
      <div>
        <h2 className="text-xl font-semibold text-white">
          Verify a Fix
        </h2>

        <p className="mt-1 text-sm leading-relaxed text-slate-400">
          Execute the original validated test plan
          against an authorized environment and
          compare the resulting test outcomes.
        </p>
      </div>

      <form
        onSubmit={handleSubmit}
        className="space-y-4"
      >
        <label
          htmlFor="regression-url"
          className="block text-sm font-medium text-slate-300"
        >
          Regression target URL
        </label>

        <input
          id="regression-url"
          data-testid="regression-url"
          type="url"
          required
          maxLength={2048}
          value={isExternal ? report.target_url : url}
          disabled={busy}
          readOnly={isExternal}
          onChange={(event) => setUrl(event.target.value)}
          className="w-full rounded-lg border border-slate-700 bg-slate-950 px-4 py-3 text-sm text-white outline-none focus:border-teal-500 disabled:opacity-50"
        />

        {!isExternal && (
        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            disabled={busy}
            onClick={() => setUrl(getDemoUrl("buggy"))}
            className="rounded-lg border border-slate-700 px-3 py-2 text-xs text-red-300 disabled:opacity-50"
          >
            Buggy Demo
          </button>

          <button
            type="button"
            disabled={busy}
            onClick={() => setUrl(getDemoUrl("fixed"))}
            className="rounded-lg border border-slate-700 px-3 py-2 text-xs text-emerald-300 disabled:opacity-50"
          >
            Fixed Demo
          </button>
        </div>
        )}

        {error && (
          <p
            role="alert"
            className="rounded-lg bg-red-950/40 p-3 text-sm text-red-300"
          >
            {error}
          </p>
        )}

        <button
          type="submit"
          data-testid="run-regression"
          disabled={busy || !url.trim()}
          className="w-full rounded-lg bg-teal-700 px-4 py-3 text-sm font-semibold text-white hover:bg-teal-600 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {loading
            ? "Running regression tests..."
            : "Run Regression Test"}
        </button>
      </form>

      <p className="text-xs leading-relaxed text-slate-500">
        The original report is preserved. Regression
        testing reuses the stored plan without
        generating replacement tests.
      </p>
    </section>
  );
}
