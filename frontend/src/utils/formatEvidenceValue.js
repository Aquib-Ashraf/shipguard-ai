export function formatEvidenceValue(value) {
  if (value === null || value === undefined) {
    return "Not available";
  }

  if (typeof value === "boolean") {
    return value ? "true" : "false";
  }

  if (value === "") {
    return '"" (empty string)';
  }

  return String(value);
}
