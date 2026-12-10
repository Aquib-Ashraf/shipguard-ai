export function getDemoOrigin() {
  const configuredOrigin =
    import.meta.env.VITE_DEMO_TARGET_ORIGIN;

  if (configuredOrigin) {
    return configuredOrigin.replace(/\/+$/, "");
  }

  if (window.location.port === "4173") {
    return "http://127.0.0.1:4173";
  }

  return "http://127.0.0.1:5173";
}

export function getDemoTarget(version = "buggy") {
  if (!["buggy", "fixed"].includes(version)) {
    throw new Error("Invalid DemoShop version.");
  }

  return `${getDemoOrigin()}/demo/${version}`;
}
