import { useState } from "react";

import DemoHeader from "./components/DemoHeader";
import LoginForm from "./components/LoginForm";
import ProductList from "./components/ProductList";
import ShoppingCart from "./components/ShoppingCart";

import { getDemoConfig } from "./config/versions";

import {
  addToCart,
  increaseQuantity,
  decreaseQuantity,
  removeFromCart,
  calculateCartCount,
} from "./utils/cart";

export default function DemoShop({ version }) {
  const config = getDemoConfig(version);

  const [user, setUser] = useState(null);
  const [cart, setCart] = useState([]);

  const cartCount = calculateCartCount(cart);

  function handleAddToCart(product) {
    setCart((currentCart) =>
      addToCart(currentCart, product)
    );
  }

  function handleIncrease(productId) {
    setCart((currentCart) =>
      increaseQuantity(currentCart, productId)
    );
  }

  function handleDecrease(productId) {
    setCart((currentCart) =>
      decreaseQuantity(currentCart, productId)
    );
  }

  function handleRemove(productId) {
    setCart((currentCart) =>
      removeFromCart(currentCart, productId)
    );
  }

  return (
    <div
      data-testid="demo-shop"
      className="flex min-h-screen flex-col bg-slate-50 text-slate-900 [color-scheme:light]"
    >
      <DemoHeader
        version={version}
        aboutPath={config.aboutPath}
        cartCount={cartCount}
      />

      <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-8 sm:px-6 sm:py-10">
        <section className="mb-8 rounded-2xl border border-blue-100 bg-gradient-to-br from-blue-50 to-blue-100 p-6 sm:p-10">
          <p className="mb-3 text-xs font-bold uppercase tracking-widest text-blue-700">
            Welcome to DemoShop
          </p>

          <h1 className="text-3xl font-bold tracking-tight sm:text-4xl lg:text-5xl">
            Shop everyday essentials
          </h1>

          <p className="mt-4 max-w-xl leading-relaxed text-slate-600">
            Explore our collection of electronics and accessories.
            Find the essentials that fit your everyday needs.
          </p>
        </section>

        <div className="grid min-w-0 items-start gap-8 lg:grid-cols-[minmax(0,1fr)_360px]">
          <ProductList
            config={config}
            onAddToCart={handleAddToCart}
          />

          <aside
            aria-label="Account and shopping cart"
            className="min-w-0 space-y-6"
          >
            <LoginForm
              config={config}
              user={user}
              onLogin={setUser}
              onLogout={() => setUser(null)}
            />

            <ShoppingCart
              cart={cart}
              config={config}
              onIncrease={handleIncrease}
              onDecrease={handleDecrease}
              onRemove={handleRemove}
            />
          </aside>
        </div>
      </main>

      <footer className="mt-10 border-t border-slate-200 bg-white">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-3 px-4 py-6 text-sm text-slate-500 sm:px-6">
          <span>
            DemoShop — Electronics and accessories
          </span>

          <a
            href="/"
            className="font-medium hover:text-blue-600"
          >
            Return to ShipGuard AI
          </a>
        </div>
      </footer>
    </div>
  );
}
