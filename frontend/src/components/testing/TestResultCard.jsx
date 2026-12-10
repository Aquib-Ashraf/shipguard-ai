import { useState } from "react";

import ExecutionStatus from "./ExecutionStatus";
import StepResult from "./StepResult";

import FailureEvidence, {
  BrowserErrors,
} from "./FailureEvidence";

export default function TestResultCard({ test }) {
  const [expanded, setExpanded] = useState(false);

  const border =
    test.status === "FAILED"
      ? "border-red-500/25"
      : "border-slate-700";

  const panelId = `test-details-${test.test_id}`;

  return (
    <article
      className={`overflow-hidden rounded-xl border bg-slate-900/60 ${border}`}
      data-testid="test-result-card"
      data-test-id={test.test_id}
      data-status={test.status}
    >
      <button
        type="button"
        onClick={() => setExpanded((value) => !value)}
        aria-expanded={expanded}
        aria-controls={panelId}
        className="flex w-full items-center justify-between gap-3 p-4 text-left transition hover:bg-slate-800/50"
      >
        <div className="min-w-0">
          <p className="text-xs text-slate-500">
            {test.test_id}
          </p>

          <h3 className="mt-1 text-sm font-semibold text-white">
            {test.name}
          </h3>

          <p className="mt-1 text-xs text-slate-400">
            {test.steps.length} steps · {test.duration_ms} ms
          </p>
        </div>

        <div className="flex shrink-0 items-center gap-2">
          <ExecutionStatus status={test.status} />

          <span
            aria-hidden="true"
            className="text-slate-400"
          >
            {expanded ? "−" : "+"}
          </span>
        </div>
      </button>

      {expanded && (
        <div
          id={panelId}
          className="space-y-4 border-t border-slate-800 p-4"
        >
          <div>
            <p className="text-sm text-slate-300">
              {test.description}
            </p>

            <p className="mt-2 text-xs text-slate-400">
              Expected behavior: {test.expected_behavior}
            </p>
          </div>

          <section className="space-y-2">
            <h4 className="text-sm font-semibold text-white">
              Execution steps
            </h4>

            {test.steps.map((step, index) => (
              <StepResult
                key={step.step_id}
                step={step}
                index={index}
              />
            ))}
          </section>

          {test.failure ? (
            <FailureEvidence evidence={test.failure} />
          ) : (
            <BrowserErrors
              javascriptErrors={test.javascript_errors}
              networkErrors={test.network_errors}
            />
          )}
        </div>
      )}
    </article>
  );
}
