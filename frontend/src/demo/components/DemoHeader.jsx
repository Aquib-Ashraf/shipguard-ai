export default function DemoHeader({
  version,
  aboutPath,
  cartCount,
}) {
  return (
    <header className="border-b border-slate-200 bg-white">
      <nav
        aria-label="Main navigation"
        className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-4 py-5 sm:px-6"
      >
        <a
          href={`/demo/${version}`}
          className="text-2xl font-bold tracking-tight text-blue-600"
        >
          DemoShop
        </a>

        <div className="flex flex-wrap items-center gap-4 text-sm font-medium sm:gap-6">
          <a
            href={`/demo/${version}`}
            className="hover:text-blue-600"
          >
            Home
          </a>

          <a
            href={aboutPath}
            data-testid="about-link"
            className="hover:text-blue-600"
          >
            About
          </a>

          <a
            href="#shopping-cart"
            aria-label={`Shopping cart, ${cartCount} items`}
            className="flex items-center gap-2 rounded-lg bg-slate-100 px-3 py-2 hover:bg-blue-50"
          >
            <span aria-hidden="true">🛒</span>

            <span>Cart</span>

            <span
              data-testid="nav-cart-count"
              className="rounded-full bg-blue-600 px-2 py-0.5 text-xs text-white"
            >
              {cartCount}
            </span>
          </a>

          <a
            href="/"
            className="text-slate-500 hover:text-blue-600"
          >
            ShipGuard AI
          </a>
        </div>
      </nav>
    </header>
  );
}
