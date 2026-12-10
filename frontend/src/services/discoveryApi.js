const API_BASE_URL = (
  (import.meta.env.VITE_API_BASE_URL ??
    (import.meta.env.PROD ? "" : "http://127.0.0.1:8000"))
).replace(/\/+$/, "");

const REQUEST_TIMEOUT_MS = 120000;

export class DiscoveryApiError extends Error {
  constructor(message, code = "request_failed", result = null) {
    super(message);
    this.name = "DiscoveryApiError";
    this.code = code;
    this.result = result;
  }
}

function isDiscoveryResponse(data) {
  return (
    data !== null &&
    typeof data === "object" &&
    ["success", "error"].includes(data.status) &&
    typeof data.duration_ms === "number" &&
    Array.isArray(data.elements) &&
    Array.isArray(data.javascript_errors) &&
    Array.isArray(data.failed_network_requests)
  );
}

export async function discoverWebsite(url, signal) {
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
      `${API_BASE_URL}/api/discover`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Accept: "application/json",
        },
        body: JSON.stringify({ url }),
        cache: "no-store",
        signal: controller.signal,
      }
    );

    let data;

    try {
      data = await response.json();
    } catch {
      throw new DiscoveryApiError(
        "The backend returned an invalid response.",
        "invalid_response"
      );
    }

    if (!isDiscoveryResponse(data)) {
      throw new DiscoveryApiError(
        "The discovery response has an unexpected format.",
        "invalid_response"
      );
    }

    if (!response.ok || data.status === "error") {
      throw new DiscoveryApiError(
        data.error?.message ||
          "Website discovery failed.",
        data.error?.code || "discovery_failed",
        data
      );
    }

    return data;
  } catch (error) {
    if (timedOut) {
      throw new DiscoveryApiError(
        "The discovery request timed out.",
        "request_timeout"
      );
    }

    if (signal?.aborted) {
      throw error;
    }

    if (error instanceof DiscoveryApiError) {
      throw error;
    }

    throw new DiscoveryApiError(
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

export function getDiscoveryScreenshotUrl(path) {
  if (
    typeof path !== "string" ||
    !/^\/artifacts\/screenshots\/discovery-[a-zA-Z0-9-]+\.png$/.test(path)
  ) {
    return null;
  }

  return `${API_BASE_URL}${path}`;
}
