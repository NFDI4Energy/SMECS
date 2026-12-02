// init.js

import { setupForm } from "./form-utils.js";
import { initializeTaggingFields } from "./tagging.js";
import { setupTables } from "./table-utils.js";
import { setupDownload } from "./download.js";
import { setupUI, loadpage, initCaptcha, setupInputSourceToggle, setupTokenVisibilityToggle } from "./ui.js";
import { initializeDynamicDropdowns } from "./dropdown-utils.js";
import { setMandatoryFieldsFromSchema } from "./schema-utils.js";
import { setupCurationSettings } from "./curation_settings.js";
// Entry point: called when DOM is fully loaded
document.addEventListener("DOMContentLoaded", () => {
  // Core page controls work for every curation schema. Register them before
  // the CodeMeta-specific form, table, dropdown, and schema initializers.
  setupUI();
  setupCurationSettings();
  setupForm();
  setupDownload();
  initCaptcha();
  loadpage();
  setupInputSourceToggle();
  initializeTaggingFields();
  setupTokenVisibilityToggle();
  setupTables();
  initializeDynamicDropdowns();
  setMandatoryFieldsFromSchema();
});
