export function addToCart(cart, product) {
  const existingItem = cart.find(
    (item) => item.id === product.id
  );

  if (existingItem) {
    return cart.map((item) =>
      item.id === product.id
        ? { ...item, quantity: item.quantity + 1 }
        : item
    );
  }

  return [
    ...cart,
    {
      ...product,
      quantity: 1,
    },
  ];
}

export function increaseQuantity(cart, productId) {
  return cart.map((item) =>
    item.id === productId
      ? { ...item, quantity: item.quantity + 1 }
      : item
  );
}

export function decreaseQuantity(cart, productId) {
  return cart.map((item) =>
    item.id === productId
      ? {
          ...item,
          quantity: Math.max(1, item.quantity - 1),
        }
      : item
  );
}

export function removeFromCart(cart, productId) {
  return cart.filter(
    (item) => item.id !== productId
  );
}

export function calculateCartCount(cart) {
  return cart.reduce(
    (count, item) => count + item.quantity,
    0
  );
}

export function calculateCartTotal(cart, config) {
  return cart.reduce((total, item) => {
    const quantity = config.ignoreCartQuantity
      ? 1
      : item.quantity;

    return total + item.price * quantity;
  }, 0);
}
