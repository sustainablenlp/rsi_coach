import { bindFormSave, escapeHtml, formatDate } from "./presentation.js";

const OPPORTUNITY_FIELDS = ["company", "role", "job_url", "status", "notes"];

export function createRecruitingView({ request, loadStats }) {
  const state = { opportunities: [], areas: null };
  const recruitingList = document.querySelector("#recruiting-list");
  const opportunityDialog = document.querySelector("#opportunity-dialog");
  const opportunityForm = document.querySelector("#opportunity-form");
  const opportunityAreaFields = document.querySelector("#opportunity-area-fields");
  const opportunityAreaStatus = document.querySelector("#opportunity-area-status");
  const conversationDialog = document.querySelector("#conversation-dialog");
  const conversationForm = document.querySelector("#conversation-form");
  let initialCoreFields = null;
  let initialAreaDetails = null;
  let opportunitiesRequestVersion = 0;
  let recruitingSearchTimer;

  function formatPlainDate(value) {
    if (!value) return "";
    return new Intl.DateTimeFormat("en", { month: "short", day: "numeric", year: "numeric" }).format(new Date(`${value}T00:00:00`));
  }

  async function loadRecruitingAreas() {
    const areas = await request("/api/recruiting/areas");
    state.areas = areas;
    const filter = document.querySelector("#recruiting-area-filter");
    const selectedArea = filter.value;
    filter.innerHTML = '<option value="">All areas</option>' + areas.map((area) => `<option value="${escapeHtml(area)}">${escapeHtml(area)}</option>`).join("");
    filter.value = areas.includes(selectedArea) ? selectedArea : "";
  }

  async function loadOpportunities() {
    const requestVersion = ++opportunitiesRequestVersion;
    const params = new URLSearchParams({ sort: document.querySelector("#recruiting-sort").value });
    const status = document.querySelector("#recruiting-status-filter").value;
    const area = document.querySelector("#recruiting-area-filter").value;
    const query = document.querySelector("#recruiting-search").value.trim();
    if (status) params.set("status", status);
    if (area) params.set("area", area);
    if (query) params.set("q", query);
    try {
      const opportunities = await request(`/api/recruiting?${params}`);
      if (requestVersion !== opportunitiesRequestVersion) return;
      state.opportunities = opportunities;
      renderOpportunities();
    } catch (error) {
      if (requestVersion !== opportunitiesRequestVersion || error.name === "AbortError") return;
      recruitingList.innerHTML = `<div class="empty-state"><span class="empty-icon">!</span><h3>Couldn’t load recruiting notes</h3><p>${escapeHtml(error.message)}</p></div>`;
    }
  }

  function renderOpportunities() {
    const opportunities = state.opportunities;
    document.querySelector("#recruiting-visible-count").textContent = String(opportunities.length).padStart(2, "0");
    document.querySelector("#recruiting-footer-count").textContent = `${opportunities.length} ${opportunities.length === 1 ? "opportunity" : "opportunities"}`;
    if (!opportunities.length) {
      const hasFilters = document.querySelector("#recruiting-search").value || document.querySelector("#recruiting-status-filter").value || document.querySelector("#recruiting-area-filter").value;
      recruitingList.innerHTML = `<div class="empty-state"><span class="empty-icon">✳</span><h3>${hasFilters ? "No opportunities found" : "Your pipeline starts here"}</h3><p>${hasFilters ? "Try changing your search or filters." : "Keep role details and every recruiter or interviewer conversation together."}</p>${hasFilters ? "" : '<button class="text-button" data-action="add-opportunity">Add your first opportunity →</button>'}</div>`;
      recruitingList.querySelector("[data-action='add-opportunity']")?.addEventListener("click", () => openOpportunityDialog());
      return;
    }
    recruitingList.innerHTML = opportunities.map((opportunity, index) => {
      const details = Object.entries(opportunity.details || {});
      const conversations = opportunity.conversations || [];
      return `<article class="opportunity-card" style="--i:${index}">
        <div class="material-index">${String(index + 1).padStart(2, "0")}</div>
        <div class="opportunity-main">
          <div class="material-meta"><span class="category-label">${escapeHtml(opportunity.company)}</span><span class="meta-divider">/</span><span>${escapeHtml(opportunity.status)}</span></div>
          <h3>${opportunity.job_url ? `<a href="${escapeHtml(opportunity.job_url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(opportunity.role)} <span aria-hidden="true">↗</span></a>` : escapeHtml(opportunity.role)}</h3>
          ${opportunity.notes ? `<p class="material-notes">${escapeHtml(opportunity.notes)}</p>` : ""}
          ${details.length ? `<div class="detail-chips">${details.map(([area, value]) => `<span class="detail-chip"><b>${escapeHtml(area)}</b>${escapeHtml(value)}</span>`).join("")}</div>` : ""}
          ${conversations.length ? `<details class="conversation-history"><summary>${conversations.length} ${conversations.length === 1 ? "conversation" : "conversations"} logged <span>· latest ${escapeHtml(formatPlainDate(conversations[0].conversation_date))}</span></summary><div class="conversation-list">${conversations.map((entry) => `<article class="conversation-entry"><div class="conversation-entry-heading"><b>${escapeHtml(formatPlainDate(entry.conversation_date))}</b>${entry.contact ? `<span>${escapeHtml(entry.contact)}${entry.contact_role ? ` · ${escapeHtml(entry.contact_role)}` : ""}</span>` : entry.contact_role ? `<span>${escapeHtml(entry.contact_role)}</span>` : ""}</div><p>${escapeHtml(entry.notes)}</p></article>`).join("")}</div></details>` : '<p class="no-conversations">No conversations logged yet.</p>'}
          <span class="material-date">UPDATED ${escapeHtml(formatDate(opportunity.updated_at))}</span>
        </div>
        <div class="opportunity-side"><span class="status-badge ${opportunity.status.toLowerCase()}">${escapeHtml(opportunity.status)}</span><button class="edit-button" data-edit-opportunity="${opportunity.id}">Edit <span aria-hidden="true">↗</span></button><button class="edit-button log-conversation-button" data-log-conversation="${opportunity.id}">＋ Log conversation</button></div>
      </article>`;
    }).join("");
    recruitingList.querySelectorAll("[data-edit-opportunity]").forEach((button) => button.addEventListener("click", () => openOpportunityDialog(Number(button.dataset.editOpportunity))));
    recruitingList.querySelectorAll("[data-log-conversation]").forEach((button) => button.addEventListener("click", () => openConversationDialog(Number(button.dataset.logConversation))));
  }

  function readOpportunityFields() {
    return Object.fromEntries(OPPORTUNITY_FIELDS.map((field) => [field, opportunityForm.elements[field].value.trim()]));
  }

  function openOpportunityDialog(opportunityId = null) {
    if (opportunitySavePending()) return;
    const opportunity = state.opportunities.find((item) => item.id === opportunityId);
    if (opportunityId !== null && !opportunity) return;
    opportunityForm.reset();
    document.querySelector("#opportunity-form-error").textContent = "";
    document.querySelector("#opportunity-id").value = "";
    document.querySelector("#opportunity-form-title").textContent = opportunityId ? "Edit opportunity" : "New opportunity";
    document.querySelector("#opportunity-form-eyebrow").textContent = opportunityId ? "UPDATE YOUR PIPELINE" : "ADD TO YOUR PIPELINE";
    document.querySelector("#save-opportunity-button").innerHTML = opportunityId ? 'Save changes <span aria-hidden="true">↗</span>' : 'Save opportunity <span aria-hidden="true">↗</span>';
    // Build the fields on open so a late areas response cannot replace an active draft.
    initialAreaDetails = state.areas ? { ...opportunity?.details } : null;
    opportunityAreaStatus.hidden = initialAreaDetails !== null;
    if (initialAreaDetails === null) {
      loadRecruitingAreas().catch(() => {
        // The dialog already tells the user the area fields are unavailable.
      });
    }
    opportunityAreaFields.innerHTML = (state.areas ?? []).map((area, index) => `<label class="field area-field">${escapeHtml(area)}<textarea name="area-${index}" data-area="${escapeHtml(area)}" rows="2" placeholder="Add details, context, or open questions…"></textarea></label>`).join("");
    for (const textarea of opportunityAreaFields.querySelectorAll("textarea")) {
      const area = textarea.dataset.area;
      textarea.value = initialAreaDetails[area] ?? "";
      initialAreaDetails[area] = textarea.value.trim();
    }
    if (opportunity) {
      document.querySelector("#opportunity-id").value = opportunity.id;
      for (const field of OPPORTUNITY_FIELDS) opportunityForm.elements[field].value = opportunity[field] ?? "";
    }
    // Snapshot what the form displays so a concurrent edit to an untouched field survives.
    initialCoreFields = opportunity ? readOpportunityFields() : null;
    opportunityDialog.showModal();
    document.querySelector("#opportunity-company").focus();
  }

  const opportunitySavePending = bindFormSave(opportunityForm, async () => {
    const fields = readOpportunityFields();
    const payload = initialCoreFields === null ? fields : Object.fromEntries(
      Object.entries(fields).filter(([field, value]) => value !== initialCoreFields[field]),
    );
    if (initialAreaDetails !== null) {
      const details = {};
      for (const textarea of opportunityAreaFields.querySelectorAll("textarea")) {
        const area = textarea.dataset.area;
        const value = textarea.value.trim();
        // Keep an explicit blank when the user clears an existing note.
        if (value !== (initialAreaDetails[area] ?? "").trim()) details[area] = value;
      }
      if (Object.keys(details).length) payload.details = details;
    }
    const id = document.querySelector("#opportunity-id").value;
    try {
      await request(id ? `/api/recruiting/${id}` : "/api/recruiting", { method: id ? "PUT" : "POST", body: JSON.stringify(payload) });
      opportunityDialog.close();
      await loadOpportunities();
      await loadStats();
    } catch (error) {
      if (error.name === "AbortError") return;
      document.querySelector("#opportunity-form-error").textContent = error.message;
    }
  });

  function localDateInputValue() {
    const now = new Date();
    return `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}-${String(now.getDate()).padStart(2, "0")}`;
  }

  function openConversationDialog(opportunityId) {
    if (conversationSavePending()) return;
    const opportunity = state.opportunities.find((item) => item.id === opportunityId);
    if (!opportunity) return;
    conversationForm.reset();
    document.querySelector("#conversation-form-error").textContent = "";
    document.querySelector("#conversation-opportunity-id").value = opportunity.id;
    document.querySelector("#conversation-company-title").textContent = `${opportunity.company} · ${opportunity.role}`;
    document.querySelector("#conversation-date").value = localDateInputValue();
    conversationDialog.showModal();
    document.querySelector("#conversation-notes").focus();
  }

  const conversationSavePending = bindFormSave(conversationForm, async () => {
    const id = document.querySelector("#conversation-opportunity-id").value;
    const payload = Object.fromEntries(new FormData(conversationForm).entries());
    delete payload.opportunity_id;
    try {
      await request(`/api/recruiting/${id}/conversations`, { method: "POST", body: JSON.stringify(payload) });
      conversationDialog.close();
      await loadOpportunities();
      await loadStats();
    } catch (error) {
      if (error.name === "AbortError") return;
      document.querySelector("#conversation-form-error").textContent = error.message;
    }
  });

  document.querySelector("#add-opportunity-button").addEventListener("click", () => openOpportunityDialog());
  for (const button of document.querySelectorAll("[data-close]")) button.addEventListener("click", () => document.querySelector(`#${button.dataset.close}`).close());
  for (const selector of ["#recruiting-status-filter", "#recruiting-area-filter", "#recruiting-sort"]) document.querySelector(selector).addEventListener("change", loadOpportunities);
  document.querySelector("#recruiting-search").addEventListener("input", () => {
    opportunitiesRequestVersion += 1;
    window.clearTimeout(recruitingSearchTimer);
    recruitingSearchTimer = window.setTimeout(loadOpportunities, 180);
  });

  function reset() {
    opportunitiesRequestVersion += 1;
    window.clearTimeout(recruitingSearchTimer);
    state.opportunities = [];
    state.areas = null;
    initialCoreFields = null;
    initialAreaDetails = null;
    opportunityAreaFields.replaceChildren();
    recruitingList.replaceChildren();
    document.querySelector("#recruiting-visible-count").textContent = "00";
    document.querySelector("#recruiting-footer-count").textContent = "0 opportunities";
    document.querySelector("#recruiting-search").value = "";
    document.querySelector("#recruiting-status-filter").value = "";
    document.querySelector("#recruiting-area-filter").value = "";
    opportunityForm.reset();
    conversationForm.reset();
  }

  return {
    load: () => Promise.allSettled([loadRecruitingAreas(), loadOpportunities()]),
    refresh: loadOpportunities,
    reset,
  };
}
