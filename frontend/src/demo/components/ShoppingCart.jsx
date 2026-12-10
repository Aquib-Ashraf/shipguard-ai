import {
  calculateCartCount,
  calculateCartTotal,
} from "../utils/cart";

import { formatCurrency } from "../utils/formatCurrency";

export default function ShoppingCart({
  cart,
  config,
  onIncrease,
  onDecrease,
  onRemove,
}) {
  const count = calculateCartCount(cart);
  const total = calculateCartTotal(cart, config);

  return (
    <section
      id="shopping-cart"
      aria-labelledby="cart-heading"
      data-testid="shopping-cart"
      className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm"
    >
      <div className="mb-5 flex items-center justify-between gap-3">
        <h2
          id="cart-heading"
          className="text-xl font-semibold"
        >
          Shopping cart
        </h2>

        <span
          aria-live="polite"
          className="rounded-full bg-blue-50 px-3 py-1 text-sm font-medium text-blue-700"
        >
          <span data-testid="cart-count">
            {count}
          </span>{" "}
          {count === 1 ? "item" : "items"}
        </span>
      </div>

      {cart.length === 0 ? (
        <div
          data-testid="empty-cart"
          className="rounded-lg bg-slate-50 px-4 py-10 text-center"
        >
          <p
            aria-hidden="true"
            className="mb-3 text-4xl"
          >
            🛒
          </p>

          <p className="font-medium">
            Your cart is empty.
          </p>

          <p className="mt-2 text-sm text-slate-500">
            Add products to start shopping.
          </p>
        </div>
      ) : (
        <ul className="divide-y divide-slate-200">
          {cart.map((item) => (
            <li
              key={item.id}
              data-testid="cart-item"
              data-product-id={item.id}
              className="py-5"
            >
              <div className="flex items-start gap-3">
                <div
                  aria-hidden="true"
                  className="flex h-12 w-12 shrink-0 items-center justify-center rounded-lg bg-slate-100 text-2xl"
                >
                  {item.icon}
                </div>

                <div className="min-w-0 flex-1">
                  <h3 className="font-semibold">
                    {item.name}
                  </h3>

                  <p className="mt-1 text-sm text-slate-500">
                    {formatCurrency(item.price)} each
                  </p>

                  <div className="mt-3 flex items-center gap-3">
                    <button
                      type="button"
                      data-testid="decrease-quantity"
                      aria-label={`Decrease ${item.name} quantity`}
                      disabled={item.quantity <= 1}
                      onClick={() => onDecrease(item.id)}
                      className="h-8 w-8 rounded-md border border-slate-300 font-medium hover:bg-slate-100 disabled:cursor-not-allowed disabled:opacity-40"
                    >
                      −
                    </button>

                    <span
                      data-testid="item-quantity"
                      aria-live="polite"
                      className="min-w-5 text-center font-medium"
                    >
                      {item.quantity}
                    </span>

                    <button
                      type="button"
                      data-testid="increase-quantity"
                      aria-label={`Increase ${item.name} quantity`}
                      onClick={() => onIncrease(item.id)}
                      className="h-8 w-8 rounded-md border border-slate-300 font-medium hover:bg-slate-100"
                    >
                      +
                    </button>
                  </div>

                  <p className="mt-3 text-sm font-medium">
                    Subtotal:{" "}
                    <span data-testid="item-subtotal">
                      {formatCurrency(
                        item.price * item.quantity
                      )}
                    </span>
                  </p>
                </div>

                <button
                  type="button"
                  data-testid="remove-item"
                  aria-label={`Remove ${item.name} from cart`}
                  onClick={() => onRemove(item.id)}
                  className="text-xs font-medium text-red-600 hover:text-red-800"
                >
                  Remove
                </button>
              </div>
            </li>
          ))}
        </ul>
      )}

      <div className="mt-5 border-t border-slate-200 pt-5">
        <div className="flex items-center justify-between">
          <span className="font-semibold">
            Cart total
          </span>

          <strong
            data-testid="cart-total"
            aria-live="polite"
            className="text-2xl text-slate-900"
          >
            {formatCurrency(total)}
          </strong>
        </div>
      </div>
    </section>
  );
}
