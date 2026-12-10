
const transitionStyles = {
  fixed: {
    label: "Fixed",
    color: "text-emerald-400",
  },
  still_failing: {
    label: "Still failing",
    color: "text-red-400",
  },
  regression: {
    label: "New failure",
    color: "text-red-400",
  },
  still_passing: {
    label: "Still passing",
    color: "text-teal-400",
  },
  unresolved: {
    label: "Unresolved",
    color: "text-amber-400",
  },
};

function Metric({ label, value, color }) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-950/60 p-4">
      <p className="text-xs text-slate-400">
        {label}
      </p>

      <p className={`mt-2 text-2xl font-semibold ${color}`}>
        {value}
      </p>
    </div>
  );
}

export default function RegressionResults({ report }) {
  const comparison = report?.comparison;

  if (!comparison) return null;

  return (
    <section
      className="space-y-5 rounded-2xl border border-slate-800 bg-slate-900/60 p-5"
      data-testid="regression-results"
    >
      <div>
        <h2 className="text-xl font-semibold text-white">
          Regression Comparison
        </h2>

        <p className="mt-1 text-sm text-slate-400">
          Original and current execution outcomes.
        </p>
      </div>

      {report.plan_reused === true && (
        <div className="rounded-lg border border-teal-900 bg-teal-950/30 p-3 text-sm text-teal-300">
          Original validated test plan reused.
        </div>
      )}

      <div className="grid gap-3 sm:grid-cols-2">
        <div className="rounded-xl bg-slate-950/60 p-4">
          <h3 className="mb-3 font-medium text-slate-300">
            Original execution
          </h3>

          <p className="text-emerald-400">
            {comparison.original_passed} passed
          </p>

          <p className="text-red-400">
            {comparison.original_failed} failed
          </p>
        </div>

        <div className="rounded-xl bg-slate-950/60 p-4">
          <h3 className="mb-3 font-medium text-slate-300">
            Regression execution
          </h3>

          <p className="text-emerald-400">
            {comparison.regression_passed} passed
          </p>

          <p className="text-red-400">
            {comparison.regression_failed} failed
          </p>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-3 lg:grid-cols-5">
        <Metric
          label="Fixed"
          value={comparison.fixed}
          color="text-emerald-400"
        />

        <Metric
          label="New failures"
          value={comparison.newly_failed}
          color="text-red-400"
        />

        <Metric
          label="Still failing"
          value={comparison.remaining_failures}
          color="text-red-400"
        />

        <Metric
          label="Still passing"
          value={comparison.still_passing}
          color="text-teal-400"
        />

        <Metric
          label="Unresolved"
          value={comparison.unresolved}
          color="text-amber-400"
        />
      </div>

      {comparison.unresolved > 0 && (
        <div className="rounded-lg border border-amber-900 bg-amber-950/30 p-4 text-sm text-amber-300">
          Some test outcomes could not be reliably
          compared. Unresolved tests are not counted
          as fixed or newly failing.
        </div>
      )}

      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-slate-700 text-slate-400">
            <tr>
              <th className="p-3">Test</th>
              <th className="p-3">Original</th>
              <th className="p-3">Current</th>
              <th className="p-3">Change</th>
            </tr>
          </thead>

          <tbody>
            {comparison.transitions.map((item) => {
              const transition =
                transitionStyles[item.classification] ||
                transitionStyles.unresolved;

              return (
                <tr
                  key={item.test_id}
                  className="border-b border-slate-800"
                >
                  <td className="p-3 text-slate-200">
                    {item.test_name}
                  </td>

                  <td className="p-3 text-xs text-slate-400">
                    {item.original_status}
                  </td>

                  <td className="p-3 text-xs text-slate-400">
                    {item.regression_status}
                  </td>

                  <td className={`p-3 ${transition.color}`}>
                    {transition.label}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>

      {report.plan_hash && (
        <div className="rounded-lg bg-slate-950 p-3">
          <p className="mb-1 text-xs text-slate-400">
            Test plan SHA-256
          </p>

          <code className="break-all text-xs text-teal-300">
            {report.plan_hash}
          </code>
        </div>
      )}
    </section>
  );
}
