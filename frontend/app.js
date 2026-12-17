import { createAuthController } from "./auth/client.js";
import { createRecruitingView } from "./recruiting.js";
import { createStudyView } from "./study.js";

let activePanel = "study-panel";
let activeUserId = null;
let sessionRevision = 0;

const authMessage = document.querySelector("#auth-message");
const authController = createAuthController({
  onSessionChange: syncAuthUi,
  onMessage: (message) => { authMessage.textContent = message; },
});
const study = createStudyView({ request, loadStats });
const recruiting = createRecruitingView({ request, loadStats });

async function request(path, options = {}) {
  const revision = sessionRevision;
  const expectedUserId = activeUserId;
  if (!expectedUserId) throw new DOMException("Session changed", "AbortError");
  const { token, userId } = await authController.sessionCredentials();
  if (revision !== sessionRevision || userId !== expectedUserId) {
    throw new DOMException("Session changed", "AbortError");
  }
  const headers = {
    "Content-Type": "application/json",
    ...options.headers,
    Authorization: `Bearer ${token}`,
  };

  const response = await fetch(path, { ...options, headers });
  const payload = await response.json();
  if (revision !== sessionRevision) throw new DOMException("Session changed", "AbortError");
  if (!response.ok) throw new Error(payload.error || "Something went wrong");
  return payload;
}

function showStats(total, opportunities) {
  for (const selector of ["#total-count", "#study-nav-count"]) {
    document.querySelector(selector).textContent = String(total).padStart(2, "0");
  }
  for (const selector of ["#recruiting-total-count", "#recruiting-nav-count"]) {
    document.querySelector(selector).textContent = String(opportunities).padStart(2, "0");
  }
}

async function loadStats() {
  try {
    const stats = await request("/api/stats");
    showStats(stats.total, stats.opportunities);
  } catch (error) {
    if (error.name !== "AbortError") console.error("Could not load library count", error);
  }
}

function syncAuthUi(session, user = session?.user) {
  const signedIn = Boolean(session && user);
  document.querySelector("#auth-gate").hidden = signedIn;
  document.querySelector("#app-shell").hidden = !signedIn;
  document.querySelector("#account-email").textContent = signedIn ? user.email || "Signed in" : "";
  document.querySelector("#sign-out-button").hidden = !signedIn;

  const nextUserId = signedIn ? user.id : null;
  if (nextUserId === activeUserId) return;
  activeUserId = nextUserId;
  sessionRevision += 1;
  document.querySelectorAll("dialog[open]").forEach((dialog) => dialog.close());
  study.reset();
  recruiting.reset();
  showStats(0, 0);

  if (signedIn) Promise.allSettled([study.load(), recruiting.load(), loadStats()]);
}

for (const button of document.querySelectorAll(".major-tab")) {
  button.addEventListener("click", () => {
    activePanel = button.dataset.panel;
    document.querySelectorAll(".major-tab").forEach((tab) => {
      const selected = tab === button;
      tab.classList.toggle("active", selected);
      tab.setAttribute("aria-selected", String(selected));
    });
    document.querySelectorAll(".page-panel").forEach((panel) => {
      const active = panel.id === activePanel;
      panel.hidden = !active;
      panel.classList.toggle("active", active);
    });
    if (activePanel === "recruiting-panel") recruiting.refresh();
  });
}
document.addEventListener("keydown", (event) => {
  if (activeUserId && (event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
    const search = activePanel === "recruiting-panel" ? document.querySelector("#recruiting-search") : document.querySelector("#search");
    event.preventDefault();
    search.focus();
  }
});

authController.bind();
authController.initialize().catch((error) => {
  authMessage.textContent = error.message;
});
