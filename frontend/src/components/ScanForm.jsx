import { getDemoTarget } from "../utils/demoTargets";
import { useState } from "react";

const JUDGEDESK_URL = "https://judgedesk.onrender.com/";

const PUBLIC_MODE = import.meta.env.PROD;

const EXTERNAL_ENABLED =
  import.meta.env.VITE_ENABLE_EXTERNAL_TARGETS === "true";

const JUDGEDESK_REQUIREMENTS = `Test the JudgeDesk homepage and room-entry form.

1. Homepage must return HTTP 200.
2. Room Id and Your Name inputs must be editable.
3. Join Room must be disabled when either field is empty.
4. Create ID must generate a nonempty room ID.
5. Both populated fields must enable Join Room.
6. Clearing either field must disable Join Room.
7. Entered values must be retained.

Only click Create ID. Never click Join Room.

Use only synthetic inputs:
shipguard-test-room
ShipGuard Tester
An empty string for clearing fields.

Use plain CSS selectors:
input[placeholder="Room Id"]
input[placeholder="Your Name"]

Use assert_enabled, assert_disabled, assert_editable,
assert_not_empty and assert_value where appropriate.`;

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
    setUrl(getDemoTarget(version));
    setRequirements(DEMO_REQUIREMENTS);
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
            readOnly={PUBLIC_MODE}
            disabled={busy}
            maxLength={2048}
            placeholder={getDemoTarget("buggy")}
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

            {EXTERNAL_ENABLED && (
              <button
                type="button"
                data-testid="select-judgedesk"
                disabled={busy}
                onClick={() => {
                  setUrl(JUDGEDESK_URL);
                  setRequirements(JUDGEDESK_REQUIREMENTS);
                }}
                className="rounded-lg border border-teal-700 px-3 py-2 text-xs text-teal-300 hover:bg-teal-950 disabled:opacity-50"
              >
                Use JudgeDesk
              </button>
            )}
          </div>

          <p className="mt-3 text-xs text-slate-500">
            Only explicitly authorized website targets are supported.
            {PUBLIC_MODE && " Select one of the available targets above."}
          </p>
        </div>

        <div>
          <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
            <label
              htmlFor="website-requirements"
              className="text-sm font-medium text-slate-200"
            >
              {PUBLIC_MODE ? "Predefined test requirements" : "Expected functionality (optional)"}
            </label>

            <button
              type="button"
              data-testid="load-demo-requirements"
              disabled={busy}
              onClick={() =>
                setRequirements(
                  url.trim() === JUDGEDESK_URL
                    ? JUDGEDESK_REQUIREMENTS
                    : DEMO_REQUIREMENTS
                )
              }
              className="text-xs font-medium text-teal-400 hover:text-teal-300 disabled:opacity-50"
            >
              Load target requirements
            </button>
          </div>

          <textarea
            id="website-requirements"
            data-testid="website-requirements"
            value={requirements}
            onChange={(event) => setRequirements(event.target.value)}
            readOnly={PUBLIC_MODE}
            disabled={busy}
            maxLength={4000}
            rows={6}
            placeholder="Describe the functionality you expect the website to support..."
            className="w-full resize-y rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 text-white outline-none placeholder:text-slate-600 focus:border-teal-500 disabled:opacity-60"
          />

          <div className="mt-2 flex justify-between gap-3 text-xs text-slate-500">
            <span>
              {PUBLIC_MODE
                ? "Public scans use server-controlled requirements."
                : "Requirements guide AI test generation."}
            </span>

            <span>{requirements.length}/4000</span>
          </div>

          <p className="mt-2 text-xs text-slate-500">
            Use demonstration credentials only. Do not
            include private passwords or sensitive data.
          </p>
        </div>

        {PUBLIC_MODE && (
          <p className="rounded-lg border border-slate-700 p-3 text-xs text-slate-400">
            This is a public demonstration environment.
            Scan reports and regression history are shared.
            Do not submit personal or confidential information.
          </p>
        )}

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
            hidden={PUBLIC_MODE}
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
          {!PUBLIC_MODE && "Inspect Website performs discovery only."}
        </p>
      </form>
    </section>
  );
}
