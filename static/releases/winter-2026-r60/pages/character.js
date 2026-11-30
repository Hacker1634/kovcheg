import { get, post } from "../api.js";
import { escapeText } from "../ui.js";
import { customThumbnail, hasCustomModel, mountCustomScene } from "../games/custom-scene.js";
import { customChoice, openTreeStudio } from "./tree.js";
import { playUISound } from "./settings.js";

const SLOTS = {
  head: ["Голова", "wardrobe_head_crop"],
  torso: ["Верх", "wardrobe_torso_tee"],
  legs: ["Низ", "wardrobe_legs_shorts"],
  feet: ["Обувь", "wardrobe_feet_trainers"],
  cape: ["Плащи", null],
};

function personCodes(loadout) {
  return Object.entries(SLOTS).map(([slot, [, fallback]]) => {
    const code = loadout?.[slot];
    return code?.startsWith("wardrobe_") && hasCustomModel(code, true) ? code : fallback;
  }).filter(Boolean);
}

function openCharacterStudio(profile, opener, updatePreview) {
  const modal = window.kov.showModal(`
    <header class="custom-studio-head">
      <h2>Персонаж</h2>
      <button type="button" class="close" aria-label="Закрыть" onclick="closeModal()">×</button>
    </header>
    <div class="character-dressing">
      <div class="custom-stage-3d" tabindex="0" role="group" aria-label="Повернуть персонажа"></div>
      <div class="character-camera" role="group" aria-label="Ракурс">
        <button type="button" data-camera="front">Спереди</button>
        <button type="button" data-camera="back">Со спины</button>
      </div>
    </div>
    <div class="character-controls">
      <div class="character-slots" role="group" aria-label="Слоты экипировки">
        ${Object.entries(SLOTS).map(([code, [label]]) =>
          `<button type="button" data-slot="${code}" aria-pressed="false">${label}</button>`
        ).join("")}
      </div>
      <div class="custom-wardrobe-list" aria-label="Коллекция"></div>
      <div class="character-selection">
        <div class="character-piece"><strong></strong><span role="status" aria-live="polite"></span></div>
        <button type="button" class="character-equip" data-equip>Надеть</button>
      </div>
    </div>
  `, { opener, preserveScroll: true, label: "Персонаж" });
  modal.classList.add("custom-studio", "character-studio");
  const scene = mountCustomScene(modal.querySelector(".custom-stage-3d"), {
    base: "person", codes: personCodes(profile.skin_loadout), interactive: true,
  });
  const list = modal.querySelector(".custom-wardrobe-list");
  const chooseButton = modal.querySelector("[data-equip]");
  const label = modal.querySelector(".character-piece strong");
  const status = modal.querySelector(".character-piece span");
  let slot = "torso";
  let selected = profile.skin_loadout?.[slot] || null;
  let saving = false;
  let mutation = 0;

  function ownedIds() {
    return new Set((profile.skin_inventory || []).map(({ item }) => item.id));
  }

  function selectionItem() {
    return profile.skin_catalog?.find(item => item.code === selected && item.skin_slot === slot);
  }

  function showSelection() {
    const confirmed = profile.skin_loadout?.[slot] || null;
    const item = selectionItem();
    const owned = item && ownedIds().has(item.id);
    const next = selected === confirmed ? null : selected;
    const unchanged = selected === null && confirmed === null;
    label.textContent = item?.name || (slot === "cape" ? "Без плаща" : "Базовый вид");
    status.textContent = saving ? "Сохраняем…" : unchanged || selected === confirmed ? "Надето" :
      selected === null || owned ? "Примерка" : "Не получено";
    chooseButton.textContent = next === null && confirmed ? "Снять" : "Надеть";
    chooseButton.disabled = saving || unchanged || (next !== null && !owned);
    scene.setDecorations(personCodes({ ...profile.skin_loadout, [slot]: selected }));
    list.querySelectorAll("button").forEach(button => {
      const code = button.dataset.skin || null;
      button.setAttribute("aria-pressed", String(code === selected));
      button.toggleAttribute("data-wearing", code === confirmed);
    });
  }

  function renderSlot() {
    const owned = ownedIds();
    const pieces = (profile.skin_catalog || []).filter(item => item.skin_slot === slot);
    const base = slot === "cape" ? "Без плаща" : "Базовый вид";
    const clear = `<button type="button" class="custom-choice character-clear" data-skin="" aria-pressed="false">
      <span aria-hidden="true">−</span><span class="custom-choice-name">${base}</span>
    </button>`;
    list.innerHTML = `<div class="custom-decor-grid">${clear}${pieces.map(item =>
      customChoice(item, item.code === selected, "skin").replace(
        'class="custom-choice"', owned.has(item.id) ? 'class="custom-choice"' : 'class="custom-choice" data-locked'
      )
    ).join("")}</div>`;
    list.scrollTop = 0;
    modal.querySelectorAll("[data-slot]").forEach(button =>
      button.setAttribute("aria-pressed", String(button.dataset.slot === slot)));
    showSelection();
  }

  async function save() {
    if (chooseButton.disabled) return;
    const activeSlot = slot;
    const choice = selected;
    const item = selectionItem();
    const remove = !selected || selected === profile.skin_loadout?.[slot];
    mutation += 1;
    saving = true;
    showSelection();
    try {
      const response = await post(remove ? "/api/profile/skins/unequip" : "/api/profile/skins/equip",
        remove ? { slot: activeSlot } : { slot: activeSlot, item_id: item.id });
      profile.skin_inventory = response.skin_inventory;
      profile.skin_catalog = response.skin_catalog;
      profile.skin_loadout = response.skin_loadout;
      updatePreview(personCodes(profile.skin_loadout), profile.skin_loadout);
      window.kov.emit("skins:update", { loadout: response.skin_loadout });
      if (slot === activeSlot && selected === choice) selected = profile.skin_loadout?.[slot] || null;
    } catch (error) {
      window.kov.toast(error.message || "Не удалось сохранить экипировку");
    } finally {
      saving = false;
      if (modal.isConnected) showSelection();
    }
  }

  modal.addEventListener("click", (event) => {
    const button = event.target.closest("button");
    if (!button) return;
    if (button.dataset.camera) {
      scene.setAngle(button.dataset.camera);
    } else if (button.dataset.slot && slot !== button.dataset.slot) {
      slot = button.dataset.slot;
      selected = profile.skin_loadout?.[slot] || null;
      renderSlot();
      scene.setAngle(slot === "cape" ? "back" : "front");
    } else if (button.hasAttribute("data-skin")) {
      selected = button.dataset.skin || null;
      playUISound("click");
      showSelection();
    } else if (button.hasAttribute("data-equip")) {
      void save();
    }
  });
  renderSlot();
  const initialMutation = mutation;
  // The player may have opened a Kovbox since the profile was drawn.
  get("/api/profile/me", { force: true }).then(fresh => {
    if (!modal.isConnected || mutation !== initialMutation) return;
    profile.skin_inventory = fresh.skin_inventory;
    profile.skin_catalog = fresh.skin_catalog;
    profile.skin_loadout = fresh.skin_loadout;
    updatePreview(personCodes(profile.skin_loadout), profile.skin_loadout);
    renderSlot();
  }).catch(() => {});
}

export function skinRewardArt(item) {
  if (!(item.skin_slot in SLOTS) || !item.code?.startsWith("wardrobe_")) return "";
  return `<img src="${customThumbnail(item.code)}" alt="" draggable="false">`;
}

export function mountCharacterCard(root, profile) {
  const mount = root.querySelector("#character-card");
  if (!mount) return;
  mount._customScenes?.forEach(scene => scene.dispose());
  mount.innerHTML = `
    <button type="button" class="custom-profile-card custom-person-card" data-open-custom="character">
      <span class="custom-profile-model" aria-hidden="true"></span>
      <span class="character-card-label"><strong>Персонаж</strong><svg aria-hidden="true" viewBox="0 0 20 20">
        <path d="m8 5 5 5-5 5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
      </svg></span>
    </button>
    <button type="button" class="custom-profile-card" data-open-custom="tree">
      <span class="custom-profile-model" aria-hidden="true"></span>
      <strong>Ёлочка</strong>
    </button>`;
  const character = mount.querySelector('[data-open-custom="character"]');
  const tree = mount.querySelector('[data-open-custom="tree"]');
  const personView = mountCustomScene(character.firstElementChild, {
    base: "person", codes: personCodes(profile.skin_loadout),
  });
  const treeView = mountCustomScene(tree.firstElementChild, { base: "tree", codes: profile.tree_loadout?.equipped || [] });
  mount._customScenes = [personView, treeView];

  character.addEventListener("click", () => {
    playUISound("click");
    openCharacterStudio(profile, character, personView.setDecorations);
  });
  tree.addEventListener("click", () => {
    playUISound("click");
    openTreeStudio(profile, tree, treeView.setDecorations);
  });
}
