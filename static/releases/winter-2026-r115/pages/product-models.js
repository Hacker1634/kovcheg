import { productImg } from "../api.js";
import { kovboxModelName, kovboxPoster } from "../games/kovbox-models.js";
import { mountBetaTokenView, mountKovboxView, mountSweetGiftView } from "../games/kovbox-view.js";
import { itemArtMarkup } from "../games/item-art.js";
import { itemArtKey, productModel, sweetGiftVariant, sweetFragmentVariant } from "../games/item-catalog.js";

export { productModel, sweetGiftVariant, sweetFragmentVariant };

export function itemPreviewMarkup(item) {
  const rendered = itemArtMarkup(item);
  if (rendered) {
    if (productModel(item)) {
      return `<div class="pack-preview pack-model-preview" role="group" aria-label="Повернуть упаковку">${rendered}</div>`;
    }
    const fragment = sweetFragmentVariant(item.code);
    const kind = item.code === "beta_token" ? "token" : fragment ? "fragment" : "gift";
    const label = { token: "Повернуть жетон", fragment: "Повернуть фрагмент", gift: "Повернуть подарок" }[kind];
    return `<div class="kovbox-preview item-model-preview" data-item-kind="${kind}">
      <div class="kovbox-view" role="group" aria-label="${label}">${rendered}</div>
    </div>`;
  }
  const model = kovboxModelName(item.lootbox_pool_code);
  if (model) {
    return `<div class="kovbox-preview" data-model="${model}">
      <div class="kovbox-view" role="group" aria-label="Вращение ковбокса стрелками">
        <div class="kovbox-placeholder"><div class="img-frame img-frame-xl">
          <img src="${kovboxPoster(item.lootbox_pool_code)}" alt="" class="img-contain" draggable="false">
        </div></div>
      </div>
    </div>`;
  }
  return productImg(item, "xl");
}

export function loadItemPreview(modal, item, reduceMotion) {
  const key = itemArtKey(item);
  if (key === "beta-token") return mountBetaTokenView(modal.querySelector(".kovbox-view"), reduceMotion);
  const fragment = sweetFragmentVariant(item.code);
  const gift = fragment || sweetGiftVariant(item.lootbox_pool_code);
  if (gift) {
    return mountSweetGiftView(modal.querySelector(".kovbox-view"), {
      code: gift, fragment: Boolean(fragment), reduceMotion,
    });
  }
  if (kovboxModelName(item.lootbox_pool_code)) {
    return mountKovboxView(modal.querySelector(".kovbox-view"), {
      code: item.lootbox_pool_code, interactive: true, freeRotation: true, returnToPose: true, reduceMotion,
    });
  }
  const pack = productModel(item);
  const host = modal.querySelector(".pack-preview");
  if (pack && host) {
    void import("../games/product-pack-view.js").then(({ mountPackageView }) => {
      mountPackageView(host, pack, { reduceMotion, springBack: modal.classList.contains("inventory-item-dialog") });
    }).catch(error => console.warn("3D-упаковка недоступна", error));
  }
  return null;
}
