import { icon } from "../ui.js";
import { get, post, iconHtml, productImg } from "../api.js";
import { kovboxPoster } from "../games/kovbox-models.js";

import { getSettings, playUISound } from "./settings.js";
import { itemPreviewMarkup, loadItemPreview, packCatalogue } from "./product-models.js";
const escapeHtml = (s = "") =>
  s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

let state = {
  mode: "shop", // shop | market
  category: "all",
  categories: [],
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
const showcaseCodes = new Set(KOVBOX_SHOWCASE.map(({code})=>code));
const number = new Intl.NumberFormat("ru");

function completeShop(products) {
  const known = new Map(products.map(p=>[p.item.code,p]));
  for(const sample of packCatalogue()) {
    if(!known.has(sample.item.code))known.set(sample.item.code,sample);
  }
  return known;
}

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

function availableCategories() {
  return (state.categories || []).filter(
    (category) => !["Ковбоксы", "Фрагменты"].includes(category.name),
  );
}

function renderCategoryFilters(root) {
  const mount = root.querySelector("#category-filters");
  if (!mount) return;
  const categories = availableCategories();
  if (state.category !== "all" && !categories.some((category) => category.name === state.category)) {
    state.category = "all";
  }
  mount.innerHTML = `
    <div class="chips-row koverna-category-filter" aria-label="Категории предметов">
      <button class="pill ${state.category === "all" ? "active" : ""}" data-category="all">Все</button>
      ${categories.map((category) => `<button class="pill ${state.category === category.name ? "active" : ""}" data-category="${escapeHtml(category.name)}">${escapeHtml(category.name)}</button>`).join("")}
    </div>`;
}

function paintShop(root) {
  const content = root.querySelector("#content");
  if (!content) return;
  const products = [...completeShop(state.shopProducts || []).values()]
    .filter(product=>!showcaseCodes.has(product.item.code))
    .filter(product=>state.category==="all"||product.item.category===state.category);
  content.innerHTML = products.length
    ? `<div class="product-grid shop-other-products">${products.map(product=>shopCard(product)).join("")}</div>`
    : '<div class="empty">В этой категории пока нет товаров</div>';
}

function paintMarket(root) {
  const content = root.querySelector("#content");
  if (!content) return;
  const listings = state.marketListings.filter(listing=>state.category==="all"||listing.item.category===state.category);
  content.innerHTML = listings.length
    ? `<div class="product-grid">${listings.map(listing=>shopCard(listing,{listing:true})).join("")}</div>`
    : `<div class="empty">${state.marketListings.length ? "В этой категории пока нет объявлений" : "На рынке пока ничего — выставь товар, чтобы начать!"}</div>`;
}

export async function renderKoverna(root) {
  root.innerHTML = `
    <div class="card koverna-mode-card">
      <div class="toggle" id="mode-toggle">
        <button type="button" data-mode="shop" aria-pressed="${state.mode === "shop"}" class="${state.mode === "shop" ? "active" : ""}">Магазин</button>
        <button type="button" data-mode="market" aria-pressed="${state.mode === "market"}" class="${state.mode === "market" ? "active" : ""}">Рынок</button>
      </div>
    </div>

    <div id="category-filters"></div>
    <div id="kovbox-showcase" ${state.mode === "market" || state.category !== "all" ? "hidden" : ""}></div>
    <div id="market-tools"></div>
    <div id="content"></div>
  `;

  if (root._kovernaClickHandler) root.removeEventListener("click", root._kovernaClickHandler);
  root._kovernaClickHandler = async (event) => {
    const modeButton = event.target.closest("[data-mode]");
    if (modeButton) {
      if (state.mode === modeButton.dataset.mode) return;
      state.mode = modeButton.dataset.mode;
      state.category = "all";
      root.querySelectorAll("#mode-toggle button").forEach((button) => {
        const active = button.dataset.mode === state.mode;
        button.classList.toggle("active", active);
        button.setAttribute("aria-pressed", String(active));
      });
      const showcase = root.querySelector("#kovbox-showcase");
      showcase.hidden = state.mode === "market";
      renderCategoryFilters(root);
      if (state.mode === "shop") await renderShop(root, false);
      else await renderMarket(root, false);
      return;
    }
    const categoryButton = event.target.closest("[data-category]");
    if (categoryButton) {
      state.category = categoryButton.dataset.category;
      root.querySelector("#kovbox-showcase").hidden = state.mode !== "shop" || state.category !== "all";
      renderCategoryFilters(root);
      if (state.mode === "shop") {
        if (state.shopProducts) paintShop(root);
      } else paintMarket(root);
      return;
    }
    const shopButton = event.target.closest("[data-shop-card]");
    if (shopButton) {
      const code=shopButton.dataset.shopCard;
      const box=KOVBOX_SHOWCASE.find(item=>item.code===code);
      const product=completeShop(state.shopProducts||[]).get(code);
      if(product||box)openProductPreview(product||{item:box,id:null,stock:0},shopButton,root);
      return;
    }
    const restockButton = event.target.closest("[data-restock-request]");
    if (restockButton && !restockButton.disabled) {
      openRestockRequestDialog(root);
      return;
    }
    const listingButton = event.target.closest("[data-listing-card]");
    if(listingButton){
      const listing=state.marketListings.find(row=>row.id===Number(listingButton.dataset.listingCard));
      if(listing)openProductPreview(listing,listingButton,root,true);
    }
  };
  root.addEventListener("click", root._kovernaClickHandler);

  try {
    state.categories = await get("/api/shop/categories");
    renderCategoryFilters(root);
  } catch (_) {
    // Product cards remain usable while the optional category list recovers.
  }

  if (state.mode === "shop") {
    await renderShop(root, true);
  } else {
    await renderMarket(root);
  }
}

function openProductPreview(product, opener, root, market=false) {
  const {item,price,currency}=product;
  const active=Number.isInteger(product.id);
  const purchasable=active&&(market||product.stock!==0);
  const modal=window.kov.showModal(`
    <button class="close" type="button" aria-label="Закрыть" onclick="closeModal()">×</button>
    <div class="item-actions-head">
      ${itemPreviewMarkup(item)}
      <h2>${escapeHtml(item.name)}</h2>
      <div class="koverna-detail-price">${priceLabel(price,currency)}</div>
      ${market?`<div class="item-meta">${escapeHtml(product.seller_name)}${product.target_user_id?" · Только тебе":""} · ×${product.quantity}</div>`:""}
      ${active&&!purchasable?'<div class="item-meta">Нет в наличии</div>':""}
    </div>
    ${purchasable?'<button type="button" class="btn koverna-buy-detail">Купить</button>':""}
  `,{opener,label:item.name,preserveScroll:true});
  modal.classList.add("inventory-item-dialog","koverna-product-dialog");
  loadItemPreview(modal,item,getSettings().reduceMotion);
  const button=modal.querySelector(".koverna-buy-detail");
  button?.addEventListener("click",async()=>{
    if(button.disabled)return;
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
      else await renderShop(root,true);
    }catch(error){
      button.disabled=false;
      window.kov.toast(error.message);
    }
  });
}

function paintShopTools(tools) {
  if (tools.querySelector("[data-restock-request]")) return;
  tools.innerHTML = `<div class="market-tools">
    <button class="btn btn-outline" data-restock-request>Заявка на пополнение</button>
  </div>`;
  const button = tools.querySelector("[data-restock-request]");
  get("/api/shop/restock-request/status", { force: true }).then((status) => {
    if (!button.isConnected || status.can_submit) return;
    button.disabled = true;
    button.textContent = "Заявка отправлена";
  }).catch(() => {});
}

async function renderShop(root, background) {
  if (state.mode !== "shop") return;
  const tools = root.querySelector("#market-tools");
  const content = root.querySelector("#content");
  const showcase = root.querySelector("#kovbox-showcase");
  if (!tools || !content || !showcase) return;
  const requestVersion = (shopLoadVersions.get(root) || 0) + 1;
  shopLoadVersions.set(root, requestVersion);
  const isCurrent = () => state.mode === "shop" && shopLoadVersions.get(root) === requestVersion &&
    root.querySelector("#content") === content;

  if (!background || !showcase.hasChildNodes()) {
    tools.replaceChildren();
    if (state.shopProducts) {
      showcase.innerHTML = renderKovboxShowcase(state.shopProducts);
      paintShop(root);
      paintShopTools(tools);
    } else {
      showcase.innerHTML = renderKovboxShowcase();
      content.innerHTML = '<div class="empty">Загрузка…</div>';
    }
  }

  let products;
  try {
    products = await get("/api/shop/products", { force: true });
  } catch (error) {
    if (isCurrent() && !state.shopProducts) {
      content.innerHTML = `<div class="empty">Ошибка загрузки: ${escapeHtml(error.message)}</div>`;
    }
    return;
  }
  if (!isCurrent()) return;
  state.shopProducts = products;
  showcase.innerHTML = renderKovboxShowcase(products);
  renderCategoryFilters(root);
  paintShop(root);
  paintShopTools(tools);
}

function openRestockRequestDialog(root) {
  const modal = window.kov.showModal(`
    <button class="close" onclick="closeModal()">×</button>
    <h2>Заявка на пополнение</h2>
    <label class="field-label" for="restock-request-text">Какой товар добавить?</label>
    <input class="input" id="restock-request-text" maxlength="30" autocomplete="off" placeholder="Название товара">
    <button class="btn" id="restock-request-submit" style="margin-top:14px">Отправить</button>
  `);
  const input = modal.querySelector("#restock-request-text");
  const button = modal.querySelector("#restock-request-submit");
  input.focus();
  button.addEventListener("click", async () => {
    const text = input.value.trim();
    if (!text) return window.kov.toast("Введите название товара");
    button.disabled = true;
    button.textContent = "Отправляем…";
    try {
      await post("/api/shop/restock-request", { text });
      window.closeModal();
      window.kov.toast("Заявка отправлена");
      await renderShop(root, true);
    } catch (error) {
      button.disabled = false;
      button.textContent = "Отправить";
      window.kov.toast(error.message);
    }
  });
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
      <button class="btn btn-secondary" id="my-listings-btn">Мои объявления</button>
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
  renderCategoryFilters(root);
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
    <h2>Мои объявления</h2>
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
