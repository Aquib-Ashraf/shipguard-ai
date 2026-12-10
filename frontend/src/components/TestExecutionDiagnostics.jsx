import { getDemoTarget } from "../utils/demoTargets";
import { useState } from "react";

import useTestExecution from "../hooks/useTestExecution";

import ExecutionSummary from "./testing/ExecutionSummary";
import TestResultCard from "./testing/TestResultCard";

const ENVIRONMENTS = [
  {
    id: "buggy",
    name: "Buggy DemoShop",
    description: "Storefront with controlled defects",
    url: getDemoTarget("buggy"),
  },
  {
    id: "fixed",
    name: "Fixed DemoShop",
    description: "Storefront with corrected behavior",
    url: getDemoTarget("fixed"),
  },
];

export default function TestExecutionDiagnostics() {
  const [selected, setSelected] = useState("buggy");
  const [filter, setFilter] = useState("ALL");

  const {
    result,
    error,
    loading,
    stage,
    runSuite,
    reset,
  } = useTestExecution();

  const environment = ENVIRONMENTS.find(
    (item) => item.id === selected,
  );

  const visibleResults =
    result?.results.filter(
      (test) =>
        filter === "ALL" || test.status === filter,
    ) || [];

  function selectEnvironment(id) {
    if (loading || selected === id) {
      return;
    }

    setSelected(id);
    setFilter("ALL");
    reset();
  }

  function handleRun() {
    setFilter("ALL");
    runSuite(environment.url);
  }

  return (
    <section
      className="space-y-6 rounded-2xl border border-slate-800 bg-slate-900/50 p-5 sm:p-6"
      data-testid="test-execution-diagnostics"
    >
      <header className="space-y-2">
        <div className="flex flex-wrap items-center gap-3">
          <h2 className="text-xl font-bold text-white">
            Test Execution Diagnostics
          </h2>

          <span className="rounded-full border border-teal-500/20 bg-teal-500/10 px-2.5 py-1 text-xs text-teal-300">
            Development
          </span>
        </div>

        <p className="text-sm text-slate-400">
          Execute the deterministic DemoShop regression
          suite using isolated browser sessions.
        </p>
      </header>

      <div className="space-y-3">
        <h3 className="text-sm font-medium text-slate-300">
          Target environment
        </h3>

        <div className="grid gap-3 sm:grid-cols-2">
          {ENVIRONMENTS.map((item) => (
            <button
              key={item.id}
              type="button"
              disabled={loading}
              aria-pressed={selected === item.id}
              data-testid={`execution-select-${item.id}`}
              onClick={() => selectEnvironment(item.id)}
              className={`rounded-xl border p-4 text-left transition disabled:cursor-not-allowed disabled:opacity-60 ${
                selected === item.id
                  ? "border-teal-500 bg-teal-500/10"
                  : "border-slate-700 bg-slate-950/50 hover:border-slate-500"
              }`}
            >
              <p className="font-semibold text-white">
                {item.name}
              </p>

              <p className="mt-1 text-xs text-slate-400">
                {item.description}
              </p>
            </button>
          ))}
        </div>

        <p className="break-all text-xs text-slate-500">
          Target: {environment.url}
        </p>

        <button
          type="button"
          disabled={loading}
          onClick={handleRun}
          data-testid="run-test-suite"
          className="flex w-full items-center justify-center gap-2 rounded-xl bg-teal-600 px-4 py-3 text-sm font-semibold text-white transition hover:bg-teal-500 disabled:cursor-not-allowed disabled:opacity-60"
        >
          {loading && (
            <span
              aria-hidden="true"
              className="h-4 w-4 animate-spin rounded-full border-2 border-white/30 border-t-white"
            />
          )}

          {loading ? "Running test suite..." : "Run Test Suite"}
        </button>
      </div>

      {loading && (
        <div
          role="status"
          aria-live="polite"
          className="space-y-2 rounded-xl border border-teal-500/20 bg-teal-500/5 p-4"
          data-testid="execution-loading"
        >
          <p className="text-sm font-medium text-teal-300">
            {stage === "loading-plan"
              ? "Retrieving development test plan..."
              : "Executing browser tests..."}
          </p>

          <p className="text-xs text-slate-400">
            Tests run independently in isolated browser
            contexts. Results will appear when execution
            completes.
          </p>

          <div className="h-1 overflow-hidden rounded-full bg-slate-800">
            <div className="h-full w-full animate-pulse rounded-full bg-teal-500" />
          </div>
        </div>
      )}

      {error && (
        <div
          role="alert"
          data-testid="execution-error"
          className="rounded-xl border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-300"
        >
          {error}
        </div>
      )}

      {result && (
        <div
          className="space-y-6"
          data-testid="execution-results"
          key={result.execution_id}
        >
          {result.error && (
            <div
              role="alert"
              className="rounded-xl border border-amber-500/30 bg-amber-500/10 p-4 text-sm text-amber-300"
            >
              {result.error.message}
            </div>
          )}

          <ExecutionSummary result={result} />

          <div className="flex flex-wrap items-center justify-between gap-3">
            <h3 className="font-semibold text-white">
              Test results
            </h3>

            <select
              aria-label="Filter test results"
              data-testid="execution-filter"
              value={filter}
              onChange={(event) => setFilter(event.target.value)}
              className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-200"
            >
              <option value="ALL">All results</option>
              <option value="PASSED">Passed</option>
              <option value="FAILED">Failed</option>
              <option value="INVALID_TEST">Invalid tests</option>
              <option value="ERROR">Errors</option>
              <option value="INCONCLUSIVE">Inconclusive</option>
              <option value="SKIPPED">Skipped</option>
            </select>
          </div>

          <div className="space-y-3">
            {visibleResults.map((test) => (
              <TestResultCard
                key={test.test_id}
                test={test}
              />
            ))}

            {visibleResults.length === 0 && (
              <p className="rounded-lg border border-slate-800 p-4 text-sm text-slate-400">
                No tests match the selected filter.
              </p>
            )}
          </div>
        </div>
      )}

      {!result && !loading && !error && (
        <div className="rounded-xl border border-dashed border-slate-700 p-6 text-center text-sm text-slate-500">
          Select a target environment and run the suite
          to view browser execution results.
        </div>
      )}
    </section>
  );
}
