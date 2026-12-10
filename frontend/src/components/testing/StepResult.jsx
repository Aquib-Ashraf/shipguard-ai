import ExecutionStatus from "./ExecutionStatus";

import { formatEvidenceValue } from "../../utils/formatEvidenceValue";

export default function StepResult({ step, index }) {
  return (
    <div
      className="space-y-2 rounded-lg border border-slate-800 bg-slate-950/50 p-3"
      data-testid="execution-step"
    >
      <div className="flex flex-wrap items-center justify-between gap-2">
        <p className="text-sm font-medium text-slate-200">
          {index + 1}. {step.description}
        </p>

        <ExecutionStatus status={step.status} />
      </div>

      <p className="text-xs text-slate-500">
        {step.action} · {step.duration_ms} ms
      </p>

      {(step.expected != null || step.actual != null) && (
        <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
          <Value label="Expected" value={step.expected} />
          <Value label="Actual" value={step.actual} />
        </div>
      )}

      {step.selector && (
        <p className="break-all text-xs text-slate-400">
          Selector: {step.selector.strategy}:
          {step.selector.value}
        </p>
      )}

      {step.error && (
        <p className="break-words text-xs text-amber-300">
          {step.error.code}: {step.error.message}
        </p>
      )}
    </div>
  );
}

function Value({ label, value }) {
  return (
    <div className="rounded-md bg-slate-900 p-2">
      <p className="text-xs text-slate-500">{label}</p>

      <p className="mt-1 break-all text-sm text-slate-200">
        {formatEvidenceValue(value)}
      </p>
    </div>
  );
}
