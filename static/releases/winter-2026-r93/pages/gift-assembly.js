import { mountSweetGiftAssembly, mountSweetGiftView } from "../games/kovbox-view.js";
import { sweetGiftVariant } from "./product-models.js";
import { itemArtMarkup, paintItemArt } from "../games/item-art.js";
import { getSettings, playUISound } from "./settings.js";

function flatPieces(variant) {
  const render = itemArtMarkup({lootbox_pool_code:"sweet-gift-" + variant});
  return Array.from({length: 10}, (_, index) => {
    const col = index % 5;
    const row = Math.floor(index / 5);
    const travelX = (col - 2) * 11;
    const travelY = (row ? 1 : -1) * (20 + Math.abs(col - 2) * 7);
    return `<div class="sweet-assembly-shard" style="--cut-top:${row * 50}%;--cut-right:${80-col*20}%;--cut-bottom:${50-row*50}%;--cut-left:${col*20}%;--dx:${travelX}px;--dy:${travelY}px;--delay:${(index % 5) * 34}ms">${render}</div>`;
  }).join("");
}

export function showGiftAssembly(item) {
  const variant = sweetGiftVariant(item.lootbox_pool_code);
  if (!variant) return;
  const render = itemArtMarkup(item);
  const reduceMotion = getSettings().reduceMotion || matchMedia("(prefers-reduced-motion: reduce)").matches;
  const modal = window.kov.showModal(`
    <button class="close sweet-assembly-close" type="button" aria-label="Закрыть" onclick="closeModal()">×</button>
    <h2 class="sweet-assembly-title"></h2>
    <div class="sweet-assembly-arena">
      <div class="sweet-assembly-flare"></div>
      <div class="sweet-assembly-drawing kovbox-view" role="group" aria-label="Повернуть подарок">${render}</div>
      <div class="sweet-assembly-pieces" hidden>${reduceMotion ? "" : flatPieces(variant)}</div>
    </div>
    <footer class="sweet-assembly-footer" aria-live="polite">
      <p>Собираем подарок…</p>
      <button class="btn" type="button" hidden>Готово</button>
    </footer>
  `, {label:item.name, preserveScroll:true});
  modal.classList.add("sweet-gift-assembly", "sweet-gift-preview");
  modal.dataset.gift = variant;
  paintItemArt(modal);
  modal.querySelector("h2").textContent = item.name;
  const footer = modal.querySelector(".sweet-assembly-footer");
  const button = footer.querySelector("button");
  const drawing = modal.querySelector(".sweet-assembly-drawing");
  const pieces = modal.querySelector(".sweet-assembly-pieces");
  button.addEventListener("click", () => window.closeModal());

  let view, timeout, joined = false, fallback = false, completed = false;

  function onJoin() {
    if (!modal.isConnected || joined) return;
    joined = true;
    modal.classList.add("is-joined");
    playUISound("win");
  }

  function onDone() {
    if (!modal.isConnected || completed) return;
    completed = true;
    modal.classList.add("is-complete");
    footer.querySelector("p").textContent = "Подарок в инвентаре";
    button.hidden = false;
  }

  function showFallback() {
    if (!modal.isConnected || fallback || completed) return;
    clearTimeout(timeout);
    view?.dispose();
    drawing.classList.remove("is-live");
    fallback = true;
    if (reduceMotion || joined) {
      onJoin();
      onDone();
      return;
    }
    pieces.hidden = false;
    modal.classList.add("is-flat");
    setTimeout(() => {
      if (!modal.isConnected) return;
      pieces.hidden = true;
      modal.classList.add("is-flat-joined");
      onJoin();
    }, 1210);
    setTimeout(onDone, 2190);
  }

  if (reduceMotion) {
    onJoin();
    onDone();
    mountSweetGiftView(drawing, { code: variant, reduceMotion: true });
    return;
  }
  modal.classList.add("is-loading-model");
  timeout = setTimeout(showFallback, 2700);
  view = mountSweetGiftAssembly(drawing, variant, {
    onStart() {
      clearTimeout(timeout);
      modal.classList.remove("is-loading-model");
    },
    onJoin,
    onDone,
    onFallback: showFallback,
  });
  if (!view) showFallback();
}
