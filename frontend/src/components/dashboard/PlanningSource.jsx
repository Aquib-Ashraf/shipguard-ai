const REASONS = {
  gemini_unavailable: "Gemini is temporarily unavailable.",
  gemini_rate_limited: "Gemini API quota or rate limit reached.",
  gemini_timeout: "Gemini did not respond within the time limit.",
};

export default function PlanningSource({ report }) {
  const planning = report?.planning;

  const fallback =
    planning?.source === "deterministic_fallback" ||
    report?.ai_model === "deterministic-fallback";

  if (!planning && !fallback) return null;

  if (fallback) {
    return (
      <section className="rounded-xl border border-amber-800 bg-amber-950/30 p-5">
        <p className="text-xs font-semibold uppercase tracking-wider text-amber-400">
          Planning source
        </p>

        <h3 className="mt-2 text-lg font-semibold text-amber-200">
          Deterministic fallback
        </h3>

        <p className="mt-2 text-sm text-slate-300">
          {REASONS[planning?.fallback_reason] ||
            "This report uses a predefined test plan."}
        </p>

        <p className="mt-2 text-sm text-slate-400">
          Functional tests are executed by Playwright using
          predefined test cases, not AI-generated tests.
          Evidence and regression testing remain available.
        </p>
      </section>
    );
  }

  return (
    <section className="rounded-xl border border-teal-800 bg-teal-950/30 p-5">
      <p className="text-xs font-semibold uppercase tracking-wider text-teal-400">
        Planning source
      </p>

      <h3 className="mt-2 text-lg font-semibold text-teal-200">
        AI-generated test plan
      </h3>

      <p className="mt-2 text-sm text-slate-300">
        Model: {planning?.model || "Gemini"}
      </p>
    </section>
  );
}
