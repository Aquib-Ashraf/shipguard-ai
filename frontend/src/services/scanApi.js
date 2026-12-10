const API_BASE_URL = (
  (import.meta.env.VITE_API_BASE_URL ??
    (import.meta.env.PROD ? "" : "http://127.0.0.1:8000"))
).replace(/\/+$/, "");

const REQUEST_TIMEOUT_MS = 1400000;

export class ScanApiError extends Error {
  constructor(message, code = "scan_failed", result = null) {
    super(message);
    this.name = "ScanApiError";
    this.code = code;
    this.result = result;
  }
}

function isScanResponse(data) {
  return (
    data !== null &&
    typeof data === "object" &&
    typeof data.scan_id === "string" &&
    ["completed", "partial", "error"].includes(data.status) &&
    typeof data.duration_ms === "number" &&
    Array.isArray(data.stages) &&
    data.stages.length === 4 &&
    (
      data.status === "error" ||
      (
        data.execution?.summary &&
        Array.isArray(data.execution?.results)
      )
    )
  );
}

export async function scanWebsite(url, requirements, signal) {
  const controller = new AbortController();

  let timedOut = false;

  const timeout = setTimeout(() => {
    timedOut = true;
    controller.abort();
  }, REQUEST_TIMEOUT_MS);

  const cancelRequest = () => controller.abort();

  signal?.addEventListener("abort", cancelRequest, {
    once: true,
  });

  if (signal?.aborted) {
    controller.abort();
  }

  try {
    const response = await fetch(
      `${API_BASE_URL}/api/scan`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Accept: "application/json",
        },
        body: JSON.stringify({
          url: url.trim(),
          requirements: requirements?.trim() || null,
        }),
        cache: "no-store",
        signal: controller.signal,
      }
    );

    let data;

    try {
      data = await response.json();
    } catch {
      throw new ScanApiError(
        "The backend returned an invalid response.",
        "invalid_response"
      );
    }

    const structured = isScanResponse(data);

    if (!response.ok || data?.status === "error") {
      const error = data?.error || data?.detail;

      throw new ScanApiError(
        error?.message ||
          `Scan failed with HTTP ${response.status}.`,
        error?.code || "scan_failed",
        structured ? data : null
      );
    }

    if (!structured) {
      throw new ScanApiError(
        "The scan response has an unexpected format.",
        "invalid_response"
      );
    }

    return data;
  } catch (error) {
    if (timedOut) {
      throw new ScanApiError(
        "The scan exceeded the client deadline.",
        "request_timeout"
      );
    }

    if (signal?.aborted) {
      throw error;
    }

    if (error instanceof ScanApiError) {
      throw error;
    }

    throw new ScanApiError(
      "Unable to communicate with the backend.",
      "connection_failed"
    );
  } finally {
    clearTimeout(timeout);

    signal?.removeEventListener(
      "abort",
      cancelRequest
    );
  }
}

export function getScanScreenshotUrl(path) {
  if (
    typeof path !== "string" ||
    !/^\/artifacts\/screenshots\/[a-zA-Z0-9_-]+\.png$/.test(path)
  ) {
    return null;
  }

  return `${API_BASE_URL}${path}`;
}
