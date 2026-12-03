"use strict";
const $ = (id) => document.getElementById(id);
const token = document.querySelector('meta[name="mk8-token"]').content;
// Only the three files of step 2 are edited here; the other paths (ExeFS, RomFS, fonts…) are found by the launcher.
const fieldNames = ["base_package", "update_package", "prod_keys"];
let savedConfig = {};
let installationFilesDirty = false;
let busy = false;
async function api(path, body) {
  const response = await fetch("/api/" + path, {
    method: body === undefined ? "GET" : "POST",
    headers: { "X-MK8-Token": token, "X-MK8-Language": i18n.language, "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const value = await response.json();
  if (!value.ok) throw Error(value.error || "Falha na operação");
  return value.data;
}
function notice(text, error = false) {
  $("notice").dataset.message = text;
  const popup = $("notice-popup");
  popup.getAnimations().forEach((animation) => animation.cancel());
  popup.hidden = !text;
  i18n.text($("notice"), text);
  $("notice").classList.toggle("error", error);
  popup.classList.toggle("error", error);
  if (text && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
    popup.animate([
      { opacity: 0, transform: "translate(-50%, -24px)" },
      { opacity: 1, transform: "translate(-50%, 0)" },
    ], { duration: 220, easing: "cubic-bezier(.2,.8,.2,1)" });
  }
}
$("notice-close").onclick = () => notice("");
const viewOnly = Symbol("viewOnly");
async function action(fn) {
  if (busy) return;
  busy = true;
  try {
    const result = await fn();
    if (result?.message) notice(result.message);
    if (result !== viewOnly) await refresh();
  } catch (error) {
    notice(error.message, true);
  } finally {
    busy = false;
  }
}

let pendingPilotPlay;
function clearPilotPlay() {
  pendingPilotPlay = null;
  $("mii-play-prompt").hidden = true;
}
async function withPilot(tab, start) {
  if (await api("mii/active")) return start();
  pendingPilotPlay = { tab, start };
  showTab("miis");
  $("mii-play-prompt").hidden = false;
  $("mii-name").focus();
  return viewOnly;
}
$("mii-play-cancel").onclick = () => {
  const tab = pendingPilotPlay?.tab;
  clearPilotPlay();
  if (tab) showTab(tab);
};
window.addEventListener("launchertabchange", event => {
  if (event.detail !== "miis") clearPilotPlay();
});
window.addEventListener("miireadytoplay", () => {
  if (!pendingPilotPlay) return;
  const { tab, start } = pendingPilotPlay;
  clearPilotPlay();
  showTab(tab);
  action(start);
});
const joinSteam = (lobby, players = 1) => withPilot("session", () => api("steam/join", { lobby, players }));
function config() {
  return {
    ...savedConfig,
    ...Object.fromEntries(fieldNames.map((key) => [key, $(key).value.trim()])),
  };
}
async function saveGameFileConfig() {
  const snapshot = config();
  const result = await api("config", snapshot);
  if (fieldNames.every(key => $(key).value.trim() === snapshot[key])) installationFilesDirty = false;
  return result;
}
function showTab(name) {
  document.querySelectorAll("[data-tab]").forEach((item) => {
    const selected = item.dataset.tab === name;
    item.classList.toggle("active", selected);
    item.setAttribute("aria-selected", String(selected));
    $(item.dataset.tab).hidden = !selected;
  });
  window.dispatchEvent(new CustomEvent('launchertabchange', {detail:name}));
  if (name === "settings") return Promise.all([loadGameSettings(), loadFontSettings(), loadGraphics()])
    .catch((error) => notice(error.message, true));
}
document
  .querySelectorAll("[data-tab]")
  .forEach((button) =>
    button.addEventListener("click", () => showTab(button.dataset.tab)),
  );
document
  .querySelectorAll("[data-goto]")
  .forEach((el) => (el.onclick = async () => {
    await showTab(el.dataset.goto);
    if (el.dataset.anchor) {
      const target = $(el.dataset.anchor);
      target?.scrollIntoView({ block: "center" });
      if (target?.matches("select")) target.focus({ preventScroll: true });
    }
  }));

/* ---------- Instalação: três passos ---------- */
let graphicsCaps, graphicsBusy = false, graphicsTimer = 0, graphicsRequest = 0;
let graphicsTermsVendor = "", graphicsReadVendor = "", graphicsResult = "";
const vendorModes = {fsr3: "amd", fsr4: "amd", dlss: "nvidia"};
function graphicsReady(mode) {
  const caps = graphicsCaps;
  if (!vendorModes[mode]) return true;
  if (!caps) return false;
  if (mode === "dlss") return caps.rtx && caps.nvidia;
  return caps.amd && (mode !== "fsr4" || caps.rdna4) && caps.versions.includes(mode === "fsr3" ? "3.1.6" : "4.1.2");
}
async function loadGraphics() {
  clearTimeout(graphicsTimer);
  const request = ++graphicsRequest;
  const data = await api("graphics");
  if (request !== graphicsRequest) return;
  graphicsBusy = data.running;
  if (data.caps) graphicsCaps = data.caps;
  if (data.error) notice(data.error, true);
  updateGraphics();
  updateSettingsLock();
  if (graphicsBusy) graphicsTimer = setTimeout(() => loadGraphics().catch(e => notice(e.message, true)), 1200);
}
function updateGraphics() {
  const scaler = document.querySelector('[data-key="upscaler"]'), panel = $("graphics-components");
  if (!panel || !scaler) return;
  if (window.mk8Platform === "linux") {
    for (const option of scaler.options) if (vendorModes[option.value]) option.hidden = option.disabled = true;
    panel.hidden = true;
    return;
  }
  const mode = scaler.value, vendor = vendorModes[mode], caps = graphicsCaps;
  for (const option of scaler.options) {
    if (!vendorModes[option.value]) continue;
    option.disabled = !caps?.gpu || (option.value === "fsr4" && !caps.rdna4) || (option.value === "dlss" && !caps.rtx);
  }
  const unsupported = scaler.selectedOptions[0]?.disabled;
  const missingVersion = vendor === "amd" && caps?.amd && !graphicsReady(mode);
  const needed = !!vendor && !graphicsReady(mode) && !unsupported && !missingVersion;
  $("graphics-install-row").hidden = !needed;
  if (graphicsTermsVendor !== vendor) {
    graphicsTermsVendor = vendor; graphicsReadVendor = "";
    $("graphics-consent").checked = false; $("graphics-license-text").hidden = true;
  }
  const described = mode === "fsr4" && !caps?.rdna4 ? "FSR 4 requer uma GPU AMD RDNA 4 compatível." :
    mode === "dlss" && !caps?.rtx ? "DLSS requer uma GPU RTX compatível." :
    missingVersion ? "A biblioteca AMD não oferece esta versão." :
    needed ? "Instale o componente opcional para usar esta ampliação." : "";
  const info = [caps?.gpu, i18n.t(described)];
  if (caps?.gpu && !caps.rdna4 && !caps.rtx && !described) info.push(i18n.t("FSR 4 requer RDNA 4. DLSS requer RTX."));
  $("graphics-gpu").textContent = info.filter(Boolean).join(" · ");
  $("graphics-consent").disabled = graphicsBusy || !vendor || graphicsReadVendor !== vendor;
  $("graphics-install").disabled = graphicsBusy || !$("graphics-consent").checked || graphicsReadVendor !== vendor;
  i18n.text($("graphics-install"), graphicsBusy ? "Instalando…" : "Instalar componente");
  $("graphics-active").textContent = graphicsResult;
}
let settingsLoaded = false;
let settingsRequest = 0;
let settingsDirty = false;
let settingsBlocked = false;
let settingsSaving = false;
let settingsBaseline = {};
let fontsLoaded = false;
let fontsSaving = false;
async function loadFontSettings() {
  const data = await api("fonts");
  i18n.text($("font-mode").querySelector('[value="system"]'), "Padrão do sistema");
  i18n.text($("font-mode").querySelector('[value="console"]'), "Fontes do console importadas");
  $("font-mode").querySelector('[value="console"]').disabled = !data.imported;
  $("font-mode").value = data.enabled ? "console" : "system";
  i18n.text($("font-status"), data.imported ? "Fontes importadas disponíveis." : "Nenhuma fonte do console importada.");
  fontsLoaded = true;
  updateSettingsLock();
}
async function saveFonts(body) {
  fontsSaving = true;
  updateSettingsLock();
  try { return await api("fonts", body); }
  finally {
    try { await loadFontSettings(); }
    finally { fontsSaving = false; updateSettingsLock(); }
  }
}
$("font-import").onclick = () => action(() => saveFonts({directory: $("font-folder").value.trim()}));
$("font-mode").onchange = () => action(() => saveFonts({enabled: $("font-mode").value === "console"}));
function updateSettingsLock() {
  $("font-fields").disabled = settingsBlocked || fontsSaving || !fontsLoaded;
  const locked = settingsBlocked || settingsSaving;
  $("settings-fields").disabled = locked || !settingsLoaded;
  const mode = document.querySelector('[data-key="upscaler"]')?.value;
  const pendingProvider = mode && mode !== settingsBaseline.upscaler && !graphicsReady(mode);
  $("settings-save").disabled = locked || !settingsLoaded || !settingsDirty || pendingProvider;
  $("settings-reload").disabled = locked;
}
function updateRangeValue(input) {
  const percentage = input.value + "%";
  input.nextElementSibling.textContent = percentage;
  input.setAttribute("aria-valuetext", percentage);
}

function markSettingsDirty() {
  settingsDirty = true;
  updateSettingsLock();
  i18n.text($("settings-pending"), "Alterações não salvas.");
}
async function loadGameSettings(force = false) {
  if ((settingsDirty || settingsSaving) && !force) return;
  const request = ++settingsRequest;
  const data = await api("settings");
  if (request !== settingsRequest) return;
  if ((settingsDirty || settingsSaving) && !force) return;
  if (!settingsLoaded) {
    for (const group of data.groups) {
      const card = document.createElement(group.binding ? "details" : "article");
      card.className = "card settings-group";
      const title = document.createElement(group.binding ? "summary" : "h2");
      i18n.text(title, group.title);
      card.append(title);
      if (group.fields.some((field) => field.key === "split_screen_60fps")) {
        const note = document.createElement("p");
        note.id = "video-runtime-upgrade";
        note.className = "hint";
        i18n.text(note, "Atualize a build usada para jogar para ajustar os 60 FPS em tela dividida.");
        card.append(note);
      }
      if (group.fields.some((field) => field.key === "bloom")) {
        const note = document.createElement("p");
        note.id = "bloom-runtime-upgrade";
        note.className = "hint";
        i18n.text(note, "Atualize o runtime do jogo para ajustar o bloom.");
        card.append(note);
      }
      if (group.fields.some((field) => field.key === "course_music")) {
        const note = document.createElement("p");
        note.id = "music-runtime-upgrade";
        note.className = "hint";
        i18n.text(note, "Atualize a build do jogo para desligar a música das pistas.");
        card.append(note);
      }
      if (group.fields.some((field) => field.key === "rumble_intensity")) {
        const note = document.createElement("p");
        note.id = "vibration-runtime-upgrade";
        note.className = "hint";
        i18n.text(note, "Atualize a build do jogo para ajustar a intensidade da vibração.");
        card.append(note);
      }
      if (group.binding) {
        const reset = document.createElement("button");
        reset.type = "button";
        reset.className = "link";
        i18n.text(reset, "Restaurar mapeamento padrão");
        reset.onclick = () => {
          for (const field of group.fields) {
            const input = document.querySelector('[data-key="' + field.key + '"]');
            input.value = field.default;
            input.dataset.previous = input.value;
          }
          markSettingsDirty();
        };
        card.append(reset);
      }
      const grid = document.createElement("div");
      grid.className = "settings-grid";
      for (const field of group.fields) {
        const label = document.createElement("label");
        const caption = document.createElement("span");
        i18n.text(caption, field.label);
        const input = document.createElement(field.kind === "select" ? "select" : "input");
        input.dataset.key = field.key;
        input.dataset.kind = field.kind;
        input.dataset.choices = field.choices || "";
        if (field.kind === "select") {
          for (const [value, text] of field.options || data.choices[field.choices]) {
            const option = document.createElement("option");
            option.value = value;
            if (field.choices === "keyboard" && value !== "none") option.textContent = text;
            else i18n.text(option, text);
            input.append(option);
          }
        } else if (field.kind === "bool") {
          input.type = "checkbox";
          label.className = "settings-check";
        } else if (field.kind === "percentage") {
          input.type = "range";
          input.min = "0"; input.max = "100"; input.step = "1";
        } else if (field.kind === "camera_distance") {
          input.type = "number";
          input.min = "75"; input.max = "150"; input.step = "1";
          input.required = true;
        } else if (field.kind === "stick_deadzone") {
          input.type = "number";
          input.min = "0"; input.max = "50"; input.step = "1";
          input.required = true;
        } else {
          input.type = "range";
          input.min = "0"; input.max = "200"; input.step = "5";
        }
        input.oninput = () => {
          if (input.type === "range") updateRangeValue(input);
          markSettingsDirty();
        };
        input.onchange = () => {
          if (field.choices && input.value !== "none") {
            const other = Array.from(grid.querySelectorAll("[data-key]")).find(
              (item) => item !== input && item.value === input.value);
            if (other) {
              other.value = input.dataset.previous;
              other.dataset.previous = other.value;
            }
          }
          input.dataset.previous = input.value;
          updateGraphics();
          markSettingsDirty();
        };
        label.prepend(caption);
        if (field.kind === "camera_distance") {
          const row = document.createElement("div");
          const controls = document.createElement("div");
          controls.className = "camera-distance-controls";
          i18n.html(controls, '<button type="button" aria-label="Diminuir distância da câmera">◀</button><button type="button" aria-label="Aumentar distância da câmera">▶</button>');
          const [decrease, increase] = controls.children;
          const jump = (delta) => {
            const current = Number.isFinite(input.valueAsNumber) ? input.valueAsNumber : Number(field.default);
            input.value = Math.min(Number(input.max), Math.max(Number(input.min), Math.round(current) + delta));
            input.dispatchEvent(new Event("input", {bubbles: true}));
          };
          decrease.onclick = () => jump(-10);
          increase.onclick = () => jump(10);
          input.onkeydown = (event) => {
            if (event.key === "ArrowUp" || event.key === "ArrowDown") {
              event.preventDefault();
              jump(event.key === "ArrowUp" ? 10 : -10);
            }
          };
          input.id = "config-field-camera_distance";
          label.htmlFor = input.id;
          controls.insertBefore(input, increase);
          row.append(label, controls);
          grid.append(row);
        } else if (input.type === "range") {
          const range = document.createElement("span");
          range.className = "settings-range";
          const value = document.createElement("output");
          value.setAttribute("aria-hidden", "true");
          range.append(input, value);
          label.append(range);
          grid.append(label);
        } else {
          label.append(input);
          grid.append(label);
        }
        if (field.key === "upscaler") {
          const panel = document.createElement("div");
          panel.id = "graphics-components"; panel.className = "graphics-components";
          i18n.html(panel, `<small id="graphics-gpu"></small><small id="graphics-active" role="status"></small>
            <div id="graphics-install-row" hidden>
              <button id="graphics-license" type="button" class="link">Ler a licença</button>
              <pre id="graphics-license-text" hidden tabindex="0"></pre>
              <label><input id="graphics-consent" type="checkbox" disabled> Aceito a licença do componente</label>
              <button id="graphics-install" type="button" disabled>Instalar componente</button>
            </div>`);
          grid.append(panel);
          panel.querySelector("#graphics-license").onclick = async () => {
            const vendor = vendorModes[input.value];
            try {
              const result = await api("graphics/license", {vendor});
              if (vendor !== vendorModes[input.value]) return;
              $("graphics-license-text").textContent = result.text;
              $("graphics-license-text").hidden = false;
              graphicsReadVendor = vendor; updateGraphics();
            } catch (e) { notice(e.message, true); }
          };
          panel.querySelector("#graphics-consent").onchange = updateGraphics;
          panel.querySelector("#graphics-install").onclick = () => action(async () => {
            await api("graphics/install", {vendor: vendorModes[input.value], accept_terms: $("graphics-consent").checked});
            await loadGraphics();
          });
        }
      }
      card.append(grid);
      $("settings-groups").append(card);
    }
    settingsLoaded = true;
  }
  settingsBaseline = data.values;
  const splitUnsupported = data.split_screen_60fps_supported === false;
  $("video-runtime-upgrade").hidden = !splitUnsupported;
  const bloomUnsupported = data.bloom_supported === false;
  $("bloom-runtime-upgrade").hidden = !bloomUnsupported;
  const vibrationUnsupported = data.rumble_intensity_supported === false;
  const vibrationUpgrade = $("vibration-runtime-upgrade");
  if (vibrationUpgrade) vibrationUpgrade.hidden = !vibrationUnsupported;
  const musicUnsupported = data.course_music_supported === false;
  const musicUpgrade = $("music-runtime-upgrade");
  if (musicUpgrade) musicUpgrade.hidden = !musicUnsupported;
  for (const input of $("settings-groups").querySelectorAll("[data-key]")) {
    if (input.dataset.key === "split_screen_60fps") input.disabled = splitUnsupported;
    else if (input.dataset.key === "bloom") input.disabled = bloomUnsupported;
    else if (input.dataset.key === "rumble_intensity") input.disabled = vibrationUnsupported;
    else if (input.dataset.key === "course_music") input.disabled = musicUnsupported;
    const value = data.values[input.dataset.key];
    if (input.type === "checkbox") input.checked = value !== "0";
    else {
      if (input.tagName === "SELECT" && !Array.from(input.options).some((option) => option.value === value)) {
        const option = document.createElement("option");
        option.value = value; option.textContent = value;
        input.append(option);
      }
      input.value = input.dataset.kind === "volume" ? Number(value) * 100 : value;
      input.dataset.previous = input.value;
      if (input.type === "range") updateRangeValue(input);
    }
  }
  settingsDirty = false;
  updateGraphics();
  updateSettingsLock();
  i18n.text($("settings-pending"), "");
  window.dispatchEvent(new Event("gamesettingsloaded"));
}
$("game-settings").onsubmit = (event) => {
  event.preventDefault();
  action(async () => {
    const patch = {};
    for (const input of $("settings-groups").querySelectorAll("[data-key]")) {
      const value = input.type === "checkbox" ? input.checked ? "1" : "0"
        : input.dataset.kind === "volume" ? String(Number(input.value) / 100)
        : input.type === "number" ? String(input.valueAsNumber) : input.value;
      const previous = settingsBaseline[input.dataset.key];
      if (input.dataset.kind === "volume" ? Number(value) !== Number(previous) : value !== previous)
        patch[input.dataset.key] = value;
    }
    settingsSaving = true;
    updateSettingsLock();
    try {
      const result = await api("settings", patch);
      await loadGameSettings(true);
      return result;
    } finally {
      settingsSaving = false;
      updateSettingsLock();
    }
  });
};
$("settings-reload").onclick = () => action(async () => {
  if (settingsDirty && !confirm(i18n.t("Descartar alterações não salvas?"))) return;
  await loadGameSettings(true);
});
const steps = ["step-tools", "step-files", "step-build"];
const userOpened = new Set();
function openStep(id, open) {
  const step = $(id);
  step.classList.toggle("open", open);
  step.querySelector(".step-head").setAttribute("aria-expanded", String(open));
}
steps.forEach((id) => {
  $(id).querySelector(".step-head").onclick = () => {
    const open = !$(id).classList.contains("open");
    if (open) userOpened.add(id);
    else userOpened.delete(id);
    openStep(id, open);
  };
});
document.querySelectorAll(".stepper li").forEach((item) => {
  item.onclick = () => {
    userOpened.add(item.dataset.step);
    openStep(item.dataset.step, true);
    $(item.dataset.step).scrollIntoView({ behavior: "smooth", block: "start" });
  };
});
document.querySelectorAll("[data-log]").forEach((button) => {
  button.onclick = () => {
    const log = $(button.dataset.log);
    log.hidden = !log.hidden;
    i18n.text(button, log.hidden ? "Ver log" : "Ocultar log");
    if (!log.hidden) log.scrollTop = log.scrollHeight;
  };
});
function setStep(stage, pill, state, text) {
  if (stage && $(stage)) $(stage).dataset.state = state;
  i18n.text($(pill), text);
}
function percentText(value) {
  return Math.floor(value) + "%";
}
function clock(seconds) {
  seconds = Math.max(0, Math.round(seconds));
  const h = Math.floor(seconds / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  const s = seconds % 60;
  const two = (n) => String(n).padStart(2, "0");
  return (h ? h + ":" + two(m) : two(m)) + ":" + two(s);
}
function minutes(seconds) {
  if (seconds < 60) return i18n.t("menos de 1 min");
  const m = Math.round(seconds / 60);
  return m < 60 ? "~" + m + " min" : "~" + Math.floor(m / 60) + " h " + (m % 60) + " min";
}

$("setup-start").onclick = () => action(() => api("setup", {}));
$("setup-cancel").onclick = () => action(() => api("setup/cancel", {}));
fieldNames.forEach((key) => {
  $(key).addEventListener("change", () =>
    action(async () => {
  await i18n.ready;
      await saveGameFileConfig();
      return { message: "Arquivos salvos." };
    }),
  );
});
[...fieldNames, "game-folder"].forEach(key => $(key).addEventListener("input", () => {
  installationFilesDirty = true;
  window.dispatchEvent(new Event("installationfileschange"));
}));
$("game-folder").addEventListener("change", () => action(selectGameFolder));
document.querySelectorAll("[data-browse]").forEach((button) => {
  button.onclick = () =>
    action(async () => {
      const input = $(button.dataset.browse);
      const result = await api("browse", {
        kind: button.dataset.kind,
        language: i18n.language,
        title: button.getAttribute("aria-label"),
        current: input.value.trim(),
      });
      if (!result.path) return { message: "Nenhum arquivo selecionado." };
      input.value = result.path;
      if (input.id === "font-folder") return { message: "Pasta selecionada." };
      if (input.id === "game-folder") return selectGameFolder();
      if (input.id.startsWith("dlc-")) {
        await refreshDlcFiles();
        return { message: "Arquivo selecionado." };
      }
      if (input.id === "ctgp-source") return { message: "Pasta selecionada." };
      if (input.id === "prepare-dlc-package") return { message: "Arquivo selecionado." };
      if (input.id === "fsr-provider" || input.id === "fsr-dxc") {
        return await window.mk8Fsr.afterBrowse(input.id);
      }
      await saveGameFileConfig();
      return { message: "Arquivo selecionado." };
    });
});
async function selectGameFolder() {
  const result = await api("game-folder", { path: $("game-folder").value.trim() });
  savedConfig = result.config;
  installationFilesDirty = false;
  fieldNames.forEach((key) => ($(key).value = savedConfig[key] || ""));
  return result;
}
function usingFolder() {
  return $("folder-mode").open && $("game-folder").value.trim() !== "";
}
$("build").onclick = () =>
  action(async () => {
    if (usingFolder()) await selectGameFolder();
    else if (!fieldNames.some((key) => $(key).value.trim()) && !$("game-folder").value.trim())
      await api("config", { ...config(), base_package: "", update_package: "" });
    else await api("config", config());
    samples = [];
    const result = await api("prepare", { dlc_package: $("prepare-dlc-package").value.trim() });
    userOpened.delete("step-build");
    openStep("step-build", true);
    return result;
  });
$("cancel").onclick = () =>
  action(async () => {
    if (!confirm(i18n.t("Cancelar a build? O que já foi feito é reaproveitado na próxima vez."))) return { message: "A build continua." };
    return api("build/cancel", {});
  });
$("go-play").onclick = () => showTab("play");
let dlcReplace = false;
let lastDlcImport = "idle";
let dlcFilesVersion = 0;
let dlcFilesTimer;
async function refreshDlcFiles() {
  const version = ++dlcFilesVersion;
  const packagePath = $("dlc-package").value.trim();
  const keys = $("dlc-keys").value.trim();
  const files = await api("dlc/files", { package: packagePath, keys });
  if (version !== dlcFilesVersion || packagePath !== $("dlc-package").value.trim()
      || keys !== $("dlc-keys").value.trim()) return;
  $("tile-dlc-package").dataset.ok = String(files.package_ok);
  $("tile-dlc-keys").dataset.ok = String(files.keys_ok);
  i18n.text($("dlc-keys-hint"), files.keys_ok && files.keys_detected
    ? "Encontrado automaticamente: " + files.keys : "Chaves do seu console para importar o DLC");
}
for (const id of ["dlc-package", "dlc-keys"]) {
  $(id).addEventListener("input", () => {
    ++dlcFilesVersion;
    $("tile-dlc-package").dataset.ok = "false";
    $("tile-dlc-keys").dataset.ok = "false";
    clearTimeout(dlcFilesTimer);
    dlcFilesTimer = setTimeout(() => refreshDlcFiles().catch((error) => notice(error.message, true)), 200);
  });
}
$("dlc-change").onclick = () => action(async () => {
  dlcReplace = true;
});
$("dlc-import").onclick = () => action(async () => {
  const result = await api("dlc/import", {
    package: $("dlc-package").value.trim(), keys: $("dlc-keys").value.trim(), reinstall: dlcReplace,
  });
  lastDlcImport = "running";
  return result;
});
$("ctgp-import").onclick = () => action(async () => {
  const source = $("ctgp-source").value.trim();
  if (!source) throw new Error(i18n.t("Selecione a pasta extraída do CTGP Deluxe."));
  const layout = $("ctgp-layout").value;
  const result = await api("ctgp/import", { source, reinstall: !!lastCtgp?.installed, layout });
  lastCtgpImport = "running";
  return result;
});
$("ctgp-enabled").onchange = () => action(async () => {
  try {
    return await api("ctgp/toggle", { enabled: $("ctgp-enabled").checked });
  } finally {
    await refresh();
  }
});
let lastCtgp = null;
$("ctgp-layout").addEventListener("change", () => { $("ctgp-layout").dataset.touched = "1"; });
let lastCtgpImport = "idle";
$("dlc-enabled").onchange = () => action(async () => {
  try {
    return await api("dlc/toggle", { enabled: $("dlc-enabled").checked });
  } finally {
    await refresh();
  }
});

// CTGP Deluxe: an optional course pack, imported from the player's own copy and switched on or off here.
function renderCtgp(status, busyNow, running) {
  const ctgp = status.ctgp || { state: "unprepared", installed: false, enabled: false };
  lastCtgp = ctgp;
  if (lastCtgpImport === "running" && status.ctgp_import?.state === "done") $("ctgp-source").value = "";
  lastCtgpImport = status.ctgp_import?.state || "idle";
  $("ctgp-enabled").checked = ctgp.enabled;
  $("ctgp-enabled").disabled = busyNow || !ctgp.installed;
  $("ctgp-source").disabled = busyNow;
  $("ctgp-layout").disabled = busyNow || ctgp.state === "unprepared" || ctgp.state === "unsupported";
  if (ctgp.installed && ctgp.layout && document.activeElement !== $("ctgp-layout") && !$("ctgp-layout").dataset.touched)
    $("ctgp-layout").value = ctgp.layout;
  const dlcOn = !!status.dlc?.enabled;
  $("ctgp-import").disabled = busyNow || ctgp.state === "unprepared" || ctgp.state === "unsupported";
  i18n.text($("ctgp-import"), ctgp.state === "ready" ? "Importar novamente…"
    : ctgp.state === "invalid" ? "Reparar importação…" : "Importar CTGP…");
  i18n.text($("ctgp-state"), running ? "Importando…"
    : ctgp.state === "invalid" || ctgp.state === "unsupported" ? "Requer atenção"
    : ctgp.installed ? ctgp.enabled ? "Ativado" : "Desativado" : "Não instalado");
  i18n.text($("ctgp-hint"), status.game_pid ? "Feche o jogo para alterar o CTGP."
    : running ? "Montando o pacote de pistas. Aguarde."
    : ctgp.state === "unsupported" ? "Atualize a build para usar o CTGP."
    : ctgp.state === "unprepared" ? "Prepare o jogo antes de importar o CTGP."
    : ctgp.state === "invalid" ? ctgp.detail
    : ctgp.installed && ctgp.layout === "added" ? (ctgp.enabled
      ? "{0} pistas do CTGP em 16 copas novas; as originais continuam nas copas delas. Vale ao iniciar o jogo."
      : "Jogo original. Ative para jogar as {0} pistas do CTGP em copas novas.").replace("{0}", String(ctgp.courses))
    : ctgp.installed && ctgp.enabled && ctgp.layout?.startsWith("dlc") && !dlcOn
      ? "As copas do CTGP ficam no lugar das do DLC: importe e ative o Booster Course Pass para vê-las."
    : ctgp.installed && ctgp.layout?.startsWith("dlc") ? (ctgp.enabled
      ? "{0} pistas do CTGP nas copas do DLC; o jogo base continua original. Vale ao iniciar o jogo."
      : "Jogo original. Ative para jogar as {0} pistas do CTGP.").replace("{0}", String(ctgp.courses))
    : ctgp.installed ? (ctgp.enabled ? "{0} pistas do CTGP no lugar das originais. Vale ao iniciar o jogo."
      : "Jogo original. Ative para jogar as {0} pistas do CTGP.").replace("{0}", String(ctgp.courses))
    : "Importe a pasta extraída do ZIP oficial do CTGP Deluxe.");
  const failed = status.ctgp_import?.state === "failed";
  i18n.text($("ctgp-detail"), failed ? status.ctgp_import.detail
    : ctgp.installed && !ctgp.names_verified ? "Versão do CTGP diferente da 1.1.1: os nomes das pistas podem não corresponder." : "", { translateFields: true });
  $("ctgp-detail").classList.toggle("error", failed || ctgp.state === "invalid");
}

// Progress of the running build: smoothed estimate from the recent rate and the average rate so far.
let samples = [];
let lastBuild = null;
function remaining(build) {
  if (!build.started_ms) return null;
  const now = Date.now();
  const elapsed = (now - build.started_ms) / 1000;
  const p = build.percent;
  samples.push({ t: now, p });
  samples = samples.filter((s) => now - s.t < 240000);
  if (elapsed < 40 || p < 1.5) return null;
  const average = p / elapsed;
  const first = samples[0];
  const recent = now - first.t > 30000 && p > first.p ? (p - first.p) / ((now - first.t) / 1000) : average;
  const rate = 0.5 * average + 0.5 * recent;
  return rate > 0 ? (100 - p) / rate : null;
}
function tick() {
  const build = lastBuild;
  if (!build || build.state !== "running" || !build.started_ms) return;
  const elapsed = (Date.now() - build.started_ms) / 1000;
  i18n.text($("build-elapsed"), clock(elapsed));
}
setInterval(tick, 1000);

function renderInstall(status) {
  const setup = status.setup;
  const build = status.build;
  const files = status.files;
  const setupRunning = setup.state === "running";
  const buildRunning = build.state === "running";
  const dlcRunning = status.dlc_import?.state === "running";
  const ctgpRunning = status.ctgp_import?.state === "running";
  const busyNow = setupRunning || buildRunning || dlcRunning || ctgpRunning || !!status.game_pid || status.session.steam_active;
  settingsBlocked = busyNow;
  const dlc = status.dlc || { state: "unprepared", installed: false, enabled: false };
  if (lastDlcImport === "running" && status.dlc_import?.state === "done") dlcReplace = false;
  lastDlcImport = status.dlc_import?.state || "idle";
  $("dlc-enabled").checked = dlc.enabled;
  $("dlc-enabled").disabled = busyNow || !dlc.installed;
  updateSettingsLock();
  $("dlc-import").disabled = busyNow || !(status.candidate || status.installed) || dlc.state === "unsupported";
  $("dlc-import").hidden = dlc.state === "ready" && !dlcReplace;
  $("dlc-change").hidden = dlc.state !== "ready" || dlcReplace;
  $("dlc-change").disabled = busyNow;
  i18n.text($("dlc-import"), dlc.state === "ready" ? "Reinstalar DLC…"
    : dlc.state === "invalid" ? "Reparar importação…" : "Importar DLC NSP/NSZ…");
  $("dlc-files").hidden = dlc.state === "ready" && !dlcReplace;
  for (const id of ["dlc-package", "dlc-keys"]) $(id).disabled = busyNow;
  document.querySelectorAll("[data-browse]").forEach((button) => (button.disabled = busyNow));
  i18n.text($("dlc-state"), dlcRunning ? "Importando…"
    : dlc.state === "invalid" ? "Requer atenção"
    : dlc.installed ? dlc.enabled ? "Ativado" : "Desativado" : "Não instalado");
  i18n.text($("settings-dlc-state"), dlcRunning ? "Importando…"
    : dlc.state === "invalid" || dlc.state === "unsupported" ? "Requer atenção"
    : dlc.installed ? dlc.enabled ? "Ativado" : "Desativado" : "Não instalado");
  i18n.text($("settings-dlc-hint"), status.game_pid ? "Feche o jogo para alterar o conteúdo adicional."
    : dlc.state === "unsupported" ? "Atualize a build para usar DLC."
    : dlc.detail || "A preferência vale ao iniciar o jogo. Desativar mantém os arquivos e os saves.");
  i18n.text($("dlc-hint"), status.game_pid ? "Feche o jogo para alterar o conteúdo adicional."
    : dlcRunning ? "Verificando e importando o DLC. Aguarde."
    : setupRunning || buildRunning ? "Aguarde a operação atual terminar."
    : dlc.state === "unsupported" ? "Atualize a build para usar DLC."
    : dlc.state === "unprepared" ? "Prepare o jogo antes de importar DLC."
    : "A preferência vale ao iniciar o jogo. Desativar mantém os arquivos e os saves.");
  i18n.text($("dlc-detail"), status.dlc_import?.state === "failed" ? status.dlc_import.detail : dlc.detail || "", { translateFields: true });
  $("dlc-detail").classList.toggle("error", status.dlc_import?.state === "failed" || dlc.state === "invalid");
  renderCtgp(status, busyNow, ctgpRunning);
  lastBuild = build;
  document
    .querySelectorAll("[data-browse]")
    .forEach((button) => (button.hidden = !status.native_dialogs));

  // 1. Ferramentas
  let toolsState;
  if (setupRunning) {
    const running = setup.steps.find((s) => s.state === "running");
    const pct = setup.total ? ((setup.completed + 0.4) / setup.total) * 100 : 5;
    $("tools-meter").hidden = false;
    i18n.text($("tools-now"), running ? running.name : "Preparando…");
    i18n.text($("tools-pct"), percentText(pct));
    $("tools-bar").style.width = pct + "%";
    setStep("stage-tools", "tools-state", "running", "Baixando " + percentText(pct));
    toolsState = "running";
  } else if (setup.state === "failed") {
    $("tools-meter").hidden = true;
    setStep("stage-tools", "tools-state", "failed", "Requer atenção");
    toolsState = "failed";
  } else if (status.tools_ready) {
    $("tools-meter").hidden = true;
    setStep("stage-tools", "tools-state", "done", "Prontas");
    toolsState = "done";
  } else {
    $("tools-meter").hidden = true;
    setStep("stage-tools", "tools-state", "pending", "Pendente");
    toolsState = "pending";
  }
  $("step-tools").dataset.state = toolsState;
  i18n.text($("tools-summary"), toolsState === "done"
      ? "Compilador e bibliotecas prontos."
      : toolsState === "running"
        ? setup.steps.find((step) => step.state === "running")?.name || "Preparando…"
        : "Compilador e bibliotecas, baixados uma única vez.");
  i18n.text($("setup-detail"), setup.state === "failed" ? setup.detail : "", { translateFields: true });
  $("setup-detail").classList.toggle("error", setup.state === "failed");
  $("setup-start").hidden = setupRunning || toolsState === "done";
  i18n.text($("setup-start"), setup.state === "failed" ? "Tentar de novo" : "Baixar ferramentas");
  $("setup-start").disabled = busyNow;
  $("setup-cancel").hidden = !setupRunning;

  // 2. Arquivos do jogo
  const folderReady = files.folder && status.checks.every((c) => c.ok);
  const filesReady = files.ready || folderReady;
  $("tile-base").dataset.ok = String(files.base_ok);
  $("tile-update").dataset.ok = String(files.update_ok);
  $("tile-keys").dataset.ok = String(files.keys_ok);
  i18n.text($("keys-hint"), files.keys_detected
    ? "Encontrado automaticamente: " + files.keys
    : files.keys_ok
      ? "Chaves do seu console"
      : "Encontrado sozinho ao lado do jogo ou em %USERPROFILE%\\.switch");
  if (files.imported)
    setStep("stage-files", "files-state", "done", "Extraídos e verificados");
  else if (filesReady) setStep("stage-files", "files-state", "done", "Prontos");
  else {
    const count = [files.base_ok, files.update_ok, files.keys_ok].filter(Boolean).length;
    setStep("stage-files", "files-state", "pending", files.folder ? "Pasta incompleta" : count + " de 3");
  }
  $("step-files").dataset.state = filesReady ? "done" : "pending";
  i18n.text($("files-summary"), files.imported
    ? "Arquivos extraídos e verificados."
    : filesReady
      ? files.folder
        ? "Pasta do jogo extraído."
        : "Jogo base, atualização e chaves selecionados."
      : "Jogo base, atualização 4.0.1 e chaves do seu console.");
  [...fieldNames, "prepare-dlc-package", "game-folder"].forEach((key) => ($(key).disabled = busyNow));
  document.querySelectorAll('#step-files [data-browse]').forEach(button => { button.disabled = busyNow; });
  const architecture = status.checks.find((c) => c.name === "Arquitetura do executável");
  i18n.text($("architecture-state"), files.folder ? architecture?.detail || "" : "");

  // 3. Build
  // (a game built by an earlier launcher version: its runtime lacks this version's fixes until it is rebuilt)
  const dlcUpgrade = status.candidate && dlc.state === "unsupported";
  const stale = (!!status.candidate_stale || dlcUpgrade) && build.state !== "running";
  const done = !stale && !dlcRunning && (build.state === "candidate" || (status.candidate && !["running", "failed", "cancelled"].includes(build.state)));
  $("build-stale").hidden = !stale;
  if (stale)
    i18n.text($("build-stale"), dlcUpgrade ? "Atualize a build para usar DLC." :
      status.candidate_version === status.version ? "Atualize a build do jogo para usar os recursos desta edição do launcher." :
      "O jogo deste computador foi preparado por " + (status.candidate_version ? "a versão " + status.candidate_version : "uma versão anterior") +
      " do launcher. Atualize a build para aplicar as correções da versão " + status.version +
      ": o que já foi feito é reaproveitado e leva poucos minutos.");
  $("build-idle").hidden = buildRunning || done;
  $("build-live").hidden = !buildRunning && !(build.state === "failed" && build.started_ms);
  $("build-done").hidden = !done || buildRunning;
  $("build-actions").hidden = buildRunning;
  $("go-play").hidden = !done;
  i18n.text($("build"), build.state === "failed" || build.state === "cancelled" ? "Tentar de novo" : stale ? "Atualizar a build" : done ? "Recompilar jogo" : "Iniciar build");
  $("build").disabled = busyNow;
  $("cancel").disabled = !buildRunning;
  $("cancel").hidden = !buildRunning;
  if (buildRunning || build.state === "failed") {
    const pct = build.percent || 0;
    i18n.text($("build-phase"), build.state === "failed" ? "A build parou" : build.phase || "Iniciando");
    i18n.text($("build-sub"), build.state === "failed" ? "Veja o motivo abaixo; ao tentar de novo, o que já foi feito é reaproveitado." : "Etapa atual");
    i18n.text($("build-pct"), percentText(pct));
    $("build-bar").style.width = pct + "%";
    $("build-live").classList.toggle("failed", build.state === "failed");
    if (buildRunning) {
      const left = remaining(build);
      i18n.text($("build-eta"), left === null ? "calculando…" : minutes(left));
      i18n.text($("build-finish"), left === null ? "—" : new Date(Date.now() + left * 1000).toLocaleTimeString(i18n.language, { hour: "2-digit", minute: "2-digit" }));
      tick();
    } else {
      i18n.text($("build-eta"), "—");
      i18n.text($("build-finish"), "—");
      if (build.duration_s) i18n.text($("build-elapsed"), clock(build.duration_s));
    }
    if (build.state === "failed") $("build-idle").hidden = false;
  }
  i18n.text($("build-took"), build.duration_s && build.state === "candidate"
    ? "Concluída em " + clock(build.duration_s) + ". Gameplay ainda experimental."
    : "Build experimental; gameplay ainda em validação.");
  i18n.text($("build-detail"), dlcRunning ? status.dlc_import.detail : build.state === "failed" || build.state === "cancelled" ? build.detail : "", { translateFields: true });
  $("build-detail").classList.toggle("error", build.state === "failed");
  let buildStep = "pending";
  if (dlcRunning) {
    setStep("stage-build", "prepare-state", "running", "Importando DLC…");
    buildStep = "running";
  } else if (buildRunning) {
    setStep("stage-build", "prepare-state", "running", percentText(build.percent || 0));
    buildStep = "running";
  } else if (build.state === "failed") {
    setStep("stage-build", "prepare-state", "failed", "Requer atenção");
    buildStep = "failed";
  } else if (build.state === "cancelled") setStep("stage-build", "prepare-state", "pending", "Cancelada");
  else if (stale) setStep("stage-build", "prepare-state", "pending", "Atualizar");
  else if (done) {
    setStep("stage-build", "prepare-state", "done", "Pronta");
    buildStep = "done";
  } else setStep("stage-build", "prepare-state", "pending", "Pendente");
  $("step-build").dataset.state = buildStep;
  i18n.text($("build-summary"), buildRunning
    ? (build.phase || "Em andamento")
    : done
      ? "Jogo pronto."
      : "Traduz e compila o jogo para o seu PC.");
  if (buildRunning) i18n.append($("build-summary"), " · " + percentText(build.percent || 0));

  // The step to act on is open; finished ones close unless the user opened them.
  const current = buildRunning ? "step-build" : toolsState !== "done" ? "step-tools"
    : build.state === "failed" || done || stale ? "step-build"
      : !filesReady ? "step-files" : "step-build";
  const open = new Set([current, ...userOpened]);
  if (toolsState !== "done" && !filesReady) open.add("step-files"); // (files can be chosen while tools download)
  steps.forEach((id) => openStep(id, open.has(id)));

  if (status.installed) setStep(null, "play-state", "done", "Disponível");
  else if (status.candidate) setStep(null, "play-state", "partial", "Build experimental");
  else setStep(null, "play-state", "pending", "Bloqueado");
  window.dispatchEvent(new CustomEvent("installationstatus", {detail: status}));
}

/* ---------- Multijogador (Steam) ---------- */
let roomMenu = 0;
let previousSession = null;
let lastSteamError = null;
let steamData = null;
function listItem(text, buttons) {
  const row = document.createElement("li");
  const label = document.createElement("span");
  label.textContent = text;
  row.append(label, ...buttons);
  return row;
}
function steamButton(text, fn, primary = false) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = primary ? "primary" : "ghost";
  i18n.text(button, text);
  button.onclick = () => action(fn);
  return button;
}
function steamJoinButtons(lobby, manualLabel = "Entrar") {
  if (!previousSession?.directJoin) return [steamButton(manualLabel, () => joinSteam(lobby), true)];
  return [
    steamButton("Entrar (1P)", () => joinSteam(lobby, 1), true),
    steamButton("Entrar (2P)", () => joinSteam(lobby, 2)),
  ];
}
function renderSteam() {
  const data = steamData;
  const hosting = !!data?.room && !!previousSession?.hosting;
  $("steam-invites").replaceChildren(...(data?.invites ?? []).map((invite) =>
    listItem(i18n.t("Convite de {0}").replace("{0}", invite.friend), [
      ...steamJoinButtons(invite.lobby, "Aceitar"),
      steamButton("Recusar", () => api("steam/dismiss", { lobby: invite.lobby })),
    ])));
  const rooms = (data?.friends ?? []).filter((friend) => friend.room && friend.room !== data.room);
  $("steam-rooms").replaceChildren(...rooms.map((friend) =>
    listItem(i18n.t("Sala de {0}").replace("{0}", friend.name), steamJoinButtons(friend.room))));
  $("steam-empty").hidden = !!(data?.invites?.length || rooms.length);
  const filter = $("friend-filter").value.trim().toLowerCase();
  const friends = (data?.friends ?? []).filter((friend) => friend.name.toLowerCase().includes(filter));
  $("steam-friends").replaceChildren(...friends.map((friend) => {
    const row = listItem(friend.name, hosting ? [steamButton("Convidar", () => api("steam/invite", { friend: friend.id }))] : []);
    const presence = document.createElement("small");
    presence.className = "mp-presence";
    i18n.text(presence, { online: "Online", busy: "Ocupado", away: "Ausente", offline: "Offline" }[friend.presence]
      || (friend.online ? "Online" : "Offline"));
    row.querySelector("span").append(presence);
    return row;
  }));
  if (!friends.length) {
    const empty = document.createElement("li");
    i18n.text(empty, data ? (filter ? "Nenhum amigo encontrado nesta busca." : "Nenhum amigo disponível na lista da Steam.") : "Abra a Steam para ver seus amigos.");
    $("steam-friends").replaceChildren(empty);
  }
}
async function loadSteam() {
  if ($("session").hidden) return;
  try {
    const mii = await api("mii");
    const name = mii.active?.appearance?.name;
    i18n.text($("mp-mii-text"), name ? `Você entra nas salas como ${name}.` : "Crie seu Mii para abrir ou entrar em salas.");
    i18n.text($("mp-mii-edit"), name ? "Trocar Mii" : "Criar Mii agora");
    window.miiIcon?.($("mp-mii"));
  } catch (_) {}
  try {
    steamData = await api("steam/friends");
    i18n.text($("steam-state"), steamData.persona ? `Conectado à Steam como ${steamData.persona}.` : "Conectado à Steam.");
  } catch (error) {
    steamData = null;
    i18n.text($("steam-state"), error.message);
  }
  renderSteam();
}
const hostSteam = automatic => action(() => withPilot("session", () => api("steam/host", { automatic })));
$("steam-host").onclick = () => hostSteam(true);
$("steam-host-manual").onclick = () => hostSteam(false);
i18n.text($("steam-navigation").options[0], "Entrar automaticamente no jogo");
i18n.text($("steam-navigation").options[1], "Navegar manualmente no jogo");
$("steam-navigation").onchange = () => action(() => api("steam/navigation", {
  automatic: $("steam-navigation").value === "automatic",
}));
$("steam-overlay").onclick = () => action(() => api("session/steam-overlay-invite", {}));
$("friend-filter").oninput = renderSteam;
$("leave").onclick = () => action(() => api("session/stop", {}));
document.querySelector('[data-tab="session"]').addEventListener("click", () => loadSteam());
setInterval(() => loadSteam(), 5000);

/* ---------- Jogar e suporte ---------- */
const playSolo = () => api("play", { online: false });
$("play-solo").onclick = () => action(() => withPilot("play", playSolo));
$("play-online").onclick = () => action(() => withPilot("play", () => api("play", { online: true })));
const playNextendo = () => api("play", { online: false, nextendo: true });
$("play-nextendo").onclick = () => action(() => withPilot("play", () => {
  if ($("play-nextendo").dataset.trusted === "true") return playNextendo();
  $("nextendo-consent").showModal();
  return viewOnly;
}));
$("nextendo-cancel").onclick = () => $("nextendo-consent").close();
$("community-links").onclick = event => {
  const link = event.target.closest("a");
  if (!link || (!window.__TAURI_INTERNALS__ && $("community-links").dataset.native !== "true")) return;
  event.preventDefault();
  api("community/link", { url: link.href }).catch(error => notice(error.message, true));
};
$("nextendo-account-links").onclick = event => {
  const link = event.target.closest("a");
  if (!link || $("nextendo-account-links").dataset.native !== "true") return;
  event.preventDefault();
  action(() => api("nextendo/account", { register: link.pathname === "/register" }));
};
$("nextendo-accept").onclick = () => action(async () => {
  const key = $("nextendo-key").textContent;
  $("nextendo-consent").close();
  await api("nextendo/trust", { key });
  return playNextendo();
});
let lastReport = null, lastRefusal = null;
let update = null;
function renderUpdate(result) {
  update = result;
  i18n.text($("update-state"), result.message);
  $("update-install").disabled = !(result.available && result.installable);
  $("update-chip").hidden = !result.available;
  if (result.available && result.managed)
    i18n.append($("update-state"), " O RecompLauncher gerencia esta instalação: atualize por ele.");
  else if (result.available && !result.installable)
    i18n.append($("update-state"), " Esta é uma edição de desenvolvimento: atualize pelo git.");
}
$("update-check").onclick = () =>
  action(async () => {
    const result = await api("update/check", {});
    renderUpdate(result);
    return result;
  });
$("update-install").onclick = () =>
  action(async () => {
    if (!update?.available) return { message: "Verifique as atualizações primeiro." };
    if (!confirm(i18n.t(`Instalar ${update.latest.tag} agora? O Launcher será fechado e reaberto.`)))
      return { message: "Atualização adiada." };
    return api("update/install", {});
  });
$("report").onclick = () =>
  action(async () => {
    const result = await api("report", {});
    lastReport = result.path;
    $("report-path").textContent = result.path;
    return result;
  });
$("open-reports").onclick = () => action(() => api("open", { what: "reports" }));
$("open-data").onclick = () => action(() => api("open", { what: "data" }));

async function refresh() {
  const status = await api("status");
  // Windows installs the verified AMD/NVIDIA components (Graphics); Linux builds them on the FSR page.
  window.mk8Platform = status.platform;
  const fsrTab = document.querySelector('[data-tab="fsr"]');
  if (fsrTab) fsrTab.hidden = status.platform !== "linux";
  if (status.steam_join_after_mii && !busy) {
    const lobby = await api("steam/claim-join", {});
    if (lobby) await action(() => joinSteam(lobby));
  }
  const dlcBusy = status.dlc_import?.state === "running" || status.ctgp_import?.state === "running";
  if (status.room_menu !== roomMenu) {
    roomMenu = status.room_menu;
    showTab("session");
    loadSteam();
  }
  const running = status.build.state === "running";
  i18n.text($("version"), "v" + status.version);
  $("open-reports").hidden = !status.windowed;
  $("open-data").hidden = !status.windowed;
  $("data-dir").textContent = status.data_dir;
  const refusal = status.nextendo_refusal_message;
  if (refusal && refusal !== lastRefusal && lastReport !== null) notice(refusal, true);
  lastRefusal = refusal;
  if (status.last_report && status.last_report !== lastReport) {
    if (lastReport !== null && !refusal) notice("O jogo fechou com erro. Um relatório foi salvo em Suporte.", true);
    lastReport = status.last_report;
    $("report-path").textContent = status.last_report;
  } else if (lastReport === null) lastReport = "";
  i18n.text($("build-state"), {
      idle: status.candidate ? "Pronto" : "Aguardando",
      running: "Build em andamento",
      failed: "Requer atenção",
      candidate: "Pronto para jogar",
      cancelled: "Cancelado",
    }[status.build.state] || status.build.state);
  renderInstall(status);
  if (!$("dlc-files").hidden) await refreshDlcFiles();
  if ((!$("settings").hidden || !$("play").hidden) && !settingsDirty) await loadGameSettings();
  i18n.text($("installation-state"), status.installed
    ? "Instalação local disponível; compatibilidade de gameplay em validação."
    : "Nenhuma instalação de jogo ativada.");
  i18n.text($("game-state"), status.game_pid
    ? "Processo do jogo em execução."
    : status.game_exit
      ? refusal || "Processo encerrado: " + status.game_exit
      : status.candidate
        ? "Build experimental disponível para teste."
        : "Prepare o jogo para habilitar a execução.");
  const miiJobs = Object.values(status.mii_preparation || {});
  const miiBusy = miiJobs.some(job => job.state === "running");
  const miiFailure = miiJobs.find(job => job.state === "failed");
  const miiDone = miiJobs.some(job => job.state === "done");
  const miiText = miiBusy ? "Preparando os modelos Mii. Jogar será liberado ao concluir."
    : miiFailure ? miiFailure.detail : miiDone ? "Modelos Mii prontos. Você já pode jogar." : "";
  $("mii-preparation-state").hidden = !miiText;
  i18n.text($("mii-preparation-state"), miiText);
  if (!miiBusy && $("notice").dataset.message === "Aguarde a conversão Mii terminar.") {
    notice(miiText, !!miiFailure);
  }
  $("play-solo").disabled =
    !(status.installed || status.candidate) || !!status.game_pid || running || status.setup.state === "running" || miiBusy || status.dlc_import?.state === "running";
  $("play-online").disabled = $("play-solo").disabled || !status.session.connected;
  $("play-nextendo").dataset.trusted = String(status.nextendo_trusted);
  $("community-links").dataset.native = String(status.windowed);
  $("nextendo-account-links").dataset.native = String(status.windowed);
  $("nextendo-key").textContent = status.nextendo_game_key;
  $("nextendo-rebuild").hidden = !(status.candidate || status.installed) || status.nextendo_supported;
  $("play-nextendo").disabled = $("play-solo").disabled || !status.nextendo_supported;
  const session = status.session;
  const active = session.hosting || session.slot !== null;
  for (const id of ["steam-host", "steam-host-manual"]) {
    $(id).hidden = active;
    $(id).disabled = !!status.game_pid || running || status.setup.state === "running" || miiBusy || dlcBusy;
  }
  if (!busy && document.activeElement !== $("steam-navigation")) {
    $("steam-navigation").value = session.steam_auto_join === false ? "manual" : "automatic";
  }
  $("steam-room").hidden = !active;
  $("leave").disabled = !!status.game_pid;
  i18n.text($("network-state"), session.connected ? "Na sala" : active ? "Conectando" : "Sem sala");
  const guests = Math.max(0, session.participants - (session.connected ? 1 : 0));
  i18n.text($("peers"), session.pending_play
    ? "Abrindo o jogo na sala…"
    : session.hosting
      ? guests > 0
        ? `${guests} amigo(s) na sua sala.`
        : "Sala aberta. Convide amigos da Steam."
      : session.connected
        ? "Você está na sala do seu amigo."
        : "Conectando à sala…");
  if (session.steam_error && session.steam_error !== lastSteamError) notice(session.steam_error, true);
  lastSteamError = session.steam_error;
  if (previousSession && session.hosting && guests > previousSession.guests) {
    notice("Um amigo entrou na sua sala.");
  }
  const directJoin = !!session.direct_lan_guest_supported && session.steam_auto_join !== false;
  const upgrade = $("steam-direct-upgrade");
  upgrade.hidden = !(status.installed || status.candidate) || !!session.direct_lan_guest_supported;
  if (!upgrade.hidden) i18n.text(upgrade, status.installed
    ? "O launcher usa a instalação qualificada mesmo quando há uma candidata mais recente. Atualize a instalação qualificada para entrar diretamente ou abra LAN Play no jogo."
    : "Atualize o jogo preparado para abrir a lista LAN diretamente. Até lá, navegue até LAN Play no jogo.");
  const joinsChanged = previousSession?.directJoin !== directJoin || previousSession?.hosting !== session.hosting;
  previousSession = { connected: session.connected, guests, hosting: session.hosting, directJoin };
  if (joinsChanged) renderSteam();
  const gameLog = await api("game/log");
  $("game-log").textContent = gameLog.text || i18n.t("Nenhum teste iniciado.");
  const applied = [...(gameLog.text || "").matchAll(/^\[graphics\] (fsr1|3\.1\.6|4\.1\.2|dlss|native) (\d+x\d+) -> (\d+x\d+)\s*$/gm)].at(-1);
  const methods = {fsr1: "FSR 1", "3.1.6": "FSR 3.1.6", "4.1.2": "FSR 4.1.2", dlss: "DLSS SR", native: i18n.t("Imagem do jogo")};
  graphicsResult = applied ? i18n.t(status.game_pid ? "Em uso" : "Última sessão") + " · " + methods[applied[1]] + " · " + applied[2] + " → " + applied[3] : "";
  if ($("graphics-active")) $("graphics-active").textContent = graphicsResult;
  const log = await api("log");
  const buildLog = $("build-log");
  const atEnd = buildLog.scrollTop + buildLog.clientHeight >= buildLog.scrollHeight - 30;
  i18n.log(buildLog, log.text || status.build.detail);
  if (atEnd) buildLog.scrollTop = buildLog.scrollHeight;
  if (status.build.state === "failed" && buildLog.hidden) {
    buildLog.hidden = false;
    i18n.text(document.querySelector('[data-log="build-log"]'), "Ocultar log");
  }
  if (status.setup.state !== "idle") {
    const setupLog = await api("setup/log");
    i18n.log($("setup-log"), setupLog.text || status.setup.detail);
  }
  if (status.dlc_import && status.dlc_import.state !== "idle") {
    const log = await api("dlc/log");
    i18n.log($("dlc-log"), log.text || status.dlc_import.detail);
  }
  if (status.ctgp_import && status.ctgp_import.state !== "idle") {
    const log = await api("ctgp/log");
    i18n.log($("ctgp-log"), log.text || status.ctgp_import.detail);
  }
  return status;
}
(async () => {
  try {
    savedConfig = await api("config");
    fieldNames.forEach((key) => ($(key).value = savedConfig[key] || ""));
    if (!savedConfig.base_package && !savedConfig.update_package && savedConfig.exefs) {
      $("folder-mode").open = true;
      $("game-folder").value = savedConfig.exefs.replace(/[\\/]exefs[\\/]?$/i, "");
    }
    const status = await refresh();
    const linkedTab = location.hash.slice(1);
    if (linkedTab === "create-mii-to-play") {
      history.replaceState(null, "", "#play");
      await withPilot("play", playSolo);
    }
    else if (["install", "settings", "play", "miis", "session", "support", "fsr"].includes(linkedTab)) showTab(linkedTab);
    else if (!pendingPilotPlay && status.tools_ready && (status.candidate || status.installed) && !status.candidate_stale) showTab("play");
    i18n.text($("update-state"), "Versão instalada: " + status.version);
    if (status.updates.configured) api("update/check", {}).then(renderUpdate).catch(() => {});
    else i18n.append($("update-state"), ". Atualizações automáticas não configuradas nesta edição.");
  } catch (error) {
    notice(error.message, true);
  }
  setInterval(() => refresh().catch((error) => notice("Launcher indisponível: " + error.message, true)), 2000);
})();

window.addEventListener("languagechange", () => refresh().catch((error) => notice(error.message, true)));

$("play-dlc-manage").onclick = () => {
  showTab("install");
  $("dlc-card").scrollIntoView({ block: "center" });
};
