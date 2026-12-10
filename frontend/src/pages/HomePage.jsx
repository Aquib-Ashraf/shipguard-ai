import TestExecutionDiagnostics from "../components/TestExecutionDiagnostics";
import Header from '../components/Header'
import ScanForm from '../components/ScanForm'
import Workflow from '../components/Workflow'
import BrowserDiagnostics from "../components/BrowserDiagnostics";
import DemoEnvironments from "../components/DemoEnvironments";
import DiscoveryResults from "../components/DiscoveryResults";
import useDiscovery from "../hooks/useDiscovery";

function HomePage() {
  const {
  status,
  result,
  error,
  isLoading,
  inspectWebsite,
} = useDiscovery();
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
            ShipGuard AI is designed to automatically inspect, test and
            debug websites using structured AI-generated test cases,
            deterministic browser automation and evidence-based reports.
          </p>
        </section>

        <div className="mb-12">
          <ScanForm
            onInspect={inspectWebsite}
            isInspecting={isLoading}
          />
        </div>
        <div className="mb-12">
          <DiscoveryResults
            status={status}
            result={result}
            error={error}
          />
        </div>
        <div className="mb-12">
          <BrowserDiagnostics />
        </div>

        <div className="mb-12">
          <DemoEnvironments />
        </div>

        <div className="mb-12">
          <TestExecutionDiagnostics />
        </div>

        <Workflow />
      </main>

      <footer className="border-t border-slate-800">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 px-6 py-5 text-xs text-slate-500">
          <span>ShipGuard AI</span>
          <span>Development preview</span>
        </div>
      </footer>
    </div>
  )
}

export default HomePage
