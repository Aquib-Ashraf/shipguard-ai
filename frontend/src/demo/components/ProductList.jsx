import { useState } from "react";
import ProductCard from "./ProductCard";
import { PRODUCTS } from "../data/products";
import { searchProducts } from "../utils/search";

export default function ProductList({
  config,
  onAddToCart,
}) {
  const [query, setQuery] = useState("");

  const filteredProducts = searchProducts(
    PRODUCTS,
    query,
    config
  );

  return (
    <section aria-labelledby="products-heading">
      <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
        <h2
          id="products-heading"
          className="text-xl font-semibold"
        >
          Products
        </h2>

        <p
          role="status"
          data-testid="product-count"
          className="text-sm text-slate-500"
        >
          {filteredProducts.length}{" "}
          {filteredProducts.length === 1
            ? "product"
            : "products"}
        </p>
      </div>

      <div className="mb-6">
        <label
          htmlFor="product-search"
          className="mb-2 block text-sm font-medium"
        >
          Search products
        </label>

        <div className="flex flex-wrap gap-2">
          <input
            id="product-search"
            data-testid="search-input"
            type="search"
            value={query}
            onChange={(event) =>
              setQuery(event.target.value)
            }
            placeholder="Search electronics and accessories..."
            className="min-w-0 flex-1 rounded-lg border border-slate-300 bg-white px-4 py-3 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
          />

          {query && (
            <button
              type="button"
              data-testid="clear-search"
              onClick={() => setQuery("")}
              className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium hover:bg-slate-100"
            >
              Clear
            </button>
          )}
        </div>
      </div>

      <div
        data-testid="product-list"
        className="grid grid-cols-1 gap-5 sm:grid-cols-2"
      >
        {filteredProducts.map((product) => (
          <ProductCard
            key={product.id}
            product={product}
            onAddToCart={onAddToCart}
          />
        ))}
      </div>

      {filteredProducts.length === 0 && (
        <div
          data-testid="empty-search-results"
          className="rounded-xl border border-dashed border-slate-300 bg-white px-6 py-12 text-center"
        >
          <p
            aria-hidden="true"
            className="mb-3 text-4xl"
          >
            🔍
          </p>

          <h3 className="text-lg font-semibold">
            No products found
          </h3>

          <p className="mt-2 text-sm text-slate-500">
            Try searching for a different product.
          </p>

          <button
            type="button"
            onClick={() => setQuery("")}
            className="mt-5 rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
          >
            View all products
          </button>
        </div>
      )}
    </section>
  );
}
