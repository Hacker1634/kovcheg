import { itemArtKey } from "./item-catalog.js";

export function itemArtMarkup(item) {
  const key = itemArtKey(item);
  if (!key) return "";
  const src = new URL("../media/item-frames/" + key + ".webp", import.meta.url).href;
  return `<img class="item-art-canvas" data-item-art="${key}" src="${src}" width="320" height="320" alt="">`;
}
