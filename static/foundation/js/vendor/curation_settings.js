// curation-settings.js
/* Curation settings (gear next to the JSON toggle).
   Client side VISIBILITY ONLY: hides Recommended/Optional fields in the form.
   The JSON viewer and the downloaded metadata are never changed. */

const STORAGE_KEY = "smecs.curationVisibleLevels";
const DEFAULT_LEVEL = "optional"; // for properties without a configured level

export function setupCurationSettings() {
  const button = document.getElementById("curationSettingsBtn");
  const popover = document.getElementById("curationSettingsPopover");
  const levelData = document.getElementById("property-levels-data");
  if (!button || !popover || !levelData) return; // not the ConnOSS curation page

  const propertyLevels = JSON.parse(levelData.textContent) || {};
  const checkboxes = popover.querySelectorAll("input[data-level]");

  // Restore the user's last choice
  const stored = readStoredLevels();
  if (stored) {
    checkboxes.forEach((checkbox) => {
      if (!checkbox.disabled) checkbox.checked = stored.includes(checkbox.dataset.level);
    });
  }

  // Show or hide fields according to the ticked levels
  const apply = () => {
    const visible = [...checkboxes].filter((c) => c.checked).map((c) => c.dataset.level);
    document.querySelectorAll("#metadata-form .form-group[data-property]").forEach((group) => {
      const level = propertyLevels[group.dataset.property] || DEFAULT_LEVEL;
      group.classList.toggle("curation-hidden", !visible.includes(level));
    });
    markEmptyTabs();
    updateLevelInfo(visible); // NEW: update the "Active metadata levels" bar
    storeLevels(visible);
  };
  checkboxes.forEach((checkbox) => checkbox.addEventListener("change", apply));

  // NEW: keep setOpen so "All settings" can open the popover
  const setOpen = setupPopover(button, popover);
  const currentLevels = () => [...checkboxes].filter((c) => c.checked).map((c) => c.dataset.level);
  setupLevelInfo(setOpen, () => updateLevelInfo(currentLevels()));
  apply();
}

// Open or close the popover: gear click, click outside, Esc
function setupPopover(button, popover) {
  const setOpen = (open) => {
    popover.hidden = !open;
    button.setAttribute("aria-expanded", String(open));
  };
  button.addEventListener("click", (event) => {
    event.preventDefault();
    event.stopPropagation();
    setOpen(popover.hidden);
  });
  popover.addEventListener("click", (event) => event.stopPropagation());
  document.addEventListener("click", () => setOpen(false));
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && !popover.hidden) {
      setOpen(false);
      button.focus();
    }
  });
  return setOpen; // NEW
}

// Dim tabs whose fields are all hidden (they stay clickable,
// so Download JSON on the last tab is always reachable)
function markEmptyTabs() {
  document.querySelectorAll(".tab-content_ext .tab").forEach((tab) => {
    const groups = [...tab.querySelectorAll(".form-group[data-property]")];
    const empty = groups.length > 0 && groups.every((g) => g.classList.contains("curation-hidden"));
    const link = document.querySelector(`.tab-links_ext a[href="#${tab.id}"]`);
    if (link) link.parentElement.classList.toggle("curation-empty-tab", empty);
  });
}

// Remember the choice in this browser
function readStoredLevels() {
  try {
    const value = JSON.parse(localStorage.getItem(STORAGE_KEY));
    return Array.isArray(value) ? value : null;
  } catch {
    return null;
  }
}
function storeLevels(levels) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(levels));
  } catch {
    /* storage unavailable: choice just isn't remembered */
  }
}

// ---------- Active metadata levels bar ----------
const LEVELS = ["minimum", "recommended", "optional"];
const LEVEL_LABELS = { minimum: "Minimum", recommended: "Recommended", optional: "Optional" };
const COLLAPSE_KEY = "smecs.levelInfoCollapsed";

function updateLevelInfo(visible) {
  const allOn = LEVELS.every((level) => visible.includes(level));
  const collapsed = readCollapsed();
  const activeText = LEVELS.filter((l) => visible.includes(l)).map((l) => LEVEL_LABELS[l]).join(" + ");

  document.querySelectorAll(".level-info").forEach((info) => {
    info.hidden = allOn; // all levels shown -> no bar
    info.classList.toggle("is-collapsed", collapsed);
    info.querySelectorAll(".level-pill").forEach((pill) => {
      pill.classList.toggle("is-on", visible.includes(pill.dataset.level));
    });
    info.querySelector(".level-chip-text").textContent = activeText;
    info.querySelector(".level-chip").dataset.tooltip = `Active: ${activeText}. Click to expand.`;
  });
}

function setupLevelInfo(setOpen, refresh) {
  document.querySelectorAll(".level-settings-btn").forEach((btn) =>
    btn.addEventListener("click", (event) => {
      event.stopPropagation(); // don't let the outside-click handler close it again
      setOpen(true);
    }));
  document.querySelectorAll(".level-collapse").forEach((btn) =>
    btn.addEventListener("click", () => { storeCollapsed(true); refresh(); }));
  document.querySelectorAll(".level-chip").forEach((btn) =>
    btn.addEventListener("click", () => { storeCollapsed(false); refresh(); }));
}

function readCollapsed() {
  try { return localStorage.getItem(COLLAPSE_KEY) === "true"; } catch { return false; }
}
function storeCollapsed(value) {
  try { localStorage.setItem(COLLAPSE_KEY, String(value)); } catch { /* not remembered */ }
}