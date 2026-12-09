import { useBackendHealth } from '../hooks/useBackendHealth'

const statusConfig = {
  loading: {
    label: 'Checking backend',
    container:
      'border-slate-700 bg-slate-900 text-slate-400',
    dot: 'bg-slate-400 animate-pulse',
  },
  connected: {
    label: 'Backend connected',
    container:
      'border-emerald-500/20 bg-emerald-500/10 text-emerald-400',
    dot: 'bg-emerald-400',
  },
  disconnected: {
    label: 'Backend disconnected',
    container:
      'border-red-500/20 bg-red-500/10 text-red-400',
    dot: 'bg-red-400',
  },
}

function BackendStatus() {
  const { status, data, error, lastChecked } =
    useBackendHealth()

  const config = statusConfig[status]

  const details = [
    data ? `Backend version: ${data.version}` : null,
    error,
    lastChecked
      ? `Last checked: ${new Date(lastChecked).toLocaleTimeString()}`
      : null,
  ]
    .filter(Boolean)
    .join(' | ')

  return (
    <div className="flex flex-col items-end gap-1">
      <div
        role="status"
        aria-live="polite"
        title={details}
        className={`flex items-center gap-2 rounded-full border px-3 py-2 text-xs font-medium ${config.container}`}
      >
        <span
          aria-hidden="true"
          className={`h-2 w-2 rounded-full ${config.dot}`}
        />

        {config.label}
      </div>

      {status === 'connected' && data && (
        <span className="text-xs text-slate-500">
          API v{data.version}
        </span>
      )}
    </div>
  )
}

export default BackendStatus
