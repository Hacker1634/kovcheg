import { productImg } from "../api.js";
import { playGiftCue } from "../games/gift-audio.js";
import { mountSweetGiftOpening } from "../games/kovbox-view.js";
import { productModel, sweetGiftVariant } from "./product-models.js";
import { itemArtMarkup, paintItemArt } from "../games/item-art.js";
import { getSettings } from "./settings.js";

const wait = (ms) => new Promise(resolve => setTimeout(resolve, ms));
const escape = (text = "") => text.replace(/[&<>"']/g, char =>
  ({ "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;" }[char]));

export function presentGift(result, {pose,notifyClaim}) {
  const variant = sweetGiftVariant(result.pool.code);
  if (!variant || !result.rewards.length) return;
  const giftArt = itemArtMarkup({lootbox_pool_code:result.pool.code});
  const reduceMotion = getSettings().reduceMotion || matchMedia("(prefers-reduced-motion: reduce)").matches;
  const modal = window.kov.showModal(`
    <button class="close sweet-open-close" type="button" aria-label="Закрыть" onclick="closeModal()">×</button>
    <h2 class="sweet-open-title"></h2>
    <div class="sweet-open-stage">
      <div class="sweet-open-light" aria-hidden="true"></div>
      <button class="sweet-open-model" type="button" aria-label="Открыть подарок">
        <span class="kovbox-view">${giftArt}</span>
      </button>
      <div class="sweet-open-showcase" aria-hidden="true" hidden></div>
      <ul class="sweet-open-contents" aria-label="Полученные предметы" hidden></ul>
    </div>
    <footer class="sweet-open-footer">
      <p role="status">Нажми на подарок</p>
      <button class="btn sweet-open-claim" type="button" hidden>Забрать</button>
    </footer>
  `, {label:result.pool.name,preserveScroll:true});
  modal.closest(".modal-overlay").classList.add("sweet-open-layer");
  modal.classList.add("sweet-open", "sweet-gift-preview");
  modal.dataset.gift = variant;
  modal.dataset.phase = "ready";
  modal.querySelector("h2").textContent = result.pool.name;

  const modelButton = modal.querySelector(".sweet-open-model");
  const status = modal.querySelector(".sweet-open-footer > p");
  const claimButton = modal.querySelector(".sweet-open-claim");
  const host = modal.querySelector(".sweet-open-model .kovbox-view");
  const prize = modal.querySelector(".sweet-open-showcase");
  const contents = modal.querySelector(".sweet-open-contents");
  paintItemArt(modal);
  const box = mountSweetGiftOpening(host,variant,{pose,reduceMotion});
  const packs = import("../games/product-pack-view.js").catch(() => null);
  let prizeView, opening = false;
  modelButton.focus({preventScroll:true});

  modelButton.addEventListener("click", async () => {
    if (opening) return;
    opening = true;
    modal.dataset.phase = "opening";
    modelButton.disabled = true;
    status.textContent = "";
    playGiftCue(variant,"open");
    box?.openGift(680);
    const library = await packs;
    await wait(reduceMotion ? 140 : 690);
    if (!modal.isConnected) return;
    modal.dataset.phase = "reveal";
    for (const [index,reward] of result.rewards.entries()) {
      if (!modal.isConnected) return;
      const item = reward.item;
      const model = productModel(item);
      const label = item?.name || reward.label;
      status.textContent = label;
      prize.hidden = false;
      prize.innerHTML = `<div class="pack-preview" data-prize-index="${index + 1}">${
        itemArtMarkup(item) || productImg(item,"md")
      }</div>`;
      paintItemArt(prize);
      playGiftCue(variant,"prize",index,item?.category);
      if (model && library) {
        try {
          prizeView = library.mountPackageView(prize.firstElementChild,model,{reduceMotion,reveal:true});
        } catch (_) {}
      }
      await wait(reduceMotion ? 700 : 1170);
      prizeView?.dispose();
      prizeView = null;
    }
    if (!modal.isConnected) return;
    prize.hidden = true;
    prize.replaceChildren();
    contents.innerHTML = result.rewards.map(({item,label}) => `
      <li>${productImg(item,"md")}<span>${escape(item?.name || label)}</span></li>`).join("");
    contents.hidden = false;
    modal.dataset.phase = "done";
    status.textContent = "";
    claimButton.hidden = false;
    claimButton.focus({preventScroll:true});
    playGiftCue(variant,"finish");
  });

  claimButton.addEventListener("click", () => {
    notifyClaim();
    window.closeModal();
  });
}
