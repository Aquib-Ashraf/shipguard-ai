import { useState } from "react";

export default function ScanForm({
  onInspect,
  isInspecting = false,
}) {
  const [url, setUrl] = useState("");
  const [requirements, setRequirements] = useState("");

  function handleInspect(event) {
    event.preventDefault();

    if (!isInspecting && url.trim()) {
      onInspect(url.trim());
    }
  }

  return (
    <section className="rounded-2xl border border-slate-800 bg-slate-900 p-5 sm:p-8">
      <h2 className="text-xl font-semibold text-white">
        Configure website scan
      </h2>

      <p className="mt-2 text-sm text-slate-400">
        Inspect a supported DemoShop environment to discover
        its rendered structure and interactive elements.
      </p>

      <form
        onSubmit={handleInspect}
        className="mt-6 space-y-6"
      >
        <div>
          <label
            htmlFor="website-url"
            className="mb-2 block text-sm font-medium text-slate-200"
          >
            Website URL
          </label>

          <input
            id="website-url"
            data-testid="website-url"
            type="text"
            inputMode="url"
            autoComplete="url"
            value={url}
            onChange={(event) => setUrl(event.target.value)}
            disabled={isInspecting}
            placeholder="http://127.0.0.1:5173/demo/buggy"
            required
            className="w-full rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 text-white outline-none placeholder:text-slate-600 focus:border-teal-500 disabled:opacity-60"
          />

          <div className="mt-3 flex flex-wrap gap-2">
            <button
              type="button"
              data-testid="select-buggy-demo"
              disabled={isInspecting}
              onClick={() => setUrl(
                `${window.location.origin}/demo/buggy`
              )}
              className="rounded-lg border border-slate-700 px-3 py-2 text-xs text-slate-300 hover:border-teal-500 disabled:opacity-50"
            >
              Use buggy DemoShop
            </button>

            <button
              type="button"
              data-testid="select-fixed-demo"
              disabled={isInspecting}
              onClick={() => setUrl(
                `${window.location.origin}/demo/fixed`
              )}
              className="rounded-lg border border-slate-700 px-3 py-2 text-xs text-slate-300 hover:border-teal-500 disabled:opacity-50"
            >
              Use fixed DemoShop
            </button>
          </div>

          <p className="mt-3 text-xs text-slate-500">
            Only explicitly authorized DemoShop URLs are
            supported during this development phase.
          </p>
        </div>

        <div>
          <label
            htmlFor="website-requirements"
            className="mb-2 block text-sm font-medium text-slate-200"
          >
            Expected functionality (optional)
          </label>

          <textarea
            id="website-requirements"
            value={requirements}
            onChange={(event) => setRequirements(
              event.target.value
            )}
            rows={4}
            placeholder="Describe the functionality you expect the website to support..."
            className="w-full resize-y rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 text-white outline-none placeholder:text-slate-600 focus:border-teal-500"
          />

          <p className="mt-2 text-xs text-slate-500">
            Requirements will be used in a future test
            generation phase, not during website discovery.
          </p>
        </div>

        <div className="flex flex-col gap-3 sm:flex-row">
          <button
            type="submit"
            data-testid="inspect-website"
            disabled={isInspecting || !url.trim()}
            className="flex-1 rounded-xl bg-teal-600 px-5 py-3 font-semibold text-white transition hover:bg-teal-500 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {isInspecting
              ? "Inspecting Website..."
              : "Inspect Website"}
          </button>

          <button
            type="button"
            data-testid="start-scan"
            disabled
            className="flex-1 cursor-not-allowed rounded-xl border border-slate-700 bg-slate-800 px-5 py-3 font-semibold text-slate-500"
          >
            Start Scan
          </button>
        </div>

        <p className="text-xs text-slate-500">
          Automated test generation and execution are not
          enabled yet.
        </p>
      </form>
    </section>
  );
}
