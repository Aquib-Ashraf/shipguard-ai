const steps = [
  {
    number: '01',
    title: 'Inspect',
    description:
      'Analyze website structure, forms, links and interactive elements.',
  },
  {
    number: '02',
    title: 'Plan',
    description:
      'Generate structured test cases based on expected functionality.',
  },
  {
    number: '03',
    title: 'Execute',
    description:
      'Run validated browser actions and deterministic assertions.',
  },
  {
    number: '04',
    title: 'Report',
    description:
      'Capture failure evidence and generate actionable bug explanations.',
  },
]

function Workflow() {
  return (
    <section aria-labelledby="workflow-heading">
      <h2
        id="workflow-heading"
        className="text-lg font-semibold text-white"
      >
        How ShipGuard works
      </h2>

      <p className="mb-5 mt-1 text-sm text-slate-500">
        Planned automated testing workflow
      </p>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {steps.map((step) => (
          <article
            key={step.number}
            className="rounded-xl border border-slate-800 bg-slate-900/50 p-5"
          >
            <span className="font-mono text-sm font-semibold text-teal-400">
              {step.number}
            </span>

            <h3 className="mb-2 mt-4 font-semibold text-white">
              {step.title}
            </h3>

            <p className="text-sm leading-relaxed text-slate-400">
              {step.description}
            </p>
          </article>
        ))}
      </div>
    </section>
  )
}

export default Workflow
