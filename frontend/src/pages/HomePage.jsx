import TestExecutionDiagnostics from "../components/TestExecutionDiagnostics";
import Header from "../components/Header";
import ScanForm from "../components/ScanForm";
import Workflow from "../components/Workflow";
import BrowserDiagnostics from "../components/BrowserDiagnostics";
import DemoEnvironments from "../components/DemoEnvironments";
import DiscoveryResults from "../components/DiscoveryResults";
import ScanResults from "../components/ScanResults";

import useDiscovery from "../hooks/useDiscovery";
import useScan from "../hooks/useScan";

function HomePage() {
  const discovery = useDiscovery();
  const scan = useScan();

  function handleInspect(url) {
    if (scan.isLoading || discovery.isLoading) {
      return;
    }

    scan.resetScan();
    discovery.inspectWebsite(url);
  }

  function handleScan(url, requirements) {
    if (scan.isLoading || discovery.isLoading) {
      return;
    }

    discovery.resetDiscovery();
    scan.startScan(url, requirements);
  }

  const busy = scan.isLoading || discovery.isLoading;

  return (
    <div className="flex min-h-screen flex-col bg-slate-950">
      <Header />

      <main className="mx-auto w-full max-w-6xl flex-1 px-6 py-12 sm:py-16">
        <section className="mb-10">
          <div className="mb-5 inline-flex items-center gap-2 rounded-full border border-teal-500/20 bg-teal-500/5 px-3 py-1.5">
            <span className="h-1.5 w-1.5 rounded-full bg-teal-400" />

            <span className="text-xs font-medium text-teal-300">
              AI-powered quality assurance
            </span>
          </div>

          <h1 className="text-4xl font-bold tracking-tight text-white sm:text-5xl">
            Ship with <span className="text-teal-400">confidence.</span>
          </h1>

          <p className="mt-5 max-w-2xl text-base leading-relaxed text-slate-400">
            ShipGuard AI automatically inspects and tests
            websites using structured AI-generated test cases,
            deterministic browser automation and evidence-based
            reports.
          </p>
        </section>

        <div className="mb-12">
          <ScanForm
            onInspect={handleInspect}
            onScan={handleScan}
            isInspecting={discovery.isLoading}
            isScanning={scan.isLoading}
          />
        </div>

        {scan.status !== "idle" && (
          <div className="mb-12">
            <ScanResults
              status={scan.status}
              result={scan.result}
              error={scan.error}
              elapsedSeconds={scan.elapsedSeconds}
            />
          </div>
        )}

        {discovery.status !== "idle" && (
          <div className="mb-12">
            <DiscoveryResults
              status={discovery.status}
              result={discovery.result}
              error={discovery.error}
            />
          </div>
        )}

        {scan.result?.discovery?.status === "success" && (
          <details className="mb-12 rounded-2xl border border-slate-800 bg-slate-900 p-4">
            <summary className="cursor-pointer font-medium text-slate-200">
              View website discovery evidence
            </summary>

            <div className="mt-4">
              <DiscoveryResults
                status="success"
                result={scan.result.discovery}
                error={null}
              />
            </div>
          </details>
        )}

        <div className="mb-12">
          <DemoEnvironments />
        </div>

        <fieldset
          disabled={busy}
          className="mb-12 min-w-0"
        >
          <details className="rounded-2xl border border-slate-800 bg-slate-900 p-5">
            <summary className="cursor-pointer font-semibold text-slate-300">
              Developer diagnostics
            </summary>

            <p className="mt-2 text-xs text-slate-500">
              Independent browser and test execution checks.
            </p>

            <div className="mt-6 space-y-6">
              <BrowserDiagnostics />
              <TestExecutionDiagnostics />
            </div>
          </details>
        </fieldset>

        <Workflow />
      </main>

      <footer className="border-t border-slate-800">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 px-6 py-5 text-xs text-slate-500">
          <span>ShipGuard AI</span>
          <span>Development preview</span>
        </div>
      </footer>
    </div>
  );
}

export default HomePage;
