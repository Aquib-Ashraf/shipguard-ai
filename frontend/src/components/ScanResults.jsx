import { useState } from "react";
import { getScanScreenshotUrl } from "../services/scanApi";

const STATUS_COLORS = {
  PASSED: "text-emerald-400",
  FAILED: "text-red-400",
  INVALID_TEST: "text-amber-400",
  ERROR: "text-red-400",
  INCONCLUSIVE: "text-amber-400",
  SKIPPED: "text-slate-400",
  completed: "text-emerald-400",
  partial: "text-amber-400",
  error: "text-red-400",
  skipped: "text-slate-500",
};

const SUMMARY_FIELDS = [
  ["total", "Total tests", "text-white"],
  ["passed", "Passed", "text-emerald-400"],
  ["failed", "Failed", "text-red-400"],
  ["invalid", "Invalid", "text-amber-400"],
  ["errors", "Errors", "text-red-400"],
  ["inconclusive", "Inconclusive", "text-amber-400"],
  ["skipped", "Skipped", "text-slate-400"],
];

const STAGE_NAMES = {
  validation: "Target validation",
  discovery: "Website discovery",
  planning: "AI test planning",
  execution: "Browser execution",
};

function duration(ms) {
  return `${((ms || 0) / 1000).toFixed(2)}s`;
}

function formatValue(value) {
  if (value === null || value === undefined) {
    return "Not available";
  }

  return typeof value === "object"
    ? JSON.stringify(value)
    : String(value);
}

function StatusText({ status }) {
  return (
    <span
      className={`text-xs font-semibold uppercase ${
        STATUS_COLORS[status] || "text-slate-400"
      }`}
    >
      {status}
    </span>
  );
}

function Screenshot({ path }) {
  const [failed, setFailed] = useState(false);
  const url = getScanScreenshotUrl(path);

  if (!url || failed) {
    return (
      <p className="text-sm text-slate-500">
        Screenshot unavailable.
      </p>
    );
  }

  return (
    <a
      href={url}
      target="_blank"
      rel="noopener noreferrer"
      className="block overflow-hidden rounded-xl border border-slate-700"
    >
      <img
        src={url}
        alt="Browser screenshot captured at test failure"
        loading="lazy"
        onError={() => setFailed(true)}
        className="max-h-[500px] w-full object-contain"
      />
    </a>
  );
}

function EvidenceList({ title, items = [] }) {
  return (
    <div className="rounded-lg bg-slate-950 p-3">
      <h4 className="text-sm font-medium text-slate-200">
        {title} ({items.length})
      </h4>

      {items.length === 0 ? (
        <p className="mt-2 text-xs text-slate-500">
          None recorded.
        </p>
      ) : (
        <ul className="mt-2 max-h-48 space-y-2 overflow-auto">
          {items.map((item, index) => (
            <li
              key={index}
              className="break-all text-xs text-amber-300"
            >
              {formatValue(item)}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

function TestCard({ test }) {
  const failure = test.failure;

  return (
    <details
      data-testid="scan-test-result"
      className="rounded-xl border border-slate-800 bg-slate-950 p-4"
    >
      <summary className="cursor-pointer">
        <div className="inline-flex w-[95%] flex-wrap items-center justify-between gap-3">
          <div className="min-w-0">
            <h3 className="break-words font-medium text-white">
              {test.name}
            </h3>

            <p className="mt-1 text-xs text-slate-500">
              {test.test_id} · {duration(test.duration_ms)}
            </p>
          </div>

          <StatusText status={test.status} />
        </div>
      </summary>

      <div className="mt-4 space-y-4">
        <p className="text-sm text-slate-400">
          {test.description}
        </p>

        <div className="rounded-lg bg-slate-900 p-3">
          <h4 className="text-sm font-medium text-white">
            Expected behavior
          </h4>

          <p className="mt-2 break-words text-sm text-slate-300">
            {test.expected_behavior}
          </p>
        </div>

        {failure && (
          <div className="space-y-4 rounded-xl border border-red-900/60 bg-red-950/20 p-4">
            <h4 className="font-semibold text-red-400">
              Failure evidence
            </h4>

            <p className="break-words text-sm text-slate-300">
              {failure.reason?.message}
            </p>

            <div className="grid gap-3 sm:grid-cols-2">
              <div className="rounded-lg bg-slate-950 p-3">
                <p className="text-xs text-slate-500">
                  Expected
                </p>
                <p className="mt-2 break-all text-sm text-emerald-300">
                  {formatValue(failure.expected)}
                </p>
              </div>

              <div className="rounded-lg bg-slate-950 p-3">
                <p className="text-xs text-slate-500">
                  Actual
                </p>
                <p className="mt-2 break-all text-sm text-red-300">
                  {formatValue(failure.actual)}
                </p>
              </div>
            </div>

            <p className="break-all text-xs text-slate-400">
              Failed step: {failure.failed_step_id || "Unknown"}
            </p>

            <p className="break-all text-xs text-slate-400">
              Page: {failure.page_url || "Unavailable"}
            </p>

            <Screenshot
              key={failure.screenshot_url}
              path={failure.screenshot_url}
            />
          </div>
        )}

        <div>
          <h4 className="mb-3 text-sm font-semibold text-white">
            Executed steps
          </h4>

          <div className="space-y-2">
            {(test.steps || []).map((step) => (
              <div
                key={step.step_id}
                className="rounded-lg border border-slate-800 p-3"
              >
                <div className="flex flex-wrap justify-between gap-2">
                  <span className="text-sm text-slate-200">
                    {step.description}
                  </span>

                  <StatusText status={step.status} />
                </div>

                <p className="mt-2 text-xs text-slate-500">
                  {step.action} · {duration(step.duration_ms)}
                </p>

                {step.error && (
                  <p className="mt-2 break-words text-xs text-red-300">
                    {step.error.message}
                  </p>
                )}
              </div>
            ))}
          </div>
        </div>

        <div className="grid gap-3 sm:grid-cols-2">
          <EvidenceList
            title="JavaScript errors"
            items={test.javascript_errors}
          />

          <EvidenceList
            title="Network errors"
            items={test.network_errors}
          />
        </div>
      </div>
    </details>
  );
}

export default function ScanResults({
  status,
  result,
  error,
  elapsedSeconds,
}) {
  if (status === "idle") {
    return null;
  }

  if (status === "loading") {
    return (
      <section
        data-testid="scan-loading"
        aria-live="polite"
        aria-busy="true"
        className="rounded-2xl border border-teal-900 bg-slate-900 p-6"
      >
        <div className="flex items-center gap-3">
          <span
            aria-hidden="true"
            className="h-7 w-7 animate-spin rounded-full border-2 border-teal-400 border-t-transparent"
          />

          <h2 className="text-xl font-semibold text-white">
            Automated scan in progress
          </h2>
        </div>

        <p className="mt-4 text-sm text-slate-400">
          ShipGuard AI is inspecting the website, generating
          test cases and executing browser interactions.
        </p>

        <p className="mt-3 font-mono text-sm text-teal-300">
          Elapsed time: {elapsedSeconds}s
        </p>

        <p className="mt-2 text-xs text-slate-500">
          Results will appear when the backend finishes.
          AI generation may take several minutes.
        </p>
      </section>
    );
  }

  const summary = result?.execution?.summary;
  const planning = result?.planning;
  const tests = result?.execution?.results || [];

  return (
    <section
      data-testid="scan-results"
      aria-live="polite"
      className="min-w-0 space-y-6 rounded-2xl border border-slate-800 bg-slate-900 p-5 sm:p-6"
    >
      <div>
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2 className="text-2xl font-semibold text-white">
            Automated scan results
          </h2>

          <StatusText status={status} />
        </div>

        {result && (
          <>
            <p className="mt-3 break-all text-sm text-slate-400">
              {result.target_url}
            </p>

            <p className="mt-2 text-xs text-slate-500">
              Scan ID: {result.scan_id} · Duration:{" "}
              {duration(result.duration_ms)}
            </p>
          </>
        )}
      </div>

      {(error || result?.error) && (
        <div
          role="alert"
          data-testid="scan-error"
          className="rounded-xl border border-amber-900 bg-amber-950/20 p-4"
        >
          <p className="break-words text-sm text-amber-300">
            {error || result.error.message}
          </p>

          {result?.error && (
            <p className="mt-2 text-xs text-slate-400">
              Stage: {result.error.stage} · Code:{" "}
              {result.error.code}
            </p>
          )}
        </div>
      )}

      {summary && (
        <div data-testid="scan-summary">
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
            {SUMMARY_FIELDS.map(([key, label, color]) => (
              <div
                key={key}
                className="rounded-xl border border-slate-800 bg-slate-950 p-4"
              >
                <p className={`text-2xl font-semibold ${color}`}>
                  {summary[key]}
                </p>

                <p className="mt-1 text-xs text-slate-400">
                  {label}
                </p>
              </div>
            ))}
          </div>

          {summary.total > 0 && (
            <div className="mt-4">
              <div className="flex h-3 overflow-hidden rounded-full bg-slate-700">
                {[
                  ["passed", "bg-emerald-500"],
                  ["failed", "bg-red-500"],
                  ["invalid", "bg-amber-500"],
                  ["errors", "bg-orange-600"],
                  ["inconclusive", "bg-yellow-400"],
                  ["skipped", "bg-slate-500"],
                ].map(([key, color]) => (
                  <div
                    key={key}
                    className={color}
                    style={{
                      width: `${100 * summary[key] / summary.total}%`,
                    }}
                  />
                ))}
              </div>

              <p className="mt-2 text-xs text-slate-400">
                {Math.round(
                  100 * summary.passed / summary.total
                )}% of all generated tests passed
              </p>
            </div>
          )}
        </div>
      )}

      {result?.stages && (
        <div className="rounded-xl border border-slate-800 bg-slate-950 p-4">
          <h3 className="mb-4 font-semibold text-white">
            Workflow stages
          </h3>

          <div className="space-y-3">
            {result.stages.map((stage) => (
              <div
                key={stage.stage}
                className="flex flex-wrap items-center justify-between gap-2"
              >
                <span className="text-sm text-slate-300">
                  {STAGE_NAMES[stage.stage] || stage.stage}
                </span>

                <div className="flex items-center gap-3">
                  <span className="text-xs text-slate-500">
                    {duration(stage.duration_ms)}
                  </span>

                  <StatusText status={stage.status} />
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {planning && (
        <div className="rounded-xl border border-slate-800 bg-slate-950 p-4">
          <h3 className="font-semibold text-white">
            AI planning metadata
          </h3>

          <p className="mt-2 text-sm text-teal-300">
            {planning.plan_name}
          </p>

          <div className="mt-4 grid grid-cols-2 gap-4 sm:grid-cols-4">
            {[
              ["Model", planning.model],
              ["Generated tests", planning.generated_test_count],
              ["Attempts", planning.attempts],
              ["Planning time", duration(planning.duration_ms)],
              ["Total tokens", planning.token_usage?.total_tokens],
            ].map(([label, value]) => (
              <div key={label}>
                <p className="text-xs text-slate-500">
                  {label}
                </p>

                <p className="mt-1 break-all text-sm text-slate-200">
                  {value ?? "Unavailable"}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}

      {tests.length > 0 && (
        <div>
          <h3 className="mb-4 text-lg font-semibold text-white">
            Individual test results ({tests.length})
          </h3>

          <div className="space-y-3">
            {tests.map((test) => (
              <TestCard
                key={test.test_id}
                test={test}
              />
            ))}
          </div>
        </div>
      )}
    </section>
  );
}
