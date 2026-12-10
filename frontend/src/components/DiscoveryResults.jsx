import { useState } from "react";

import {
  getDiscoveryScreenshotUrl,
} from "../services/discoveryApi";

const COUNT_FIELDS = [
  ["buttons", "Buttons"],
  ["inputs", "Inputs"],
  ["links", "Links"],
  ["images", "Images"],
  ["forms", "Forms"],
  ["selects", "Selects"],
];

function formatSelector(selector) {
  if (!selector) {
    return "No reliable selector";
  }

  const value = JSON.stringify(selector.value);

  let locator;

  switch (selector.strategy) {
    case "testid":
      locator = `get_by_test_id(${value})`;
      break;

    case "role":
      locator = (
        `get_by_role(${JSON.stringify(
          selector.role || selector.value
        )}, name=${JSON.stringify(
          selector.name
        )})`
      );
      break;

    case "label":
      locator = `get_by_label(${value})`;
      break;

    case "id":
      locator = `ID: ${selector.value}`;
      break;

    default:
      locator = `locator(${value})`;
  }

  if (selector.scope) {
    locator = (
      `locator(${JSON.stringify(
        selector.scope
      )}).${locator}`
    );
  }

  if (selector.index !== null &&
      selector.index !== undefined) {
    locator += `.nth(${selector.index})`;
  }

  return locator;
}

function CountCard({ label, value }) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-950 p-4">
      <p className="text-2xl font-semibold text-white">
        {value ?? 0}
      </p>

      <p className="mt-1 text-sm text-slate-400">
        {label}
      </p>
    </div>
  );
}

function ElementCard({ element }) {
  const label =
    element.accessible_label ||
    element.text ||
    element.placeholder ||
    element.test_id ||
    element.tag;

  return (
    <article
      data-testid="discovered-element"
      className="min-w-0 rounded-xl border border-slate-800 bg-slate-950 p-4"
    >
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h4 className="break-all font-medium text-slate-100">
          {label}
        </h4>

        <span className="rounded-md bg-slate-800 px-2 py-1 text-xs text-slate-300">
          {element.element_type}
        </span>
      </div>

      <div className="mt-3 flex flex-wrap gap-2 text-xs">
        {element.test_id && (
          <span className="break-all rounded bg-slate-900 px-2 py-1 text-teal-300">
            testid: {element.test_id}
          </span>
        )}

        {element.input_type && (
          <span className="rounded bg-slate-900 px-2 py-1 text-slate-300">
            {element.input_type}
          </span>
        )}

        {element.required && (
          <span className="text-amber-300">
            Required
          </span>
        )}

        {element.disabled && (
          <span className="text-amber-300">
            Disabled
          </span>
        )}
      </div>

      {element.parent_test_id && (
        <p className="mt-3 break-all text-xs text-slate-400">
          Parent: {element.parent_test_id}
        </p>
      )}

      <div className="mt-3 rounded-lg bg-slate-900 p-3">
        <code className="block break-all text-xs leading-relaxed text-teal-300">
          {formatSelector(element.selector)}
        </code>

        <p
          className={`mt-2 text-xs ${
            element.selector?.verified
              ? "text-emerald-400"
              : "text-amber-400"
          }`}
        >
          {element.selector?.verified
            ? "Verified selector"
            : "Selector not verified"}
        </p>
      </div>
    </article>
  );
}

function EvidenceList({ title, items, emptyMessage }) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-950 p-4">
      <h3 className="font-semibold text-slate-100">
        {title} ({items.length})
      </h3>

      {items.length === 0 ? (
        <p className="mt-3 text-sm text-emerald-400">
          {emptyMessage}
        </p>
      ) : (
        <ul className="mt-3 max-h-64 space-y-2 overflow-auto">
          {items.map((item, index) => (
            <li
              key={index}
              className="break-all rounded-lg bg-slate-900 p-3 text-sm text-amber-300"
            >
              {typeof item === "string"
                ? item
                : JSON.stringify(item)}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

function ScreenshotPreview({ path }) {
  const [failed, setFailed] = useState(false);

  const url = getDiscoveryScreenshotUrl(path);

  return (
    <div className="rounded-xl border border-slate-800 bg-slate-950 p-4">
      <h3 className="font-semibold text-white">
        Website screenshot
      </h3>

      {!url || failed ? (
        <p className="mt-3 text-sm text-slate-400">
          Screenshot unavailable.
        </p>
      ) : (
        <>
          <a
            href={url}
            target="_blank"
            rel="noopener noreferrer"
            className="mt-3 block overflow-hidden rounded-lg border border-slate-700"
          >
            <img
              src={url}
              alt="Captured website during discovery"
              data-testid="discovery-screenshot"
              className="max-h-[600px] w-full object-contain object-top"
              onError={() => setFailed(true)}
            />
          </a>

          <p className="mt-2 text-xs text-slate-400">
            Open the image to view the full screenshot.
          </p>
        </>
      )}
    </div>
  );
}

export default function DiscoveryResults({
  status,
  result,
  error,
}) {
  if (status === "idle") {
    return null;
  }

  if (status === "loading") {
    return (
      <section
        data-testid="discovery-loading"
        aria-live="polite"
        aria-busy="true"
        className="rounded-2xl border border-teal-900 bg-slate-900 p-6"
      >
        <div className="flex items-center gap-3">
          <span
            aria-hidden="true"
            className="h-6 w-6 animate-spin rounded-full border-2 border-teal-400 border-t-transparent"
          />

          <h2 className="text-lg font-semibold text-white">
            Inspecting website...
          </h2>
        </div>

        <p className="mt-3 text-sm text-slate-400">
          Launching Chromium, inspecting the rendered DOM,
          verifying selectors and capturing screenshot evidence.
        </p>
      </section>
    );
  }

  if (status === "error") {
    return (
      <section
        data-testid="discovery-error"
        role="alert"
        className="rounded-2xl border border-red-900 bg-slate-900 p-6"
      >
        <h2 className="text-lg font-semibold text-red-400">
          Discovery failed
        </h2>

        <p className="mt-3 break-all text-sm text-slate-300">
          {error || "An unexpected error occurred."}
        </p>

        {result?.error?.code && (
          <p className="mt-2 text-xs text-slate-400">
            Error code: {result.error.code}
          </p>
        )}

        {result && (
          <details className="mt-4">
            <summary className="cursor-pointer text-sm text-slate-300">
              Structured error response
            </summary>

            <pre className="mt-3 max-h-80 overflow-auto rounded-lg bg-slate-950 p-4 text-xs text-slate-300">
              {JSON.stringify(result, null, 2)}
            </pre>
          </details>
        )}
      </section>
    );
  }

  if (!result) {
    return null;
  }

  const elements = result.elements || [];

  const verifiedCount = elements.filter(
    (element) => element.selector?.verified
  ).length;

  return (
    <section
      data-testid="discovery-results"
      aria-labelledby="discovery-results-heading"
      aria-live="polite"
      className="min-w-0 space-y-6 rounded-2xl border border-slate-800 bg-slate-900 p-4 sm:p-6"
    >
      <div>
        <p
          data-testid="discovery-status"
          className="text-sm font-medium text-emerald-400"
        >
          Discovery completed
        </p>

        <h2
          id="discovery-results-heading"
          className="mt-2 text-2xl font-semibold text-white"
        >
          Website discovery results
        </h2>

        <p
          data-testid="discovery-page-title"
          className="mt-3 break-all text-lg text-slate-200"
        >
          {result.page_title || "Untitled page"}
        </p>

        <p className="mt-1 break-all text-sm text-slate-400">
          {result.final_url || result.target_url}
        </p>

        <div className="mt-4 flex flex-wrap gap-4 text-sm">
          <span
            data-testid="discovery-http-status"
            className={
              result.http_status >= 200 &&
              result.http_status < 300
                ? "text-emerald-400"
                : "text-amber-400"
            }
          >
            HTTP {result.http_status ?? "Unknown"}
          </span>

          <span
            data-testid="discovery-duration"
            className="text-slate-400"
          >
            Duration: {(result.duration_ms / 1000).toFixed(2)}s
          </span>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
        {COUNT_FIELDS.map(([key, label]) => (
          <CountCard
            key={key}
            label={label}
            value={result.counts?.[key]}
          />
        ))}
      </div>

      {result.truncated && (
        <p className="rounded-lg border border-amber-900 bg-amber-950/30 p-3 text-sm text-amber-300">
          Discovery limits were reached. Some page content
          may have been omitted.
        </p>
      )}

      <div>
        <h3 className="text-lg font-semibold text-white">
          Interactive elements ({elements.length})
        </h3>

        <p className="mt-1 text-sm text-slate-400">
          {verifiedCount} of {elements.length} selectors verified
        </p>

        <div className="mt-4 grid max-h-[650px] gap-3 overflow-auto sm:grid-cols-2">
          {elements.map((element) => (
            <ElementCard
              key={element.element_id}
              element={element}
            />
          ))}
        </div>
      </div>

      <ScreenshotPreview
        key={result.screenshot_url}
        path={result.screenshot_url}
      />

      <div className="grid gap-4 lg:grid-cols-2">
        <EvidenceList
          title="JavaScript errors"
          items={result.javascript_errors || []}
          emptyMessage="No JavaScript runtime errors recorded."
        />

        <EvidenceList
          title="Failed network requests"
          items={result.failed_network_requests || []}
          emptyMessage="No failed network requests recorded."
        />
      </div>

      <details className="rounded-xl border border-slate-800 bg-slate-950 p-4">
        <summary className="cursor-pointer font-medium text-slate-200">
          Visible page content
        </summary>

        <p className="mt-4 whitespace-pre-wrap break-words text-sm leading-relaxed text-slate-400">
          {result.visible_text || "No visible text extracted."}
        </p>
      </details>

      <details
        data-testid="discovery-json"
        className="rounded-xl border border-slate-800 bg-slate-950 p-4"
      >
        <summary className="cursor-pointer font-medium text-slate-200">
          Structured JSON response
        </summary>

        <pre className="mt-4 max-h-[500px] overflow-auto rounded-lg bg-slate-900 p-4 text-xs leading-relaxed text-teal-200">
          {JSON.stringify(result, null, 2)}
        </pre>
      </details>
    </section>
  );
}
