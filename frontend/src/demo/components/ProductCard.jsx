import { formatCurrency } from "../utils/formatCurrency";

export default function ProductCard({
  product,
  onAddToCart,
}) {
  return (
    <article
      data-testid="product-card"
      data-product-id={product.id}
      className="flex flex-col rounded-xl border border-slate-200 bg-white p-5 shadow-sm"
    >
      <div
        aria-hidden="true"
        className="mb-4 flex h-36 items-center justify-center rounded-lg bg-slate-100 text-6xl"
      >
        {product.icon}
      </div>

      <h3 className="font-semibold">
        {product.name}
      </h3>

      <p className="mt-2 text-lg font-bold">
        {formatCurrency(product.price)}
      </p>

      <button
        type="button"
        data-testid={`add-${product.id}`}
        aria-label={`Add ${product.name} to cart`}
        onClick={() => onAddToCart(product)}
        className="mt-5 w-full rounded-lg bg-blue-600 px-3 py-2.5 text-sm font-medium text-white hover:bg-blue-700"
      >
        Add to cart
      </button>
    </article>
  );
}
