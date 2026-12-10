const STATUS_STYLES = {
  PASSED: "border-emerald-500/30 bg-emerald-500/10 text-emerald-400",
  FAILED: "border-red-500/30 bg-red-500/10 text-red-400",
  INVALID_TEST: "border-amber-500/30 bg-amber-500/10 text-amber-400",
  ERROR: "border-orange-500/30 bg-orange-500/10 text-orange-400",
  INCONCLUSIVE: "border-blue-500/30 bg-blue-500/10 text-blue-400",
  SKIPPED: "border-slate-600 bg-slate-800 text-slate-400",
};

export default function ExecutionStatus({ status }) {
  const style =
    STATUS_STYLES[status] ||
    STATUS_STYLES.INCONCLUSIVE;

  return (
    <span
      className={`inline-flex items-center rounded-full border px-2.5 py-1 text-xs font-semibold ${style}`}
      data-testid="execution-status"
    >
      {status || "UNKNOWN"}
    </span>
  );
}
