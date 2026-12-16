export function escapeHtml(value = "") {
  return String(value).replace(/[&<>"']/g, (character) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  })[character]);
}

export function formatDate(value) {
  const timestamp = value.replace(" ", "T");
  const zone = /(?:Z|[+-]\d{2}(?::?\d{2})?)$/i.test(timestamp) ? "" : "Z";
  const date = new Date(timestamp + zone);
  return new Intl.DateTimeFormat("en", { month: "short", day: "numeric", year: "numeric" }).format(date);
}
