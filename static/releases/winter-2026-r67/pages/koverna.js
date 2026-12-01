import { icon } from "../ui.js";
import { get, post, peekCached, iconHtml, productImg } from "../api.js";
import { kovboxPoster } from "../games/kovbox-models.js";
import { mountSweetGiftView } from "../games/kovbox-view.js";

import { getSettings, playUISound } from "./settings.js";
import { itemPreviewMarkup, loadItemPreview } from "./product-models.js";
const escapeHtml = (s = "") =>
  s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

let state = {
  mode: "shop", // shop | market
  category: "all",
  shopProducts: null,
  marketListings: [],
};
const shopLoadVersions = new WeakMap();
const marketLoadVersions = new WeakMap();
const KOVBOX_SHOWCASE = [
  ["winter-ice","Ледяной"],["winter-seasonal","Новогодний"],
  ["common","Бронзовый"],["rare","Серебряный"],
  ["epic","Золотой"],["seasonal","Легендарный"],
].map(([pool,name])=>({
  code:"lootbox_"+pool, name, category:"Ковбоксы", lootbox_pool_code:pool,
  image_url:kovboxPoster(pool),
}));
const number = new Intl.NumberFormat("ru");

function priceLabel(price,currency) {
  return price==null ? "" : icon(currency==="snowflakes"?"snowflake":"coin")+
    "<span>"+number.format(price)+"</span>";
}

function shopCard(product,{item=product.item,box=false,listing=false}={}) {
  const cardKey = listing ? product.id : item.code;
  const picture = box
    ? `<img loading="lazy" src="${escapeHtml(item.image_url)}" alt="" draggable="false" decoding="async">`
    : productImg(item,"xl");
  return `<button type="button" class="${box?"kovbox-shop-item":"product"} koverna-open-card"
      ${listing?"data-listing-card":"data-shop-card"}="${escapeHtml(String(cardKey))}">
    ${picture}
    <span class="${box?"kovbox-shop-name":"name"}">${escapeHtml(item.name)}</span>
    <span class="${box?"kovbox-shop-price":"price"}">${priceLabel(product.price,product.currency)}</span>
  </button>`;
}

function renderKovboxShowcase(products = []) {
  const known = new Map(products.map(product=>[product.item.code,product]));
  return `
    <section class="kovbox-shop-card" aria-labelledby="kovbox-shop-title">
      <img class="winter-shop-pig" src="${new URL("../media/pig.webp", import.meta.url).pathname}" alt="" decoding="async">
      <h2 id="kovbox-shop-title">Ковбоксы</h2>
      <div class="kovbox-shop-grid">
        ${KOVBOX_SHOWCASE.map(item=>{
          const product=known.get(item.code)||{item,stock:0,price:null,id:null};
          return shopCard(product,{item,box:true});
        }).join("")}
      </div>
    </section>`;
}

const sweetGifts = [
  ["classic", "Обычный", 2000], ["chocolate", "Шоколадный", 2500],
  ["snacks", "Снековый", 2250], ["large", "Большой", 3500],
].map(([code, name, price]) => ({
  code, name, price, image: new URL("../media/sweet-gifts/" + code + ".webp", import.meta.url).href,
}));

function renderSweetGifts() {
  return `
    <section class="card koverna-gifts" aria-labelledby="sweet-gifts-title">
      <h2 id="sweet-gifts-title">Сладкие подарки</h2>
      <div class="kovbox-shop-grid">
        ${sweetGifts.map(({code,name,price,image}) => `
          <button type="button" class="koverna-gift koverna-open-card" data-sweet-gift="${code}">
            <img src="${image}" width="720" height="720" loading="lazy" decoding="async" alt="">
            <strong>${name}</strong>
            <span class="kovbox-shop-price">${priceLabel(price,"kovbucks")}</span>
          </button>`).join("")}
      </div>
    </section>`;
}

function openSweetGift(gift, opener) {
  const name = gift.name + " подарок";
  const modal = window.kov.showModal(`
    <button class="close" type="button" aria-label="Закрыть карточку" onclick="closeModal()">×</button>
    <div class="item-actions-head">
      <div class="kovbox-preview sweet-gift-preview" data-gift="${gift.code}">
        <div class="kovbox-view" role="group" aria-label="Повернуть подарок">
          <img src="${gift.image}" alt="" draggable="false">
        </div>
      </div>
      <h2>${name}</h2>
      <div class="koverna-detail-price" aria-label="${number.format(gift.price)} ковбаксов">
        ${priceLabel(gift.price,"kovbucks")}
      </div>
    </div>`, {opener, preserveScroll:true, label:name});
  modal.classList.add("inventory-item-dialog","koverna-product-dialog","sweet-gift-dialog");
  mountSweetGiftView(modal.querySelector(".sweet-gift-preview .kovbox-view"), {
    code:gift.code, reduceMotion:getSettings().reduceMotion,
  });
}

function renderMarketFilters(root) {
  const categories = [...new Set(state.marketListings.map(lot => lot.item.category).filter(Boolean))];
  categories.sort((a, b) => a.localeCompare(b, "ru"));
  if (state.category !== "all" && !categories.includes(state.category)) state.category = "all";
  root.querySelector("#category-filters").innerHTML = categories.length ? `
    <div class="chips-row koverna-category-filter" aria-label="Категории лотов">
      <button class="pill ${state.category === "all" ? "active" : ""}" data-category="all">Все</button>
      ${categories.map(category => `<button class="pill ${state.category === category ? "active" : ""}" data-category="${escapeHtml(category)}">${escapeHtml(category)}</button>`).join("")}
    </div>` : "";
}

function paintMarket(root) {
  const content = root.querySelector("#content");
  const listings = state.marketListings.filter(listing => state.category === "all" || listing.item.category === state.category);
  content.innerHTML = listings.length
    ? `<div class="product-grid">${listings.map(listing => shopCard(listing, {listing:true})).join("")}</div>`
    : '<div class="empty">На рынке пока нет лотов</div>';
}

function paintMode(root) {
  const onMarket = state.mode === "market";
  root.querySelectorAll("#mode-toggle button").forEach(button => {
    const active = button.dataset.mode === state.mode;
    button.classList.toggle("active", active);
    button.setAttribute("aria-pressed", String(active));
  });
  root.querySelector("#kovbox-showcase").hidden = onMarket;
  for (const selector of ["#category-filters", "#market-tools", "#content"]) {
    root.querySelector(selector).hidden = !onMarket;
  }
  return onMarket ? renderMarket(root) : renderBoxes(root);
}

export async function renderKoverna(root) {
  root.innerHTML = `
    <div class="card koverna-mode-card">
      <div class="toggle" id="mode-toggle">
        <button type="button" data-mode="shop">Ковбоксы</button>
        <button type="button" data-mode="market">Рынок</button>
      </div>
    </div>
    <div id="kovbox-showcase">
      ${renderKovboxShowcase(state.shopProducts || peekCached("/api/shop/products") || [])}
      ${renderSweetGifts()}
    </div>
    <div id="category-filters"></div>
    <div id="market-tools"></div>
    <div id="content"></div>
  `;

  if (root._kovernaClickHandler) root.removeEventListener("click", root._kovernaClickHandler);
  root._kovernaClickHandler = event => {
    const modeButton = event.target.closest("#mode-toggle [data-mode]");
    if (modeButton && state.mode !== modeButton.dataset.mode) {
      state.mode = modeButton.dataset.mode;
      state.category = "all";
      void paintMode(root);
      return;
    }
    if (state.mode === "shop") {
      const giftButton = event.target.closest("[data-sweet-gift]");
      if (giftButton) {
        const gift = sweetGifts.find(row => row.code === giftButton.dataset.sweetGift);
        if (gift) openSweetGift(gift, giftButton);
        return;
      }
      const button = event.target.closest("[data-shop-card]");
      const box = KOVBOX_SHOWCASE.find(item => item.code === button?.dataset.shopCard);
      if (box) {
        const product = state.shopProducts?.find(row => row.item.code === box.code);
        openProductPreview(product || {item:box, id:null, stock:0}, button, root);
      }
      return;
    }
    const categoryButton = event.target.closest("[data-category]");
    if (categoryButton) {
      state.category = categoryButton.dataset.category;
      renderMarketFilters(root);
      paintMarket(root);
      return;
    }
    const button = event.target.closest("[data-listing-card]");
    const listing = state.marketListings.find(row => row.id === Number(button?.dataset.listingCard));
    if (listing) openProductPreview(listing, button, root, true);
  };
  root.addEventListener("click", root._kovernaClickHandler);
  await paintMode(root);
}

const oddsFormat = new Intl.NumberFormat("ru", {style: "percent", maximumFractionDigits: 4});
const starLabels = ["1 звезда", "2 звезды", "3 звезды", "4 звезды"];

function starOddsMarkup(odds) {
  return `
    <section class="koverna-star-odds" aria-label="Шансы выпадения звёзд" hidden>
      <h2 tabindex="-1">Шансы выпадения</h2>
      <ul>${odds.map((chance, index) => `
        <li>
          <span class="koverna-odds-stars" role="img" aria-label="${starLabels[index]}">
            <span aria-hidden="true">${"★".repeat(index + 1)}<i>${"★".repeat(3 - index)}</i></span>
          </span>
          <strong>${oddsFormat.format(chance / 100)}</strong>
        </li>`).join("")}</ul>
    </section>`;
}

function openProductPreview(product, opener, root, market=false) {
  const {item,price,currency}=product;
  const active=Number.isInteger(product.id);
  const purchasable=active&&(market||product.stock!==0);
  const odds = !market && product.star_odds;
  const hasOdds = Array.isArray(odds) && odds.length === 4;
  const modal=window.kov.showModal(`
    <button class="close" type="button" aria-label="Закрыть карточку" onclick="closeModal()">×</button>
    ${hasOdds ? '<button class="close koverna-odds-button" type="button" aria-label="Шансы выпадения звёзд" aria-pressed="false">?</button>' : ""}
    ${hasOdds ? '<div class="koverna-odds-content">' : ""}
    <div class="item-actions-head">
      ${itemPreviewMarkup(item)}
      <h2>${escapeHtml(item.name)}</h2>
      <div class="koverna-detail-price">${priceLabel(price,currency)}</div>
      ${market?`<div class="item-meta">${escapeHtml(product.seller_name)}${product.target_user_id?" · Только тебе":""} · ×${product.quantity}</div>`:""}
      ${active&&!purchasable?'<div class="item-meta">Нет в наличии</div>':""}
    </div>
    ${hasOdds ? starOddsMarkup(odds) + '</div>' : ""}
    ${(purchasable || hasOdds) ? '<button type="button" class="btn koverna-buy-detail">Купить</button>' : ""}
  `,{opener,label:item.name,preserveScroll:true});
  modal.classList.add("inventory-item-dialog","koverna-product-dialog");
  modal.classList.toggle("koverna-has-odds", hasOdds);
  if (hasOdds) modal.dataset.kovboxPool = item.lootbox_pool_code;
  loadItemPreview(modal,item,getSettings().reduceMotion);
  const button=modal.querySelector(".koverna-buy-detail");
  let viewingOdds = false;
  if (hasOdds) {
    const question = modal.querySelector(".koverna-odds-button");
    const stats = modal.querySelector(".koverna-star-odds");
    const details = modal.querySelector(".item-actions-head");
    function toggleOdds(open) {
      viewingOdds = open;
      details.inert = open;
      stats.hidden = !open;
      modal.classList.toggle("koverna-showing-odds", open);
      question.setAttribute("aria-pressed", String(open));
      button.textContent = open ? "Закрыть" : "Купить";
      button.disabled = !open && !purchasable;
      button.classList.toggle("koverna-buy-placeholder", !open && !purchasable);
    }
    toggleOdds(false);
    question.addEventListener("click", () => {
      if (purchasable && button.disabled) return;
      toggleOdds(!viewingOdds);
      if (viewingOdds) stats.querySelector("h2").focus({preventScroll:true});
    });
    button.addEventListener("click", event => {
      if (!viewingOdds) return;
      event.stopImmediatePropagation();
      toggleOdds(false);
      question.focus({preventScroll:true});
    });
  }
  button?.addEventListener("click",async()=>{
    if(button.disabled || !purchasable)return;
    button.disabled=true;
    try{
      const response=await post(market?"/api/market/buy":"/api/shop/buy",
        market?{listing_id:product.id}:{product_id:product.id});
      if(!market)playUISound("win");
      window.kov.toast("Куплено! Предмет в инвентаре");
      if(response?.balance!=null&&window.kov?.me){
        window.kov.me.balance=response.balance;
        window.kov.emit?.("balance:update",{balance:response.balance});
      }
      if(modal.isConnected)window.closeModal();
      if(market)await renderMarket(root,true);
      else await renderBoxes(root);
    }catch(error){
      button.disabled=false;
      window.kov.toast(error.message);
    }
  });
}

async function renderBoxes(root) {
  const showcase = root.querySelector("#kovbox-showcase");
  if (state.mode !== "shop" || !showcase) return;
  const requestVersion = (shopLoadVersions.get(root) || 0) + 1;
  shopLoadVersions.set(root, requestVersion);
  const isCurrent = () => state.mode === "shop" && shopLoadVersions.get(root) === requestVersion &&
    root.querySelector("#kovbox-showcase") === showcase;
  try {
    const products = await get("/api/shop/products", { force: true });
    if (!isCurrent()) return;
    state.shopProducts = products;
    const prices = new Map(products.map(product => [product.item.code, product]));
    for (const card of showcase.querySelectorAll("[data-shop-card]")) {
      const row = prices.get(card.dataset.shopCard);
      const label = card.querySelector(".kovbox-shop-price");
      const next = priceLabel(row?.price, row?.currency);
      if (label.innerHTML !== next) label.innerHTML = next;
    }
  } catch (error) {
    if (isCurrent() && !state.shopProducts) window.kov.toast(error.message);
  }
}

async function renderMarket(root, background) {
  if (state.mode !== "market") return;
  const requestVersion = (marketLoadVersions.get(root) || 0) + 1;
  marketLoadVersions.set(root, requestVersion);
  const tools = root.querySelector("#market-tools");
  if (!tools) return;
  tools.innerHTML = `
    <div class="market-tools">
      <button class="btn btn-outline" id="sell-btn">＋ Продать</button>
      <button class="btn btn-secondary" id="my-listings-btn">Мои лоты</button>
    </div>
  `;
  tools.querySelector("#sell-btn").addEventListener("click", () => openSellDialog(root));
  tools.querySelector("#my-listings-btn").addEventListener("click", () => openMyListings(root));

  const content = root.querySelector("#content");
  if (content && !background) content.innerHTML = `<div class="empty">Загрузка…</div>`;
  let listings;
  try {
    listings = await get("/api/market/listings");
  } catch (e) {
    if (state.mode === "market" && content && marketLoadVersions.get(root) === requestVersion && root.querySelector("#content") === content) content.innerHTML = `<div class="empty">Ошибка загрузки: ${escapeHtml(e.message)}</div>`;
    return;
  }
  if (state.mode !== "market" || marketLoadVersions.get(root) !== requestVersion || root.querySelector("#content") !== content) return;
  state.marketListings = listings;
  renderMarketFilters(root);
  paintMarket(root);
}

async function openSellDialog(root) {
  let inv;
  try {
    inv = await get("/api/market/inventory");
  } catch (e) {
    window.kov.toast(e.message);
    return;
  }
  inv = inv.filter((row) => row.item.can_gift);
  if (!inv.length) {
    window.kov.toast("Инвентарь пуст — нечего продавать");
    return;
  }
  const modal = window.kov.showModal(`
    <button class="close" onclick="closeModal()">×</button>
    <h2>Выставить на продажу</h2>
    <label class="field-label">Предмет</label>
    <select class="input" id="item">${inv
      .map((r) => `<option value="${r.item.id}" data-max="${r.quantity}">${escapeHtml(r.item.name)} (есть ${r.quantity})</option>`)
      .join("")}</select>
    <label class="field-label">Количество</label>
    <input class="input" id="qty" type="number" min="1" value="1" />
    <label class="field-label">Цена за лот</label>
    <input class="input" id="price" type="number" min="1" />
    <button class="btn" id="list-btn" style="margin-top:14px">Выставить</button>
  `);
  modal.querySelector("#list-btn").addEventListener("click", async (event) => {
    const button = event.currentTarget;
    if (button.disabled) return;
    const item_id = Number(modal.querySelector("#item").value);
    const quantity = Number(modal.querySelector("#qty").value);
    const price = Number(modal.querySelector("#price").value);
    if (!item_id || !quantity || !price) return window.kov.toast("Заполни поля");
    button.disabled = true;
    button.textContent = "Выставляем…";
    try {
      await post("/api/market/list", { item_id, quantity, price });
      window.kov.toast("Выставлено!");
      window.closeModal();
      await renderMarket(root, true);
    } catch (e) {
      button.disabled = false;
      button.textContent = "Выставить";
      window.kov.toast(e.message);
    }
  });
}

async function openMyListings(root) {
  let mine;
  try {
    mine = await get("/api/market/my");
  } catch (e) {
    window.kov.toast(e.message);
    return;
  }
  const modal = window.kov.showModal(`
    <button class="close" onclick="closeModal()">×</button>
    <h2>Мои лоты</h2>
    <p style="color:var(--text-soft); font-size:13px; margin: 2px 0 12px">Ваши товары на рынке</p>
    ${
      mine.length === 0
        ? `<div class="empty">Ничего не выставлено</div>`
        : `<div style="display:flex; flex-direction:column; gap:8px">${mine
            .map(
              (l) => `
              <div class="listing-row">
                ${productImg(l.item, "md")}
                <div class="meta">
                  <div class="name">${escapeHtml(l.item.name)}</div>
                  <div class="author">×${l.quantity}</div>
                </div>
                <div class="price">${iconHtml("/static/releases/winter-2026-r3/media/coin.png", "sm", "")} ${l.price}</div>
                <button class="btn btn-sm btn-outline" data-unlist="${l.id}">Снять</button>
              </div>`,
            )
            .join("")}</div>`
    }
  `);
  modal.querySelectorAll("[data-unlist]").forEach((b) =>
    b.addEventListener("click", async () => {
      if (b.disabled) return;
      b.disabled = true;
      const oldText = b.textContent;
      b.textContent = "Снимаем…";
      try {
        await post(`/api/market/unlist/${b.dataset.unlist}`);
        window.kov.toast("Снято с продажи");
        window.closeModal();
        await renderMarket(root, true);
      } catch (e) {
        b.disabled = false;
        b.textContent = oldText;
        window.kov.toast(e.message);
      }
    }),
  );
}
