import { get, post } from "../api.js";
import { customThumbnail, hasCustomModel, mountCustomScene } from "../games/custom-scene.js";
import { customChoice, openTreeStudio } from "./tree.js";
import { playUISound } from "./settings.js";

const SLOTS = {
  head: ["Голова", "person_head_base"],
  torso: ["Верх", "wardrobe_torso_tee"],
  legs: ["Низ", "wardrobe_legs_shorts"],
  feet: ["Обувь", "wardrobe_feet_trainers"],
  cape: ["Плащи", null],
};

export function personCodes(loadout) {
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
    </div>
    <div class="character-controls">
      <div class="character-slots" role="group" aria-label="Слоты экипировки" ${window.kov.beta ? "hidden" : ""}>
        ${Object.entries(SLOTS).map(([code, [label]]) =>
          `<button type="button" data-slot="${code}" aria-pressed="false">${label}</button>`
        ).join("")}
      </div>
      <div class="custom-wardrobe-list" aria-label="Коллекция"></div>
    </div>
  `, { opener, preserveScroll: true, label: "Персонаж" });
  modal.classList.add("custom-studio", "character-studio");
  const scene = mountCustomScene(modal.querySelector(".custom-stage-3d"), {
    base: "person", codes: personCodes(profile.skin_loadout), interactive: true,
  });
  const list = modal.querySelector(".custom-wardrobe-list");
  let slot = "torso";
  let saving = false;
  let revision = 0;
  let loadout = {...profile.skin_loadout};

  function updateButtons() {
    list.toggleAttribute("aria-busy", saving);
    for (const button of list.querySelectorAll("button[data-skin]")) {
      const current = loadout[slot] === button.dataset.skin;
      button.setAttribute("aria-pressed", String(current));
      button.toggleAttribute("data-wearing", current);
      button.disabled = saving || button.hasAttribute("data-locked");
    }
  }

  function renderSlot() {
    const owned = new Set((profile.skin_inventory || []).filter(row => row.quantity > 0).map(row => row.item.id));
    const pieces = (profile.skin_catalog || []).filter(item => item.skin_slot === slot);
    list.innerHTML = `<div class="custom-decor-grid">${pieces.map(item =>
      customChoice(item, loadout[slot] === item.code, "skin").replace(
        'class="custom-choice"', owned.has(item.id) ? 'class="custom-choice"' : 'class="custom-choice" data-locked'
      )
    ).join("")}</div>`;
    list.scrollTop = 0;
    modal.querySelectorAll("[data-slot]").forEach(button =>
      button.setAttribute("aria-pressed", String(button.dataset.slot === slot)));
    updateButtons();
  }

  function paintModel() {
    const codes = personCodes(loadout);
    scene.setDecorations(codes);
    updatePreview(codes);
  }

  function acceptProfile(fresh) {
    profile.skin_inventory = fresh.skin_inventory;
    profile.skin_catalog = fresh.skin_catalog;
    profile.skin_loadout = fresh.skin_loadout;
    loadout = {...fresh.skin_loadout};
    paintModel();
  }

  async function wear(code) {
    if (saving) return;
    const activeSlot = slot;
    const item = (profile.skin_inventory || []).find(row =>
      row.quantity > 0 && row.item.code === code && row.item.skin_slot === activeSlot)?.item;
    if (!item) return;
    const previous = loadout[activeSlot];
    const remove = previous === code;
    saving = true;
    revision += 1;
    loadout[activeSlot] = remove ? null : code;
    playUISound("click");
    paintModel();
    updateButtons();
    try {
      const response = await post(remove ? "/api/profile/skins/unequip" : "/api/profile/skins/equip",
        remove ? {slot:activeSlot} : {slot:activeSlot,item_id:item.id});
      acceptProfile(response);
      window.kov.emit("skins:update", {loadout:response.skin_loadout});
    } catch (error) {
      loadout[activeSlot] = previous;
      paintModel();
      window.kov.toast(error.message || "Не удалось сохранить экипировку");
    } finally {
      saving = false;
      if (modal.isConnected) updateButtons();
    }
  }

  modal.addEventListener("click", event => {
    const button = event.target.closest("button");
    if (!button || button.disabled) return;
    if (button.dataset.slot && slot !== button.dataset.slot) {
      slot = button.dataset.slot;
      renderSlot();
      scene.setAngle(slot === "cape" ? "back" : "front");
    } else if (button.dataset.skin) {
      void wear(button.dataset.skin);
    }
  });
  renderSlot();
  if (window.kov.beta) return;
  const initialRevision = revision;
  get("/api/profile/me", {force:true}).then(fresh => {
    if (!modal.isConnected || revision !== initialRevision) return;
    acceptProfile(fresh);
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
