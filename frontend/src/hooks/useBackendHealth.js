import { useEffect, useState } from 'react'
import { getBackendHealth } from '../services/api'

const HEALTH_CHECK_INTERVAL_MS = 10000

export function useBackendHealth() {
  const [health, setHealth] = useState({
    status: 'loading',
    data: null,
    error: null,
    lastChecked: null,
  })

  useEffect(() => {
    let active = true
    let timerId
    const controller = new AbortController()

    async function checkHealth() {
      try {
        const data = await getBackendHealth(
          controller.signal,
        )

        if (!active) return

        setHealth({
          status: 'connected',
          data,
          error: null,
          lastChecked: new Date().toISOString(),
        })
      } catch (error) {
        if (!active) return

        setHealth({
          status: 'disconnected',
          data: null,
          error: error.message || 'Backend unavailable',
          lastChecked: new Date().toISOString(),
        })
      } finally {
        if (active) {
          timerId = setTimeout(
            checkHealth,
            HEALTH_CHECK_INTERVAL_MS,
          )
        }
      }
    }

    checkHealth()

    return () => {
      active = false
      clearTimeout(timerId)
      controller.abort()
    }
  }, [])

  return health
}
