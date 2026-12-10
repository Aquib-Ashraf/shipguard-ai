
const tabs = [
  {
    id: "scan",
    label: "New Scan",
    description: "Test a website",
  },
  {
    id: "report",
    label: "Scan Report",
    description: "Review results",
  },
  {
    id: "history",
    label: "Scan History",
    description: "Saved executions",
  },
];

export default function DashboardNav({
  activeTab,
  onChange,
  disabled = false,
}) {
  return (
    <nav
      aria-label="Dashboard navigation"
      className="grid grid-cols-3 gap-2 rounded-2xl border border-slate-800 bg-slate-900/70 p-2"
    >
      {tabs.map((tab) => {
        const active = activeTab === tab.id;

        return (
          <button
            key={tab.id}
            type="button"
            data-testid={`dashboard-${tab.id}`}
            aria-current={active ? "page" : undefined}
            disabled={disabled}
            onClick={() => onChange(tab.id)}
            className={`rounded-xl px-3 py-3 text-left transition disabled:opacity-60 ${
              active
                ? "border border-teal-700 bg-teal-950/60 text-teal-300"
                : "border border-transparent text-slate-400 hover:bg-slate-800"
            }`}
          >
            <span className="block text-sm font-semibold">
              {tab.label}
            </span>

            <span className="mt-1 hidden text-xs opacity-70 sm:block">
              {tab.description}
            </span>
          </button>
        );
      })}
    </nav>
  );
}
