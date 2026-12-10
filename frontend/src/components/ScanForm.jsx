import { useState } from "react";

const DEMO_REQUIREMENTS = `Verify the following functionality:

1. Valid credentials must allow login.
2. Incorrect passwords must be rejected.
3. Product search must return only matching products.
4. Shopping cart quantities and totals must be calculated correctly.
5. The About page must load successfully.

Demo credentials:
Email: demo@example.com
Password: Demo123!`;

export default function ScanForm({
  onInspect,
  onScan,
  isInspecting = false,
  isScanning = false,
}) {
  const [url, setUrl] = useState("");
  const [requirements, setRequirements] = useState("");

  const busy = isInspecting || isScanning;

  function handleScan(event) {
    event.preventDefault();

    if (!busy && url.trim()) {
      onScan(url.trim(), requirements.trim());
    }
  }

  function selectDemo(version) {
    setUrl(`${(`http://127.0.0.1:${window.location.port === "4173" ? "4173" : "5173"}`)}/demo/${version}`);
  }

  return (
    <section className="rounded-2xl border border-slate-800 bg-slate-900 p-5 sm:p-8">
      <h2 className="text-xl font-semibold text-white">
        Configure website scan
      </h2>

      <p className="mt-2 text-sm text-slate-400">
        Automatically discover website functionality,
        generate AI test cases and execute browser tests.
      </p>

      <form
        onSubmit={handleScan}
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
            disabled={busy}
            maxLength={2048}
            placeholder="http://127.0.0.1:5173/demo/buggy"
            required
            className="w-full rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 text-white outline-none placeholder:text-slate-600 focus:border-teal-500 disabled:opacity-60"
          />

          <div className="mt-3 flex flex-wrap gap-2">
            {["buggy", "fixed"].map((version) => (
              <button
                key={version}
                type="button"
                data-testid={`select-${version}-demo`}
                disabled={busy}
                onClick={() => selectDemo(version)}
                className="rounded-lg border border-slate-700 px-3 py-2 text-xs text-slate-300 hover:border-teal-500 disabled:opacity-50"
              >
                Use {version} DemoShop
              </button>
            ))}
          </div>

          <p className="mt-3 text-xs text-slate-500">
            Only explicitly authorized DemoShop environments
            are supported.
          </p>
        </div>

        <div>
          <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
            <label
              htmlFor="website-requirements"
              className="text-sm font-medium text-slate-200"
            >
              Expected functionality (optional)
            </label>

            <button
              type="button"
              data-testid="load-demo-requirements"
              disabled={busy}
              onClick={() => setRequirements(DEMO_REQUIREMENTS)}
              className="text-xs font-medium text-teal-400 hover:text-teal-300 disabled:opacity-50"
            >
              Load demo requirements
            </button>
          </div>

          <textarea
            id="website-requirements"
            data-testid="website-requirements"
            value={requirements}
            onChange={(event) => setRequirements(event.target.value)}
            disabled={busy}
            maxLength={4000}
            rows={6}
            placeholder="Describe the functionality you expect the website to support..."
            className="w-full resize-y rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 text-white outline-none placeholder:text-slate-600 focus:border-teal-500 disabled:opacity-60"
          />

          <div className="mt-2 flex justify-between gap-3 text-xs text-slate-500">
            <span>
              Requirements guide AI test generation.
            </span>

            <span>{requirements.length}/4000</span>
          </div>

          <p className="mt-2 text-xs text-slate-500">
            Use demonstration credentials only. Do not
            include private passwords or sensitive data.
          </p>
        </div>

        <div className="flex flex-col gap-3 sm:flex-row">
          <button
            type="submit"
            data-testid="start-scan"
            disabled={busy || !url.trim()}
            className="flex-1 rounded-xl bg-teal-600 px-5 py-3 font-semibold text-white transition hover:bg-teal-500 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {isScanning ? "Scanning Website..." : "Start Scan"}
          </button>

          <button
            type="button"
            data-testid="inspect-website"
            disabled={busy || !url.trim()}
            onClick={() => onInspect(url.trim())}
            className="flex-1 rounded-xl border border-slate-700 bg-slate-800 px-5 py-3 font-semibold text-slate-200 transition hover:border-teal-500 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {isInspecting
              ? "Inspecting Website..."
              : "Inspect Website"}
          </button>
        </div>

        <p className="text-xs text-slate-500">
          Start Scan runs the complete AI testing pipeline.
          Inspect Website performs discovery only.
        </p>
      </form>
    </section>
  );
}
