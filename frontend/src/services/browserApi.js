const API_BASE_URL = (
  (import.meta.env.VITE_API_BASE_URL ??
    (import.meta.env.PROD ? "" : "http://127.0.0.1:8000"))
).replace(/\/+$/, "");

const BROWSER_CHECK_TIMEOUT_MS = 180000;

export async function runBrowserCheck() {
  const controller = new AbortController();

  const timeoutId = setTimeout(() => {
    controller.abort();
  }, BROWSER_CHECK_TIMEOUT_MS);

  try {
    const response = await fetch(
      `${API_BASE_URL}/api/browser-check`,
      {
        method: "GET",
        headers: {
          Accept: "application/json",
        },
        cache: "no-store",
        signal: controller.signal,
      }
    );

    if (!response.ok) {
      const body = await response.json().catch(() => null);

      throw new Error(
        typeof body?.detail === "string"
          ? body.detail
          : `Browser check failed (HTTP ${response.status}).`
      );
    }

    const result = await response.json();

    if (
      !["passed", "failed", "error"].includes(result.status) ||
      !Array.isArray(result.assertions) ||
      !Array.isArray(result.javascript_errors) ||
      !Number.isFinite(result.duration_ms)
    ) {
      throw new Error(
        "The backend returned an invalid browser check response."
      );
    }

    return result;
  } catch (error) {
    if (error.name === "AbortError") {
      throw new Error(
        "Browser check timed out. Please try again.",
        { cause: error }
      );
    }

    if (error instanceof TypeError) {
      throw new Error(
        "Unable to connect to the backend. Make sure it is running.",
        { cause: error }
      );
    }

    throw error;
  } finally {
    clearTimeout(timeoutId);
  }
}

export function getScreenshotUrl(path) {
  if (
    typeof path !== "string" ||
    !/^\/artifacts\/screenshots\/browser-[A-Za-z0-9-]+\.png$/.test(path)
  ) {
    return null;
  }

  return `${API_BASE_URL}${path}`;
}
