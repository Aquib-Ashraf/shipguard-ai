const API_BASE_URL = (
  (import.meta.env.VITE_API_BASE_URL ??
    (import.meta.env.PROD ? "" : "http://127.0.0.1:8000"))
).replace(/\/+$/, "");

const REQUEST_TIMEOUT_MS = 660000;

const VALID_STATUSES = new Set([
  "PASSED",
  "FAILED",
  "INVALID_TEST",
  "ERROR",
  "INCONCLUSIVE",
  "SKIPPED",
]);

async function requestJson(path, options = {}) {
  const controller = new AbortController();

  const timeout = setTimeout(
    () => controller.abort(),
    REQUEST_TIMEOUT_MS,
  );

  try {
    const response = await fetch(
      `${API_BASE_URL}${path}`,
      {
        ...options,
        cache: "no-store",
        signal: controller.signal,
      },
    );

    const data = await response.json().catch(() => null);

    if (!response.ok) {
      const detail = data?.detail;

      const message =
        typeof detail?.message === "string"
          ? detail.message
          : response.status === 422
            ? "The submitted test plan is invalid."
            : `Request failed with HTTP ${response.status}.`;

      throw new Error(message);
    }

    if (!data || typeof data !== "object") {
      throw new Error("Invalid response from the backend.");
    }

    return data;
  } catch (error) {
    if (error.name === "AbortError") {
      throw new Error(
        "The request exceeded the frontend timeout.",
        { cause: error },
      );
    }

    if (error instanceof TypeError) {
      throw new Error(
        "Unable to connect to the execution backend.",
        { cause: error },
      );
    }

    throw error;
  } finally {
    clearTimeout(timeout);
  }
}

export async function fetchDemoTestPlan() {
  const plan = await requestJson(
    "/api/dev/demoshop-test-plan",
  );

  if (
    typeof plan.plan_id !== "string" ||
    !Array.isArray(plan.tests) ||
    plan.tests.length === 0
  ) {
    throw new Error("Invalid development test plan.");
  }

  return plan;
}

function validateExecutionResponse(data, plan, targetUrl) {
  const summary = data.summary;

  const keys = [
    "passed",
    "failed",
    "invalid",
    "errors",
    "inconclusive",
    "skipped",
  ];

  if (
    typeof data.execution_id !== "string" ||
    data.plan_id !== plan.plan_id ||
    data.target_url !== targetUrl ||
    !Number.isInteger(data.duration_ms) ||
    data.duration_ms < 0 ||
    !summary ||
    !Number.isInteger(summary.total) ||
    summary.total !== plan.tests.length ||
    !Array.isArray(data.results) ||
    data.results.length !== summary.total
  ) {
    throw new Error("Invalid execution response.");
  }

  if (
    keys.some(
      (key) =>
        !Number.isInteger(summary[key]) ||
        summary[key] < 0,
    )
  ) {
    throw new Error("Invalid execution statistics.");
  }

  const counts = {
    passed: 0,
    failed: 0,
    invalid: 0,
    errors: 0,
    inconclusive: 0,
    skipped: 0,
  };

  const statusKeys = {
    PASSED: "passed",
    FAILED: "failed",
    INVALID_TEST: "invalid",
    ERROR: "errors",
    INCONCLUSIVE: "inconclusive",
    SKIPPED: "skipped",
  };

  const seen = new Set();
  const expectedIds = new Set(
    plan.tests.map((test) => test.test_id),
  );

  for (const result of data.results) {
    if (
      !VALID_STATUSES.has(result.status) ||
      !expectedIds.has(result.test_id) ||
      seen.has(result.test_id) ||
      !Array.isArray(result.steps) ||
      typeof result.name !== "string"
    ) {
      throw new Error("Invalid individual test result.");
    }

    seen.add(result.test_id);

    counts[statusKeys[result.status]] += 1;
  }

  if (keys.some((key) => counts[key] !== summary[key])) {
    throw new Error("Inconsistent execution statistics.");
  }

  return data;
}

export async function executeTestPlan(targetUrl, plan) {
  const result = await requestJson(
    "/api/execute-tests",
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        url: targetUrl,
        plan,
      }),
    },
  );

  return validateExecutionResponse(
    result,
    plan,
    targetUrl,
  );
}

export function getEvidenceImageUrl(path) {
  if (
    typeof path !== "string" ||
    !/^\/artifacts\/screenshots\/test-failure-[A-Za-z0-9-]+\.png$/.test(
      path,
    )
  ) {
    return null;
  }

  return `${API_BASE_URL}${path}`;
}
