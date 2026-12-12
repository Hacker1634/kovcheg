import { itemArtKey, PACK_MODELS } from "./item-catalog.js";
import { renderKovboxItemFrames } from "./kovbox-view.js";

const frames = new Map();
const selector = "canvas[data-item-art]";
let preparing;

export function itemArtMarkup(item) {
  const key = itemArtKey(item);
  return key ? `<canvas class="item-art-canvas" data-item-art="${key}" aria-hidden="true"></canvas>` : "";
}

function paint(canvas) {
  const frame = frames.get(canvas.dataset.itemArt);
  if (!frame || canvas.dataset.painted) return;
  canvas.width = frame.width;
  canvas.height = frame.height;
  canvas.getContext("2d").drawImage(frame, 0, 0);
  canvas.dataset.painted = "true";
}

export function paintItemArt(root) {
  if (root.matches?.(selector)) paint(root);
  root.querySelectorAll?.(selector).forEach(paint);
}

export function prepareItemArt() {
  if (preparing) return preparing;
  const observer = new MutationObserver(records => {
    for (const record of records) {
      for (const node of record.addedNodes) paintItemArt(node);
    }
  });
  observer.observe(document.body, { childList: true, subtree: true });

  const accept = frame => {
    frames.set(frame.key, frame.canvas);
    document.querySelectorAll(`${selector}[data-item-art="${frame.key}"]`).forEach(paint);
  };
  preparing = Promise.allSettled([
    renderKovboxItemFrames(accept),
    import("./product-pack-view.js").then(({ renderPackageFrames }) => renderPackageFrames(PACK_MODELS, accept)),
  ]);
  return preparing;
}
