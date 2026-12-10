
function Metadata({ label, value }) {
  return (
    <div className="rounded-xl bg-slate-950/60 p-4">
      <p className="text-xs text-slate-500">
        {label}
      </p>

      <p className="mt-2 break-words text-sm font-medium text-slate-200">
        {value ?? "Not available"}
      </p>
    </div>
  );
}

function formatDate(value) {
  if (!value) return "Not recorded";

  const date = new Date(value);

  return Number.isNaN(date.getTime())
    ? "Not recorded"
    : date.toLocaleString();
}

function TestPlan({ plan }) {
  if (!plan) return null;

  return (
    <details className="rounded-xl border border-slate-700 bg-slate-950/40 p-4">
      <summary className="cursor-pointer font-medium text-slate-200">
        View validated test plan
      </summary>

      <div className="mt-4 space-y-4">
        <h3 className="font-semibold text-white">
          {plan.name}
        </h3>

        <p className="text-sm text-slate-400">
          {plan.description}
        </p>

        {plan.tests?.map((test) => (
          <article
            key={test.test_id}
            className="rounded-xl border border-slate-800 p-4"
          >
            <h4 className="font-medium text-teal-300">
              {test.name}
            </h4>

            <p className="mt-2 text-sm text-slate-400">
              {test.description}
            </p>

            <p className="mt-2 text-sm text-slate-300">
              {test.expected_behavior}
            </p>

            <ol className="mt-4 list-decimal space-y-3 pl-5">
              {test.steps?.map((step) => (
                <li
                  key={step.step_id}
                  className="text-sm text-slate-400"
                >
                  <span className="mr-2 rounded bg-slate-800 px-2 py-1 text-xs text-teal-300">
                    {step.action}
                  </span>

                  {step.description}
                </li>
              ))}
            </ol>
          </article>
        ))}

        <p className="text-xs text-slate-500">
          Form input values are omitted from this
          presentation.
        </p>
      </div>
    </details>
  );
}

export default function ReportDetails({
  report,
  onLoadSaved,
  onOpenOriginal,
  loading = false,
  disabled = false,
}) {
  if (!report) return null;

  const isRegression =
    report.scan_type === "regression" ||
    Boolean(report.comparison);

  const model =
    report.planning?.model ||
    report.ai_model ||
    "Not recorded";

  return (
    <section
      className="space-y-5 rounded-2xl border border-slate-800 bg-slate-900/60 p-5"
      data-testid="report-details"
    >
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <p className="mb-2 text-xs font-medium uppercase tracking-wider text-teal-400">
            {isRegression
              ? "Regression report"
              : "Initial scan report"}
          </p>

          <h2 className="text-xl font-semibold text-white">
            Website Test Report
          </h2>

          <p className="mt-2 break-all text-sm text-slate-400">
            {report.target_url}
          </p>
        </div>

        <span
          className={`rounded-full px-3 py-1 text-xs ${
            report.persisted
              ? "bg-emerald-500/15 text-emerald-300"
              : "bg-amber-500/15 text-amber-300"
          }`}
        >
          {report.persisted
            ? "Saved report"
            : "Not saved"}
        </span>
      </div>

      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <Metadata
          label="Workflow status"
          value={report.status}
        />

        <Metadata
          label="AI planning model"
          value={model}
        />

        <Metadata
          label="Execution date"
          value={formatDate(report.created_at)}
        />

        <Metadata
          label="Total duration"
          value={
            typeof report.duration_ms === "number"
              ? `${(report.duration_ms / 1000).toFixed(2)} seconds`
              : "Not recorded"
          }
        />
      </div>

      <div className="space-y-3 rounded-xl bg-slate-950/60 p-4">
        <div>
          <p className="text-xs text-slate-500">
            Scan ID
          </p>

          <code className="break-all text-xs text-slate-300">
            {report.scan_id}
          </code>
        </div>

        {report.plan_hash && (
          <div>
            <p className="text-xs text-slate-500">
              Test plan SHA-256
            </p>

            <code className="break-all text-xs text-teal-300">
              {report.plan_hash}
            </code>
          </div>
        )}

        {report.parent_scan_id && (
          <div>
            <p className="text-xs text-slate-500">
              Original scan ID
            </p>

            <code className="break-all text-xs text-slate-300">
              {report.parent_scan_id}
            </code>
          </div>
        )}
      </div>

      {report.storage_warning && (
        <p
          role="alert"
          className="rounded-xl border border-amber-900 bg-amber-950/30 p-4 text-sm text-amber-300"
        >
          {report.storage_warning}
        </p>
      )}

      {report.persisted && !report.plan && (
        <button
          type="button"
          disabled={loading || disabled}
          onClick={() => onLoadSaved(report.scan_id)}
          className="rounded-lg border border-teal-800 px-4 py-2 text-sm text-teal-300 hover:bg-teal-950 disabled:opacity-50"
        >
          {loading
            ? "Loading saved report..."
            : "Load saved test plan"}
        </button>
      )}

      {report.parent_scan_id && (
        <button
          type="button"
          disabled={loading || disabled}
          onClick={() =>
            onOpenOriginal(report.parent_scan_id)
          }
          className="rounded-lg border border-slate-700 px-4 py-2 text-sm text-slate-300 hover:bg-slate-800 disabled:opacity-50"
        >
          Open original report
        </button>
      )}

      <TestPlan plan={report.plan} />
    </section>
  );
}
