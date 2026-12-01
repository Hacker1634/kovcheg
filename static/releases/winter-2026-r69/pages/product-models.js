import { productImg } from "../api.js";
import { kovboxModelName } from "../games/kovbox-models.js";
import { mountKovboxView, mountSweetGiftView } from "../games/kovbox-view.js";

const models = {
  zerfer_marshmallow_duo: {
    name:"Маршмэллоу Zerfer Duo «Клубника и ваниль»", file:"zerfer-duo-front.jpeg",
    pixels:600, width:2.25, height:2.31, depth:.82, color:"#153a90", form:"upright", price:900,
    print:[[8,4,595],[40,6,593],[61,13,588],[86,24,580],[124,31,561],
      [163,39,558],[203,48,554],[245,58,550],[265,65,548],[285,76,546],
      [300,79,544],[318,74,542],[335,69,540],[385,66,534],[410,65,528],
      [432,63,514],[443,64,517],[455,66,529],[468,69,539],[480,63,547],
      [502,44,560],[520,33,569],[551,18,582],[565,11,589],[588,5,595]],
    curvedSeals:true,
    closedSlot:{box:[302.5,45.3,46.7,6],neck:[301.6,38.4,14,9.4],sampleX:152,spread:.30},
  },
  skittles: {
    name:"Skittles Sour",file:"skittles-sour.png",pixels:800,width:3.04,height:1.41,depth:.52,
    color:"#428620",form:"horizontal",price:25,
    print:[[226,13,786],[258,20,778],[321,17,782],[374,10,788],
      [415,16,783],[478,19,780],[542,20,780],[573,12,787]],
  },
  milky_way: {
    name:"Milky Way",file:"milky_way.jpeg",pixels:886,width:3.03,height:.91,depth:.49,
    color:"#255297",form:"horizontal",price:380,
    print:[[330,63,821],[372,62,822],[412,59,825],[453,63,821],[512,60,823],[558,61,823]],
  },
  orbit_white_mint: {
    name:"Orbit White «Нежная мята»",file:"orbit_white_mint.jpeg",pixels:886,width:2.94,height:.96,depth:.32,
    color:"#d8e5ed",form:"carton",price:380,
    print:[[329,60,826],[567,60,826]],
  },
  orion_fresh_pie_passionfruit: {
    name:"Orion Fresh Pie «Маракуйя»",file:"orion_fresh_pie_passionfruit.jpeg",pixels:886,width:2.30,height:2.52,depth:.46,
    color:"#2c4f6f",form:"carton",price:230,
    print:[[55,91,794],[825,91,794]],
  },
  mms_peanut: {
    name:"M&M’s с арахисом",file:"mms_peanut.jpeg",pixels:886,width:2.99,height:1.28,depth:.60,
    color:"#eac32c",form:"horizontal",price:680,
    print:[[282,63,821],[340,61,823],[399,64,821],[460,61,824],[519,61,823],[607,63,822]],
    closedSlot:{box:[768.5,440,11,84],neck:[784,436,11,23],sampleX:809,spread:.12},
  },
  babyfox_hippos: {
    name:"Babyfox «Бегемотики»",file:"babyfox_hippos.jpeg",pixels:886,width:2.17,height:2.54,depth:.63,
    color:"#215c9e",form:"upright",price:530,
    print:[[56,118,767],[126,121,764],[240,131,755],[360,139,746],
      [474,138,746],[588,132,752],[704,124,760],[825,118,765]],
    closedSlot:{box:[444,94,58,5],neck:[445,83,17,11],sampleX:277,spread:.24},
  },
};
for (const entry of Object.values(models)) {
  entry.source = new URL("../media/products/" + entry.file, import.meta.url).pathname;
}

export function productModel(item) {
  return Object.prototype.hasOwnProperty.call(models,item?.code) ? models[item.code] : null;
}

function productModelMarkup(item) {
  const model = productModel(item);
  if (!model) return "";
  return [
    '<div class="pack-preview" role="group" aria-label="Вращение 3D-упаковки">',
    '<img src="' + model.source + '" alt="" draggable="false">',
    '</div>',
  ].join("");
}

function loadProductModel(modal, item, reduceMotion) {
  const model=productModel(item);
  const host=modal.querySelector(".pack-preview");
  if(!host||!model)return;
  import("../games/product-pack-view.js").then(({mountPackageView})=>{
    mountPackageView(host,model,{reduceMotion});
  }).catch(error=>console.warn("3D-упаковка недоступна",error));
}


const giftVariants = new Set(["classic", "chocolate", "snacks", "large"]);

export function sweetGiftVariant(poolCode) {
  const variant = poolCode?.replace(/^sweet-gift-/, "");
  return poolCode?.startsWith("sweet-gift-") && giftVariants.has(variant) ? variant : null;
}

export function sweetGiftPoster(variant) {
  return new URL("../media/sweet-gifts/" + variant + ".webp", import.meta.url).href;
}

export function itemPreviewMarkup(item) {
  const gift = sweetGiftVariant(item.lootbox_pool_code);
  if (gift) {
    return `<div class="kovbox-preview sweet-gift-preview" data-gift="${gift}">
      <div class="kovbox-view" role="group" aria-label="Повернуть подарок">
        <img src="${sweetGiftPoster(gift)}" alt="" draggable="false">
      </div>
    </div>`;
  }
  if (kovboxModelName(item.lootbox_pool_code)) {
    return `<div class="kovbox-preview">
      <div class="kovbox-view" role="group" aria-label="Вращение ковбокса стрелками">
        <div class="kovbox-placeholder">${productImg(item, "xl")}</div>
      </div>
    </div>`;
  }
  return productModelMarkup(item) || productImg(item, "xl");
}

export function loadItemPreview(modal, item, reduceMotion) {
  const gift = sweetGiftVariant(item.lootbox_pool_code);
  if (gift) {
    return mountSweetGiftView(modal.querySelector(".sweet-gift-preview .kovbox-view"), {
      code: gift, reduceMotion,
    });
  }
  const model = kovboxModelName(item.lootbox_pool_code);
  if (model) {
    modal.querySelector(".kovbox-preview").dataset.model = model;
    return mountKovboxView(modal.querySelector(".kovbox-view"), {
      code:item.lootbox_pool_code, interactive:true, reduceMotion,
    });
  }
  loadProductModel(modal, item, reduceMotion);
  return null;
}
