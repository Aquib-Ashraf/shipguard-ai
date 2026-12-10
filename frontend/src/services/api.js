const API_BASE_URL = (
  (import.meta.env.VITE_API_BASE_URL ??
    (import.meta.env.PROD ? "" : "http://127.0.0.1:8000"))
).replace(/\/+$/, '')

const REQUEST_TIMEOUT_MS = 5000

export async function getBackendHealth(signal) {
  const controller = new AbortController()

  const abortRequest = () => controller.abort()

  if (signal?.aborted) {
    controller.abort()
  } else {
    signal?.addEventListener('abort', abortRequest, { once: true })
  }

  const timeoutId = setTimeout(
    () => controller.abort(),
    REQUEST_TIMEOUT_MS,
  )

  try {
    const response = await fetch(
      `${API_BASE_URL}/api/health`,
      {
        method: 'GET',
        headers: {
          Accept: 'application/json',
        },
        cache: 'no-store',
        signal: controller.signal,
      },
    )

    if (!response.ok) {
      throw new Error(
        `Health check failed with HTTP ${response.status}`,
      )
    }

    const data = await response.json()

    if (
      data?.status !== 'ok' ||
      data.service !== 'ShipGuard AI' ||
      typeof data.version !== 'string' ||
      typeof data.environment !== 'string'
    ) {
      throw new Error('Invalid backend health response')
    }

    return data
  } finally {
    clearTimeout(timeoutId)
    signal?.removeEventListener('abort', abortRequest)
  }
}
