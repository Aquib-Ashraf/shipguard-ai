const DEMO_VERSIONS = Object.freeze({
  buggy: Object.freeze({
    relaxedPasswordCheck: true,
    expandedHeadphonesSearch: true,
    ignoreCartQuantity: true,
    aboutPath: "/api/demo/buggy/about",
  }),

  fixed: Object.freeze({
    relaxedPasswordCheck: false,
    expandedHeadphonesSearch: false,
    ignoreCartQuantity: false,
    aboutPath: "/api/demo/fixed/about",
  }),
});

export function getDemoConfig(version) {
  if (!Object.hasOwn(DEMO_VERSIONS, version)) {
    throw new Error("Unsupported DemoShop version.");
  }

  return DEMO_VERSIONS[version];
}
