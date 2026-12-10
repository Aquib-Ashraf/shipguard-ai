export function searchProducts(products, query, config) {
  const normalizedQuery = query.trim().toLowerCase();

  if (!normalizedQuery) {
    return products;
  }

  if (
    config.expandedHeadphonesSearch &&
    normalizedQuery === "headphones"
  ) {
    return products;
  }

  return products.filter((product) =>
    product.name.toLowerCase().includes(normalizedQuery)
  );
}
