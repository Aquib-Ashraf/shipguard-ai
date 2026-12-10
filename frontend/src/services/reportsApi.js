
const API_BASE_URL = (
  (import.meta.env.VITE_API_BASE_URL ??
    (import.meta.env.PROD ? "" : "http://127.0.0.1:8000"))
).replace(/\/+$/, "");

export class ReportsApiError extends Error {
  constructor(message, code = "request_failed") {
    super(message);
    this.name = "ReportsApiError";
    this.code = code;
  }
}

async function request(
  path,
  options = {},
  timeoutMs = 30000
) {
  const controller = new AbortController();

  const timeout = setTimeout(
    () => controller.abort(),
    timeoutMs
  );

  const externalSignal = options.signal;

  const abort = () => controller.abort();

  if (externalSignal?.aborted) {
    controller.abort();
  }

  externalSignal?.addEventListener("abort", abort);

  try {
    const response = await fetch(
      `${API_BASE_URL}${path}`,
      {
        ...options,
        signal: controller.signal,
        cache: "no-store",
        headers: {
          Accept: "application/json",
          ...(options.body
            ? { "Content-Type": "application/json" }
            : {}),
          ...options.headers,
        },
      }
    );

    const data = await response.json().catch(
      () => null
    );

    if (!response.ok) {
      const detail = data?.detail;

      const message =
        typeof detail === "string"
          ? detail
          : detail?.message ||
            data?.error?.message ||
            `Request failed (HTTP ${response.status}).`;

      throw new ReportsApiError(
        message,
        detail?.code ||
          data?.error?.code ||
          `http_${response.status}`
      );
    }

    if (!data || typeof data !== "object") {
      throw new ReportsApiError(
        "The server returned an invalid response.",
        "invalid_response"
      );
    }

    return data;
  } catch (error) {
    if (error instanceof ReportsApiError) {
      throw error;
    }

    if (error.name === "AbortError") {
      throw new ReportsApiError(
        "The request was cancelled or timed out.",
        "request_aborted"
      );
    }

    throw new ReportsApiError(
      "Unable to connect to the ShipGuard backend.",
      "connection_failed"
    );
  } finally {
    clearTimeout(timeout);

    externalSignal?.removeEventListener(
      "abort",
      abort
    );
  }
}

export async function listScans(
  limit = 20,
  offset = 0,
  signal
) {
  const params = new URLSearchParams({
    limit: String(limit),
    offset: String(offset),
  });

  const data = await request(
    `/api/scans?${params}`,
    { signal }
  );

  if (!Array.isArray(data.items)) {
    throw new ReportsApiError(
      "Invalid scan history response."
    );
  }

  return data.items;
}

function normalizeReport(data) {
  if (!data.report) {
    return data;
  }

  return {
    ...data.report,
    scan_id: data.scan_id,
    scan_type: data.scan_type,
    parent_scan_id: data.parent_scan_id,
    target_url: data.target_url,
    created_at: data.created_at,
    ai_model: data.ai_model,
    plan_hash: data.plan_hash,
    plan: data.plan,
    persisted: true,
  };
}

export async function getScan(scanId, signal) {
  if (!/^[a-f0-9]{32}$/.test(scanId)) {
    throw new ReportsApiError("Invalid scan ID.");
  }

  const data = await request(
    `/api/scans/${scanId}`,
    { signal }
  );

  if (data.scan_id !== scanId) {
    throw new ReportsApiError(
      "The returned report does not match the requested scan."
    );
  }

  return normalizeReport(data);
}

export async function runRegression(
  originalScanId,
  url,
  signal
) {
  const data = await request(
    "/api/regression",
    {
      method: "POST",
      signal,
      body: JSON.stringify({
        original_scan_id: originalScanId,
        url: url.trim(),
      }),
    },
    1400000
  );

  const report = normalizeReport(data);

  if (
    !report.scan_id ||
    !report.execution ||
    !report.comparison
  ) {
    throw new ReportsApiError(
      "Invalid regression response."
    );
  }

  return report;
}
