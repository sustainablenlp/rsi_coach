import { bindFormSave, escapeHtml, formatDate } from "./presentation.js";

export function createStudyView({ request, loadStats }) {
  const state = { category: "", subcategory: "", openCategories: new Set(), materials: [] };
  const list = document.querySelector("#material-list");
  const dialog = document.querySelector("#material-dialog");
  const form = document.querySelector("#material-form");
  const formError = document.querySelector("#form-error");
  let materialsRequestVersion = 0;

  async function loadMaterials() {
    const requestVersion = ++materialsRequestVersion;
    const params = new URLSearchParams({ sort: document.querySelector("#sort").value });
    if (state.category) params.set("category", state.category);
    if (state.subcategory) params.set("subcategory", state.subcategory);
    if (document.querySelector("#confidence-filter").value) params.set("confidence", document.querySelector("#confidence-filter").value);
    if (document.querySelector("#search").value.trim()) params.set("q", document.querySelector("#search").value.trim());
    try {
      const materials = await request(`/api/materials?${params}`);
      if (requestVersion !== materialsRequestVersion) return;
      state.materials = materials;
      renderMaterials();
    } catch (error) {
      if (requestVersion !== materialsRequestVersion || error.name === "AbortError") return;
      list.innerHTML = `<div class="empty-state"><span class="empty-icon">!</span><h3>Couldn’t load your library</h3><p>${escapeHtml(error.message)}</p></div>`;
    }
  }

  async function renderCategories() {
    const categories = await request("/api/categories");
    const tree = document.querySelector("#category-tree");
    tree.innerHTML = `<button class="category-select all-categories ${!state.category ? "active" : ""}" data-category="" aria-pressed="${!state.category}">All materials</button>${categories.map((category) => {
      const expanded = state.openCategories.has(category.name);
      return `<div class="category-group"><div class="category-row"><button class="category-select ${state.category === category.name && !state.subcategory ? "active" : ""}" data-category="${escapeHtml(category.name)}" aria-pressed="${state.category === category.name && !state.subcategory}">${escapeHtml(category.name)} <span>${category.count}</span></button><button class="tree-toggle" data-toggle-category="${escapeHtml(category.name)}" aria-label="${expanded ? "Collapse" : "Expand"} ${escapeHtml(category.name)} subcategories" aria-expanded="${expanded}">${expanded ? "−" : "+"}</button></div><div class="subcategory-list" ${expanded ? "" : "hidden"}>${category.subcategories.map((subcategory) => `<button class="subcategory-select ${state.category === category.name && state.subcategory === subcategory.name ? "active" : ""}" data-category="${escapeHtml(category.name)}" data-subcategory="${escapeHtml(subcategory.name)}" aria-pressed="${state.category === category.name && state.subcategory === subcategory.name}">${escapeHtml(subcategory.name)} <span>${subcategory.count}</span></button>`).join("")}</div></div>`;
    }).join("")}`;
    tree.querySelectorAll("[data-category]").forEach((button) => button.addEventListener("click", () => {
      state.category = button.dataset.category;
      state.subcategory = button.dataset.subcategory || "";
      if (state.category) state.openCategories.add(state.category);
      renderCategories();
      loadMaterials();
    }));
    tree.querySelectorAll("[data-toggle-category]").forEach((button) => button.addEventListener("click", () => {
      const category = button.dataset.toggleCategory;
      if (state.openCategories.has(category)) state.openCategories.delete(category);
      else state.openCategories.add(category);
      renderCategories();
    }));
  }

  function renderMaterials() {
    const materials = state.materials;
    renderActiveFilters();
    document.querySelector("#visible-count").textContent = String(materials.length).padStart(2, "0");
    document.querySelector("#footer-count").textContent = `${materials.length} ${materials.length === 1 ? "material" : "materials"}`;
    if (!materials.length) {
      const hasFilters = state.category || state.subcategory || document.querySelector("#search").value || document.querySelector("#confidence-filter").value;
      list.innerHTML = `<div class="empty-state"><span class="empty-icon">✳</span><h3>${hasFilters ? "No materials found" : "Your library starts here"}</h3><p>${hasFilters ? "Try changing your search or filters." : "Save a useful link, add what you’re learning, and track your confidence as you go."}</p>${hasFilters ? "" : '<button class="text-button" data-action="add">Add your first material →</button>'}</div>`;
      list.querySelector("[data-action='add']")?.addEventListener("click", () => openDialog());
      return;
    }
    list.innerHTML = materials.map((material, index) => `<article class="material-card" style="--i:${index}">
      <div class="material-index">${String(index + 1).padStart(2, "0")}</div>
      <div class="material-main"><div class="material-meta"><span class="category-label">${escapeHtml(material.category)}</span>${material.subcategory ? `<span class="meta-divider">/</span><span>${escapeHtml(material.subcategory)}</span>` : ""}</div>
        <h3><a href="${escapeHtml(material.url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(material.title)} <span aria-hidden="true">↗</span></a></h3>
        ${material.notes ? `<p class="material-notes">${escapeHtml(material.notes)}</p>` : ""}
        <span class="material-date">UPDATED ${escapeHtml(formatDate(material.updated_at))}</span></div>
      <div class="material-side"><span class="confidence-badge ${material.confidence.toLowerCase()}"><i></i>${escapeHtml(material.confidence)}</span><button class="edit-button" data-id="${material.id}" aria-label="Edit ${escapeHtml(material.title)}">Edit <span aria-hidden="true">↗</span></button></div>
    </article>`).join("");
    list.querySelectorAll(".edit-button").forEach((button) => button.addEventListener("click", () => openDialog(Number(button.dataset.id))));
  }

  function renderActiveFilters() {
    const container = document.querySelector("#active-filters");
    const selected = [];
    if (state.category) selected.push(state.subcategory ? `${state.category} / ${state.subcategory}` : state.category);
    const confidence = document.querySelector("#confidence-filter").value;
    if (confidence) selected.push(`${confidence} confidence`);
    container.innerHTML = selected.map((label) => `<span class="filter-chip">${escapeHtml(label)}</span>`).join("");
    const hasFilters = Boolean(state.category || confidence || document.querySelector("#search").value.trim());
    if (hasFilters) container.innerHTML += '<button class="clear-filters" type="button">Clear filters ×</button>';
    container.querySelector(".clear-filters")?.addEventListener("click", () => {
      state.category = "";
      state.subcategory = "";
      document.querySelector("#confidence-filter").value = "";
      document.querySelector("#search").value = "";
      renderCategories();
      loadMaterials();
    });
  }

  let initialMaterial = null;

  function materialFormValues() {
    return Object.fromEntries(new FormData(form).entries());
  }

  function openDialog(materialId = null) {
    if (materialSavePending()) return;
    form.reset();
    formError.textContent = "";
    document.querySelector("#material-id").value = "";
    const material = state.materials.find((item) => item.id === materialId);
    document.querySelector("#form-title").textContent = material ? "Edit material" : "New material";
    document.querySelector("#form-eyebrow").textContent = material ? "UPDATE YOUR LIBRARY" : "ADD TO YOUR LIBRARY";
    document.querySelector("#save-button").innerHTML = material ? "Save changes <span aria-hidden=\"true\">↗</span>" : "Save material <span aria-hidden=\"true\">↗</span>";
    if (material) {
      document.querySelector("#material-id").value = material.id;
      for (const field of ["title", "url", "category", "subcategory", "notes"]) document.querySelector(`#${field}`).value = material[field];
      form.querySelector(`[name="confidence"][value="${material.confidence}"]`).checked = true;
    }
    initialMaterial = material ? materialFormValues() : null;
    dialog.showModal();
    document.querySelector("#title").focus();
  }

  const materialSavePending = bindFormSave(form, async () => {
    formError.textContent = "";
    const values = materialFormValues();
    const id = document.querySelector("#material-id").value;
    if (id && !initialMaterial) return;
    const payload = id
      ? Object.fromEntries(Object.entries(values).filter(([field, value]) => value.trim() !== initialMaterial[field]?.trim()))
      : values;
    try {
      await request(id ? `/api/materials/${id}` : "/api/materials", { method: id ? "PUT" : "POST", body: JSON.stringify(payload) });
      dialog.close();
      await renderCategories();
      await loadMaterials();
      await loadStats();
    } catch (error) {
      if (error.name === "AbortError") return;
      formError.textContent = error.message;
    }
  });

  document.querySelector("#add-button").addEventListener("click", () => openDialog());
  document.querySelector("#close-dialog").addEventListener("click", () => dialog.close());
  document.querySelector("#cancel-dialog").addEventListener("click", () => dialog.close());
  for (const selector of ["#confidence-filter", "#sort"]) document.querySelector(selector).addEventListener("change", loadMaterials);
  let searchTimer;
  document.querySelector("#search").addEventListener("input", () => {
    materialsRequestVersion += 1;
    window.clearTimeout(searchTimer);
    searchTimer = window.setTimeout(loadMaterials, 180);
  });

  function reset() {
    initialMaterial = null;
    materialsRequestVersion += 1;
    window.clearTimeout(searchTimer);
    state.category = "";
    state.subcategory = "";
    state.openCategories.clear();
    state.materials = [];
    document.querySelector("#category-tree").replaceChildren();
    document.querySelector("#active-filters").replaceChildren();
    document.querySelector("#search").value = "";
    document.querySelector("#confidence-filter").value = "";
    document.querySelector("#visible-count").textContent = "00";
    document.querySelector("#footer-count").textContent = "0 materials";
    list.replaceChildren();
    form.reset();
  }

  return { load: () => Promise.allSettled([renderCategories(), loadMaterials()]), reset };
}
