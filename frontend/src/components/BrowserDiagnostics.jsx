import { useState } from "react";

import {
  runBrowserCheck,
  getScreenshotUrl,
} from "../services/browserApi";


const STATUS_STYLES = {
  passed: {
    label: "Browser check passed",
    className: "border-emerald-500/30 bg-emerald-500/10 text-emerald-400",
  },
  failed: {
    label: "Browser check failed",
    className: "border-amber-500/30 bg-amber-500/10 text-amber-400",
  },
  error: {
    label: "Browser execution error",
    className: "border-red-500/30 bg-red-500/10 text-red-400",
  },
};


export default function BrowserDiagnostics() {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [imageError, setImageError] = useState(false);

  async function handleBrowserCheck() {
    if (loading) {
      return;
    }

    setLoading(true);
    setResult(null);
    setError(null);
    setImageError(false);

    try {
      const data = await runBrowserCheck();
      setResult(data);
    } catch (err) {
      setError(
        err.message || "An unexpected error occurred."
      );
    } finally {
      setLoading(false);
    }
  }

  const passedAssertions =
    result?.assertions.filter(
      (assertion) => assertion.passed
    ).length ?? 0;

  const totalAssertions =
    result?.assertions.length ?? 0;

  const screenshotUrl = getScreenshotUrl(
    result?.screenshot_url
  );

  const statusStyle = result
    ? STATUS_STYLES[result.status]
    : null;

  return (
    <section
      aria-labelledby="browser-diagnostics-heading"
      className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6 sm:p-8"
    >
      <div className="mb-6">
        <div className="mb-3 inline-flex rounded-lg border border-teal-500/20 bg-teal-500/10 px-3 py-1 text-xs font-medium text-teal-400">
          Browser automation
        </div>

        <h2
          id="browser-diagnostics-heading"
          className="text-xl font-semibold text-slate-100"
        >
          Browser Diagnostics
        </h2>

        <p className="mt-2 max-w-2xl text-sm leading-relaxed text-slate-400">
          Verify Chromium browser automation, DOM interaction,
          assertions and screenshot capture using a controlled
          local environment.
        </p>
      </div>

      <button
        type="button"
        onClick={handleBrowserCheck}
        disabled={loading}
        aria-busy={loading}
        className="inline-flex w-full items-center justify-center gap-2 rounded-lg bg-teal-500 px-5 py-3 text-sm font-semibold text-slate-950 transition-colors hover:bg-teal-400 disabled:cursor-not-allowed disabled:opacity-60 sm:w-auto"
      >
        {loading && (
          <span
            aria-hidden="true"
            className="h-4 w-4 animate-spin rounded-full border-2 border-slate-950/30 border-t-slate-950"
          />
        )}

        {loading
          ? "Running Browser Check..."
          : "Run Browser Check"}
      </button>

      <div aria-live="polite">
        {loading && (
          <div className="mt-5 rounded-lg border border-teal-500/20 bg-teal-500/5 p-4">
            <p className="text-sm font-medium text-teal-400">
              Running Chromium diagnostics...
            </p>

            <p className="mt-1 text-xs text-slate-400">
              Launching the browser, executing interactions,
              verifying assertions and capturing evidence.
            </p>
          </div>
        )}

        {!loading && !result && !error && (
          <p className="mt-4 text-sm text-slate-500">
            No browser check executed yet.
          </p>
        )}
      </div>

      {error && (
        <div
          role="alert"
          className="mt-5 rounded-lg border border-red-500/30 bg-red-500/10 p-4"
        >
          <p className="font-medium text-red-400">
            Browser check request failed
          </p>

          <p className="mt-2 text-sm text-red-300">
            {error}
          </p>
        </div>
      )}

      {result && (
        <div className="mt-6 space-y-6">
          <div
            role="status"
            className={`rounded-lg border p-4 text-sm font-semibold ${statusStyle.className}`}
          >
            {statusStyle.label}
          </div>

          <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
            <div className="rounded-lg border border-slate-800 bg-slate-950/60 p-4">
              <p className="text-xs text-slate-400">
                Assertions passed
              </p>

              <p className="mt-2 text-2xl font-semibold text-teal-400">
                {passedAssertions}/{totalAssertions}
              </p>
            </div>

            <div className="rounded-lg border border-slate-800 bg-slate-950/60 p-4">
              <p className="text-xs text-slate-400">
                Execution duration
              </p>

              <p className="mt-2 text-2xl font-semibold text-slate-100">
                {result.duration_ms.toFixed(2)}
                <span className="ml-1 text-sm font-normal text-slate-400">
                  ms
                </span>
              </p>
            </div>

            <div className="rounded-lg border border-slate-800 bg-slate-950/60 p-4">
              <p className="text-xs text-slate-400">
                JavaScript errors
              </p>

              <p
                className={`mt-2 text-2xl font-semibold ${
                  result.javascript_errors.length
                    ? "text-red-400"
                    : "text-emerald-400"
                }`}
              >
                {result.javascript_errors.length}
              </p>
            </div>
          </div>

          {result.browser_version && (
            <div className="rounded-lg border border-slate-800 bg-slate-950/60 p-4">
              <h3 className="mb-3 text-sm font-semibold text-slate-200">
                Browser information
              </h3>

              <dl className="space-y-2 text-sm">
                <div className="flex flex-wrap justify-between gap-2">
                  <dt className="text-slate-400">
                    Browser
                  </dt>

                  <dd className="text-slate-200">
                    Chromium {result.browser_version}
                  </dd>
                </div>

                <div className="flex flex-wrap justify-between gap-2">
                  <dt className="text-slate-400">
                    Page title
                  </dt>

                  <dd className="break-words text-slate-200">
                    {result.page_title || "Unavailable"}
                  </dd>
                </div>

                <div className="flex flex-wrap justify-between gap-2">
                  <dt className="text-slate-400">
                    Page heading
                  </dt>

                  <dd className="break-words text-slate-200">
                    {result.page_heading || "Unavailable"}
                  </dd>
                </div>
              </dl>
            </div>
          )}

          {result.assertions.length > 0 && (
            <div>
              <h3 className="mb-3 text-sm font-semibold text-slate-200">
                Assertion results
              </h3>

              <div className="space-y-2">
                {result.assertions.map((assertion, index) => (
                  <div
                    key={`${assertion.name}-${index}`}
                    className="rounded-lg border border-slate-800 bg-slate-950/60 p-4"
                  >
                    <div className="flex items-center justify-between gap-3">
                      <p className="text-sm font-medium text-slate-200">
                        {assertion.name}
                      </p>

                      <span
                        className={`rounded-full px-2.5 py-1 text-xs font-medium ${
                          assertion.passed
                            ? "bg-emerald-500/10 text-emerald-400"
                            : "bg-red-500/10 text-red-400"
                        }`}
                      >
                        {assertion.passed ? "Passed" : "Failed"}
                      </span>
                    </div>

                    <div className="mt-3 grid gap-2 text-xs sm:grid-cols-2">
                      <div>
                        <p className="mb-1 text-slate-500">
                          Expected
                        </p>

                        <p className="break-words text-slate-300">
                          {assertion.expected}
                        </p>
                      </div>

                      <div>
                        <p className="mb-1 text-slate-500">
                          Actual
                        </p>

                        <p
                          className={`break-words ${
                            assertion.passed
                              ? "text-emerald-400"
                              : "text-red-400"
                          }`}
                        >
                          {assertion.actual}
                        </p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {result.error && (
            <div
              role="alert"
              className="rounded-lg border border-red-500/30 bg-red-500/10 p-4"
            >
              <h3 className="text-sm font-semibold text-red-400">
                Execution error
              </h3>

              <p className="mt-2 text-sm text-red-300">
                {result.error}
              </p>
            </div>
          )}

          {result.javascript_errors.length > 0 && (
            <div className="rounded-lg border border-red-500/30 bg-red-500/5 p-4">
              <h3 className="mb-3 text-sm font-semibold text-red-400">
                JavaScript runtime errors
              </h3>

              <ul className="space-y-2">
                {result.javascript_errors.map((message, index) => (
                  <li
                    key={index}
                    className="break-words rounded bg-slate-950/60 p-3 font-mono text-xs text-red-300"
                  >
                    {message}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {screenshotUrl && (
            <div>
              <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
                <h3 className="text-sm font-semibold text-slate-200">
                  Screenshot evidence
                </h3>

                <a
                  href={screenshotUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-xs font-medium text-teal-400 hover:text-teal-300"
                >
                  Open full screenshot
                </a>
              </div>

              {imageError ? (
                <p
                  role="alert"
                  className="rounded-lg border border-amber-500/30 bg-amber-500/10 p-4 text-sm text-amber-400"
                >
                  Screenshot preview could not be loaded.
                </p>
              ) : (
                <img
                  src={screenshotUrl}
                  alt="Chromium screenshot captured during the browser diagnostics execution"
                  onError={() => setImageError(true)}
                  className="h-auto w-full rounded-lg border border-slate-800"
                />
              )}

              <p className="mt-2 text-xs text-slate-500">
                Captured by headless Chromium during this execution.
              </p>
            </div>
          )}

          {!screenshotUrl && (
            <p className="text-xs text-slate-500">
              No screenshot evidence is available for this execution.
            </p>
          )}
        </div>
      )}
    </section>
  );
}
