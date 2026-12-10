import { useState } from "react";

import {
  getEvidenceImageUrl,
} from "../../services/executionApi";

import {
  formatEvidenceValue,
} from "../../utils/formatEvidenceValue";

export default function FailureEvidence({ evidence }) {
  const [imageFailed, setImageFailed] = useState(false);

  if (!evidence) {
    return null;
  }

  const screenshotUrl = getEvidenceImageUrl(
    evidence.screenshot_url,
  );

  return (
    <section
      className="space-y-4 rounded-xl border border-slate-700 bg-slate-950/50 p-4"
      data-testid="failure-evidence"
    >
      <h4 className="font-semibold text-slate-200">
        Failure evidence
      </h4>

      <div className="space-y-1 text-sm">
        <p className="text-amber-300">
          {evidence.reason?.message}
        </p>

        <p className="text-xs text-slate-500">
          Classification: {evidence.reason?.code}
        </p>

        {evidence.failed_step_id && (
          <p className="text-xs text-slate-400">
            Failed step: {evidence.failed_step_id}
          </p>
        )}
      </div>

      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
        <div className="rounded-lg bg-slate-900 p-3">
          <p className="text-xs text-slate-400">
            Expected behavior
          </p>

          <p className="mt-1 break-all font-medium text-slate-200">
            {formatEvidenceValue(evidence.expected)}
          </p>
        </div>

        <div className="rounded-lg bg-slate-900 p-3">
          <p className="text-xs text-slate-400">
            Actual behavior
          </p>

          <p className="mt-1 break-all font-medium text-slate-200">
            {formatEvidenceValue(evidence.actual)}
          </p>
        </div>
      </div>

      {evidence.page_url && (
        <p className="break-all text-xs text-slate-400">
          Page: {evidence.page_url}
        </p>
      )}

      <div className="space-y-2">
        <h5 className="text-sm font-medium text-slate-300">
          Browser screenshot
        </h5>

        {screenshotUrl && !imageFailed ? (
          <a
            href={screenshotUrl}
            target="_blank"
            rel="noopener noreferrer"
          >
            <img
              src={screenshotUrl}
              alt="Browser state captured after unsuccessful test"
              loading="lazy"
              onError={() => setImageFailed(true)}
              className="max-h-96 w-full rounded-lg border border-slate-700 bg-slate-900 object-contain"
              data-testid="failure-screenshot"
            />
          </a>
        ) : (
          <p className="text-sm text-slate-500">
            Screenshot unavailable.
          </p>
        )}
      </div>

      <BrowserErrors
        javascriptErrors={evidence.javascript_errors}
        networkErrors={evidence.network_errors}
      />
    </section>
  );
}

export function BrowserErrors({
  javascriptErrors = [],
  networkErrors = [],
}) {
  return (
    <div className="space-y-3">
      <div>
        <h5 className="text-sm font-medium text-slate-300">
          JavaScript errors ({javascriptErrors.length})
        </h5>

        {javascriptErrors.length === 0 ? (
          <p className="mt-1 text-xs text-slate-500">
            No JavaScript errors recorded.
          </p>
        ) : (
          <ul className="mt-2 space-y-2">
            {javascriptErrors.map((message, index) => (
              <li
                key={index}
                className="break-all rounded bg-slate-900 p-2 text-xs text-amber-300"
              >
                {message}
              </li>
            ))}
          </ul>
        )}
      </div>

      <div>
        <h5 className="text-sm font-medium text-slate-300">
          Network errors ({networkErrors.length})
        </h5>

        {networkErrors.length === 0 ? (
          <p className="mt-1 text-xs text-slate-500">
            No network errors recorded.
          </p>
        ) : (
          <div className="mt-2 space-y-2">
            {networkErrors.map((error, index) => (
              <div
                key={index}
                className="space-y-1 rounded-lg bg-slate-900 p-3 text-xs"
              >
                <p className="font-medium text-amber-300">
                  {error.blocked_by_policy
                    ? "Blocked by security policy"
                    : error.status
                      ? `HTTP ${error.status}`
                      : "Network request failed"}
                </p>

                <p className="break-all text-slate-300">
                  {error.method} {error.url}
                </p>

                <p className="text-slate-500">
                  {error.resource_type} · {error.reason}
                </p>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
