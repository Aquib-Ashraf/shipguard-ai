
import { useRef, useState } from "react";

import Header from "../components/Header";
import ScanForm from "../components/ScanForm";
import Workflow from "../components/Workflow";

import BrowserDiagnostics from "../components/BrowserDiagnostics";
import DemoEnvironments from "../components/DemoEnvironments";
import DiscoveryResults from "../components/DiscoveryResults";
import ScanResults from "../components/ScanResults";

import TestExecutionDiagnostics from "../components/TestExecutionDiagnostics";

import DashboardNav from "../components/dashboard/DashboardNav";
import ReportDetails from "../components/dashboard/ReportDetails";
import PlanningSource from "../components/dashboard/PlanningSource";
import FailureAnalysis from "../components/dashboard/FailureAnalysis";
import ScanHistory from "../components/dashboard/ScanHistory";
import RegressionPanel from "../components/dashboard/RegressionPanel";
import RegressionResults from "../components/dashboard/RegressionResults";

import useDiscovery from "../hooks/useDiscovery";
import useScan from "../hooks/useScan";
import useScanHistory from "../hooks/useScanHistory";
import useRegression from "../hooks/useRegression";

export default function HomePage() {
  const [activeTab, setActiveTab] =
    useState("scan");

  const [selectedReport, setSelectedReport] =
    useState(null);

  const actionLock = useRef(false);

  const discovery = useDiscovery();
  const scan = useScan();
  const history = useScanHistory();
  const regression = useRegression();

  const busy =
    discovery.isLoading ||
    scan.isLoading ||
    regression.loading ||
    history.loading;

  const report =
    selectedReport || scan.result;

  const reportStatus = selectedReport
    ? selectedReport.status
    : scan.status;

  async function handleInspect(url) {
    if (busy || actionLock.current) return;

    actionLock.current = true;

    try {
      scan.resetScan();
      regression.reset();
      setSelectedReport(null);

      await discovery.inspectWebsite(url);
    } finally {
      actionLock.current = false;
    }
  }

  async function handleScan(url, requirements) {
    if (busy || actionLock.current) return;

    actionLock.current = true;

    try {
      discovery.resetDiscovery();
      regression.reset();
      setSelectedReport(null);

      setActiveTab("report");

      await scan.startScan(
        url,
        requirements
      );
    } finally {
      actionLock.current = false;
    }
  }

  async function handleTabChange(tab) {
    if (busy || actionLock.current) return;

    setActiveTab(tab);

    if (tab === "history") {
      await history.loadHistory(0);
    }
  }

  async function handleOpenReport(scanId) {
    if (busy || actionLock.current) return;

    actionLock.current = true;

    try {
      const savedReport =
        await history.openReport(scanId);

      if (!savedReport) return;

      regression.reset();

      setSelectedReport(savedReport);
      setActiveTab("report");
    } finally {
      actionLock.current = false;
    }
  }

  async function handleRegression(scanId, url) {
    if (busy || actionLock.current) return;

    actionLock.current = true;

    try {
      const regressionReport =
        await regression.startRegression(
          scanId,
          url
        );

      if (!regressionReport) return;

      setSelectedReport(regressionReport);
      setActiveTab("report");
    } finally {
      actionLock.current = false;
    }
  }

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <Header />

      <main className="mx-auto max-w-7xl space-y-7 px-4 py-8 sm:px-6 lg:px-8">
        <section className="space-y-3">
          <p className="text-xs font-semibold uppercase tracking-[0.2em] text-teal-400">
            AI-powered quality assurance
          </p>

          <h1 className="text-3xl font-bold tracking-tight text-white sm:text-4xl">
            Ship with confidence.
          </h1>

          <p className="max-w-3xl text-sm leading-relaxed text-slate-400 sm:text-base">
            Discover website functionality, generate
            executable test plans, collect browser
            evidence, diagnose failures and verify
            fixes from one workspace.
          </p>
        </section>

        <DashboardNav
          activeTab={activeTab}
          onChange={handleTabChange}
          disabled={busy}
        />

        {/* Keep the form mounted to preserve its input. */}
        <div hidden={activeTab !== "scan"}>
          <div className="space-y-6">
            <fieldset disabled={busy}>
              <ScanForm
                onInspect={handleInspect}
                onScan={handleScan}
                isInspecting={discovery.isLoading}
                isScanning={scan.isLoading}
              />
            </fieldset>

            <DiscoveryResults
              status={discovery.status}
              result={discovery.result}
              error={discovery.error}
            />

            <DemoEnvironments />

            <details className="rounded-2xl border border-slate-800 bg-slate-900/40 p-5">
              <summary className="cursor-pointer font-medium text-slate-300">
                Developer diagnostics
              </summary>

              <fieldset
                disabled={busy}
                className="mt-5 space-y-6"
              >
                <BrowserDiagnostics />

                <TestExecutionDiagnostics />
              </fieldset>
            </details>

            <Workflow />
          </div>
        </div>

        {activeTab === "report" && (
          <section className="space-y-6">
            {!report &&
              scan.status === "idle" && (
                <div className="space-y-4 rounded-2xl border border-dashed border-slate-700 p-12 text-center">
                  <h2 className="text-xl font-semibold text-white">
                    No report selected
                  </h2>

                  <p className="text-sm text-slate-400">
                    Start a new scan or open a saved
                    report from Scan History.
                  </p>

                  <button
                    type="button"
                    onClick={() =>
                      handleTabChange("scan")
                    }
                    className="rounded-lg bg-teal-700 px-5 py-3 text-sm font-medium text-white"
                  >
                    Start a new scan
                  </button>
                </div>
              )}

            {history.error && (
              <p
                role="alert"
                className="rounded-xl border border-red-900 bg-red-950/30 p-4 text-sm text-red-300"
              >
                {history.error}
              </p>
            )}

            {report && (
              <ReportDetails
                report={report}
                onLoadSaved={handleOpenReport}
                onOpenOriginal={handleOpenReport}
                loading={history.loading}
                disabled={busy}
              />
            )}

            <PlanningSource report={report} />

            <ScanResults
              status={reportStatus}
              result={report}
              error={
                selectedReport
                  ? null
                  : scan.error
              }
              elapsedSeconds={scan.elapsedSeconds}
            />

            {report?.execution?.error && (
              <p
                role="alert"
                className="rounded-xl border border-amber-900 bg-amber-950/30 p-4 text-sm text-amber-300"
              >
                {report.execution.error.message}
              </p>
            )}

            <FailureAnalysis
              analysis={report?.analysis}
            />

            <RegressionResults
              report={report}
            />

            {regression.loading && (
              <div
                role="status"
                className="rounded-xl border border-teal-900 bg-teal-950/30 p-5"
              >
                <p className="font-medium text-teal-300">
                  Executing the original test plan
                </p>

                <p className="mt-2 text-sm text-slate-400">
                  Elapsed time:{" "}
                  {regression.elapsedSeconds}s
                </p>
              </div>
            )}

            <RegressionPanel
              key={report?.scan_id || "empty"}
              report={report}
              onRun={handleRegression}
              loading={regression.loading}
              disabled={busy}
              error={regression.error}
            />

            {report?.discovery && (
              <details className="rounded-2xl border border-slate-800 bg-slate-900/40 p-5">
                <summary className="cursor-pointer font-medium text-slate-300">
                  Website discovery evidence
                </summary>

                <div className="mt-5">
                  <DiscoveryResults
                    status={report.discovery.status}
                    result={report.discovery}
                    error={null}
                  />
                </div>
              </details>
            )}
          </section>
        )}

        {activeTab === "history" && (
          <ScanHistory
            scans={history.scans}
            loading={history.loading}
            error={history.error}
            offset={history.offset}
            pageSize={history.pageSize}
            onRefresh={history.refresh}
            onOpen={handleOpenReport}
            onNext={history.nextPage}
            onPrevious={history.previousPage}
            busy={busy}
          />
        )}

        <footer className="border-t border-slate-800 pt-6 text-center text-xs leading-relaxed text-slate-500">
          ShipGuard AI — Evidence-based automated
          website testing.
          <br />
          Authorized testing environments only.
        </footer>
      </main>
    </div>
  );
}
