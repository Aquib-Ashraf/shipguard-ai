
function formatDate(value) {
  const date = new Date(value);

  return Number.isNaN(date.getTime())
    ? "Unknown date"
    : date.toLocaleString();
}

export default function ScanHistory({
  scans = [],
  loading = false,
  error = null,
  onRefresh,
  onOpen,
  onNext,
  onPrevious,
  offset = 0,
  pageSize = 20,
  busy = false,
}) {
  return (
    <section
      className="space-y-5"
      data-testid="scan-history"
    >
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-2xl font-semibold text-white">
            Scan History
          </h2>

          <p className="mt-1 text-sm text-slate-400">
            Previously saved scans and regression reports.
          </p>
        </div>

        <button
          type="button"
          disabled={loading || busy}
          onClick={onRefresh}
          className="rounded-lg border border-slate-700 px-4 py-2 text-sm text-slate-300 hover:bg-slate-800 disabled:opacity-50"
        >
          Refresh
        </button>
      </div>

      {loading && (
        <p role="status" className="text-sm text-teal-300">
          Loading saved reports...
        </p>
      )}

      {error && (
        <p
          role="alert"
          className="rounded-xl border border-red-900 bg-red-950/30 p-4 text-sm text-red-300"
        >
          {error}
        </p>
      )}

      {!loading && !error && scans.length === 0 && (
        <div className="rounded-xl border border-dashed border-slate-700 p-10 text-center text-slate-400">
          No saved scans on this page.
        </div>
      )}

      {scans.map((scan) => {
        const other = Math.max(
          0,
          scan.total_tests -
            scan.passed_tests -
            scan.failed_tests
        );

        return (
          <article
            key={scan.scan_id}
            className="space-y-4 rounded-xl border border-slate-800 bg-slate-900/60 p-5"
          >
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div className="min-w-0">
                <span
                  className={`rounded-full px-3 py-1 text-xs ${
                    scan.scan_type === "regression"
                      ? "bg-violet-500/15 text-violet-300"
                      : "bg-teal-500/15 text-teal-300"
                  }`}
                >
                  {scan.scan_type === "regression"
                    ? "Regression"
                    : "Initial scan"}
                </span>

                <h3 className="mt-3 break-all font-medium text-white">
                  {scan.target_url}
                </h3>

                <p className="mt-1 text-xs text-slate-400">
                  {formatDate(scan.created_at)}
                </p>
              </div>

              <button
                type="button"
                disabled={busy || loading}
                onClick={() => onOpen(scan.scan_id)}
                className="rounded-lg bg-teal-700 px-4 py-2 text-sm font-medium text-white hover:bg-teal-600 disabled:opacity-50"
              >
                Open report
              </button>
            </div>

            <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
              {[
                ["Total", scan.total_tests, "text-white"],
                ["Passed", scan.passed_tests, "text-emerald-400"],
                ["Failed", scan.failed_tests, "text-red-400"],
                ["Other", other, "text-amber-400"],
              ].map(([label, value, color]) => (
                <div
                  key={label}
                  className="rounded-lg bg-slate-950/60 p-3"
                >
                  <p className="text-xs text-slate-400">
                    {label}
                  </p>

                  <p className={`mt-1 text-xl font-semibold ${color}`}>
                    {value}
                  </p>
                </div>
              ))}
            </div>

            <div className="flex flex-wrap gap-4 text-xs text-slate-500">
              <span>
                Model: {scan.ai_model || "Not recorded"}
              </span>

              <span>
                {(scan.duration_ms / 1000).toFixed(2)}s
              </span>

              <span className="break-all">
                ID: {scan.scan_id}
              </span>
            </div>
          </article>
        );
      })}

      <div className="flex items-center justify-between">
        <button
          type="button"
          disabled={offset === 0 || loading || busy}
          onClick={onPrevious}
          className="rounded-lg border border-slate-700 px-4 py-2 text-sm text-slate-300 disabled:opacity-40"
        >
          Previous
        </button>

        <span className="text-sm text-slate-400">
          Page {Math.floor(offset / pageSize) + 1}
        </span>

        <button
          type="button"
          disabled={
            scans.length < pageSize || loading || busy
          }
          onClick={onNext}
          className="rounded-lg border border-slate-700 px-4 py-2 text-sm text-slate-300 disabled:opacity-40"
        >
          Next
        </button>
      </div>
    </section>
  );
}
