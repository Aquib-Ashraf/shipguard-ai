const METRICS = [
  ["passed", "Passed", "text-emerald-400", "bg-emerald-500"],
  ["failed", "Failed", "text-red-400", "bg-red-500"],
  ["invalid", "Invalid", "text-amber-400", "bg-amber-500"],
  ["errors", "Errors", "text-orange-400", "bg-orange-500"],
  ["inconclusive", "Inconclusive", "text-blue-400", "bg-blue-500"],
  ["skipped", "Skipped", "text-slate-400", "bg-slate-500"],
];

export default function ExecutionSummary({ result }) {
  const { summary } = result;

  const passRate =
    summary.total > 0
      ? Math.round(
          (summary.passed / summary.total) * 100,
        )
      : 0;

  return (
    <section
      className="space-y-4"
      data-testid="execution-summary"
    >
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <Metric label="Total tests" value={summary.total} />
        <Metric
          label="Passed"
          value={summary.passed}
          color="text-emerald-400"
          testId="execution-passed"
        />
        <Metric
          label="Failed"
          value={summary.failed}
          color="text-red-400"
          testId="execution-failed"
        />
        <Metric
          label="Pass rate"
          value={`${passRate}%`}
          testId="execution-pass-rate"
        />
      </div>

      <div
        className="flex h-3 overflow-hidden rounded-full bg-slate-800"
        aria-label={`Pass rate ${passRate} percent`}
      >
        {METRICS.map(([key, label, , background]) => (
          <div
            key={key}
            title={`${label}: ${summary[key]}`}
            className={background}
            style={{
              width: `${
                summary.total
                  ? (summary[key] / summary.total) * 100
                  : 0
              }%`,
            }}
          />
        ))}
      </div>

      <div className="grid grid-cols-2 gap-2 sm:grid-cols-3">
        {METRICS.map(([key, label, color]) => (
          <div
            key={key}
            className="flex justify-between rounded-lg bg-slate-950/50 px-3 py-2 text-xs"
          >
            <span className="text-slate-400">
              {label}
            </span>

            <span className={color}>
              {summary[key]}
            </span>
          </div>
        ))}
      </div>

      <div className="space-y-1 break-all text-xs text-slate-400">
        <p>Target: {result.target_url}</p>
        <p>Execution ID: {result.execution_id}</p>
        <p>
          Duration: {(result.duration_ms / 1000).toFixed(2)}s
        </p>
      </div>
    </section>
  );
}

function Metric({
  label,
  value,
  color = "text-white",
  testId,
}) {
  return (
    <div className="rounded-xl border border-slate-700 bg-slate-950/60 p-4">
      <p className="text-xs text-slate-400">{label}</p>

      <p
        className={`mt-2 text-2xl font-bold ${color}`}
        data-testid={testId}
      >
        {value}
      </p>
    </div>
  );
}
