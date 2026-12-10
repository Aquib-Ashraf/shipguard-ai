const ENVIRONMENTS = [
  {
    id: "buggy",
    title: "DemoShop — Buggy",
    description:
      "A controlled storefront containing intentional functional defects.",
    href: "/demo/buggy",
  },
  {
    id: "fixed",
    title: "DemoShop — Fixed",
    description:
      "The corrected storefront for functional and regression testing.",
    href: "/demo/fixed",
  },
];

export default function DemoEnvironments() {
  return (
    <section
      aria-labelledby="demo-environments-heading"
      className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6 sm:p-8"
    >
      <div className="mb-6">
        <p className="mb-2 text-xs font-semibold uppercase tracking-widest text-teal-400">
          Testing environments
        </p>

        <h2
          id="demo-environments-heading"
          className="text-2xl font-bold text-white"
        >
          DemoShop environments
        </h2>

        <p className="mt-2 max-w-2xl text-sm leading-relaxed text-slate-400">
          Explore controlled e-commerce environments for
          browser automation, functional testing and
          regression verification.
        </p>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        {ENVIRONMENTS.map((environment) => (
          <article
            key={environment.id}
            className="flex flex-col rounded-xl border border-slate-700 bg-slate-950/50 p-5"
          >
            <div className="mb-4 flex items-center gap-3">
              <span
                aria-hidden="true"
                className="flex h-10 w-10 items-center justify-center rounded-lg bg-teal-500/10 text-xl"
              >
                🛍️
              </span>

              <h3 className="font-semibold text-slate-100">
                {environment.title}
              </h3>
            </div>

            <p className="mb-5 flex-1 text-sm leading-relaxed text-slate-400">
              {environment.description}
            </p>

            <code className="mb-4 text-xs text-teal-400">
              {environment.href}
            </code>

            <a
              href={environment.href}
              data-testid={`open-demo-${environment.id}`}
              className="rounded-lg border border-teal-500/30 bg-teal-500/10 px-4 py-2.5 text-center text-sm font-semibold text-teal-300 hover:bg-teal-500/20"
            >
              Open DemoShop →
            </a>
          </article>
        ))}
      </div>
    </section>
  );
}
