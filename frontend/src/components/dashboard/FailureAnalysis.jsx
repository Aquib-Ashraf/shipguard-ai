
const severityStyles = {
  critical: "bg-red-500/15 text-red-300",
  high: "bg-orange-500/15 text-orange-300",
  medium: "bg-amber-500/15 text-amber-300",
  low: "bg-blue-500/15 text-blue-300",
};

const assessmentStyles = {
  likely_application_defect: {
    label: "Likely application defect",
    style: "text-red-300",
  },
  likely_test_issue: {
    label: "Likely test issue",
    style: "text-amber-300",
  },
  uncertain: {
    label: "Uncertain",
    style: "text-slate-300",
  },
};

function AnalysisField({ title, children }) {
  return (
    <div>
      <h4 className="mb-1 text-sm font-semibold text-slate-300">
        {title}
      </h4>

      <p className="whitespace-pre-wrap break-words text-sm leading-relaxed text-slate-400">
        {children}
      </p>
    </div>
  );
}

export default function FailureAnalysis({ analysis }) {
  if (!analysis) return null;

  return (
    <section
      className="space-y-4 rounded-2xl border border-slate-800 bg-slate-900/60 p-5"
      data-testid="failure-analysis"
    >
      <div>
        <h2 className="text-xl font-semibold text-white">
          AI Failure Analysis
        </h2>

        <p className="mt-1 text-sm text-slate-400">
          Evidence-based explanations and suggested
          corrections.
        </p>
      </div>

      {analysis.status === "skipped" && (
        <div className="rounded-xl border border-teal-900 bg-teal-950/40 p-4 text-sm text-teal-300">
          {analysis.message ||
            "No confirmed assertion failures require analysis."}
        </div>
      )}

      {analysis.status === "unavailable" && (
        <div className="rounded-xl border border-amber-900 bg-amber-950/30 p-4 text-sm text-amber-300">
          {analysis.message ||
            "AI analysis is unavailable."}

          <p className="mt-2">
            Original browser test results remain valid.
          </p>
        </div>
      )}

      {analysis.status === "completed" && (
        <>
          <div className="flex flex-wrap gap-4 text-xs text-slate-400">
            <span>Model: {analysis.model}</span>

            <span>
              Analyzed failures:{" "}
              {analysis.eligible_failure_count}
            </span>

            <span>
              {(analysis.duration_ms / 1000).toFixed(2)}s
            </span>
          </div>

          {analysis.analyses.map((item) => {
            const assessment =
              assessmentStyles[item.assessment] ||
              assessmentStyles.uncertain;

            return (
              <article
                key={item.test_id}
                className="space-y-4 rounded-xl border border-slate-700 bg-slate-950/60 p-5"
              >
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <h3 className="font-semibold text-white">
                    {item.bug_title}
                  </h3>

                  <span
                    className={`rounded-full px-3 py-1 text-xs font-medium uppercase ${
                      severityStyles[item.severity] ||
                      "bg-slate-800 text-slate-300"
                    }`}
                  >
                    {item.severity}
                  </span>
                </div>

                <div className="flex flex-wrap gap-3 text-xs">
                  <span className="text-slate-400">
                    {item.category}
                  </span>

                  <span className={assessment.style}>
                    {assessment.label}
                  </span>
                </div>

                <p className="break-all text-xs text-slate-500">
                  Test ID: {item.test_id}
                </p>

                <AnalysisField title="Observed behavior">
                  {item.observed_behavior}
                </AnalysisField>

                <AnalysisField title="Failure explanation">
                  {item.failure_explanation}
                </AnalysisField>

                <AnalysisField title="Possible root cause — hypothesis">
                  {item.possible_root_cause}
                </AnalysisField>

                <div className="rounded-lg border border-teal-900 bg-teal-950/20 p-4">
                  <AnalysisField title="Suggested correction">
                    {item.suggested_fix}
                  </AnalysisField>
                </div>

                <div>
                  <h4 className="mb-2 text-sm font-semibold text-slate-300">
                    Reproduction steps
                  </h4>

                  <ol className="list-decimal space-y-2 pl-5 text-sm text-slate-400">
                    {item.reproduction_steps.map(
                      (step, index) => (
                        <li key={index}>{step}</li>
                      )
                    )}
                  </ol>
                </div>

                <AnalysisField title="Limitations">
                  {item.limitations}
                </AnalysisField>
              </article>
            );
          })}

          <p className="text-xs leading-relaxed text-slate-500">
            AI assessments are advisory. Source code
            was not inspected. A failed assertion does
            not necessarily indicate an application
            defect.
          </p>
        </>
      )}
    </section>
  );
}
