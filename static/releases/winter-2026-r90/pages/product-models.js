import { productImg } from "../api.js";
import { kovboxModelName } from "../games/kovbox-models.js";
import { mountBetaTokenView, mountKovboxView, mountSweetGiftView } from "../games/kovbox-view.js";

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
  peanut_cheese: {
    file:"peanut_cheese.jpeg", source:"/static/img/items/catalog/peanut_cheese.jpeg",
    pixels:886,width:1.9,height:2.43,depth:.57,color:"#e2a62d",form:"upright",
    print:[[84, 179, 701], [116, 190, 706], [148, 180, 706], [180, 192, 706], [212, 190, 705], [244, 198, 695], [276, 195, 673], [564, 208, 682], [596, 208, 682], [628, 209, 684], [660, 209, 686], [692, 203, 691], [724, 200, 695], [756, 190, 696], [788, 255, 673], [820, 179, 596]],
  },
  peanut_crayfish_dill: {
    file:"peanut_crayfish_dill.jpeg", source:"/static/img/items/catalog/peanut_crayfish_dill.jpeg",
    pixels:886,width:1.9,height:2.43,depth:.57,color:"#40863e",form:"upright",
    print:[[52, 142, 743], [84, 146, 744], [116, 158, 736], [148, 165, 738], [180, 159, 707], [212, 168, 714], [244, 175, 709], [276, 189, 697], [308, 191, 704], [340, 187, 702], [372, 188, 700], [404, 189, 699], [436, 190, 697], [468, 191, 699], [500, 190, 701], [532, 185, 702], [564, 186, 703], [596, 186, 701], [628, 189, 695], [660, 183, 693], [692, 187, 709], [724, 181, 718], [756, 313, 729], [788, 319, 739], [820, 159, 744]],
  },
  peanut_sourcream_onion: {
    file:"peanut_sourcream_onion.jpeg", source:"/static/img/items/catalog/peanut_sourcream_onion.jpeg",
    pixels:886,width:1.9,height:2.43,depth:.57,color:"#5691b2",form:"upright",
    print:[[84, 148, 731], [116, 148, 731], [148, 167, 728], [180, 151, 651], [212, 156, 658], [244, 161, 641], [276, 168, 710], [308, 175, 704], [340, 182, 701], [372, 185, 699], [404, 181, 696], [436, 180, 695], [468, 179, 694], [500, 178, 694], [532, 177, 699], [564, 177, 701], [596, 177, 703], [628, 190, 705], [660, 179, 698], [692, 186, 699], [724, 206, 677], [756, 188, 600], [788, 217, 602]],
  },
  peanut_flavour_mix: {
    file:"peanut_flavour_mix.jpeg", source:"/static/img/items/catalog/peanut_flavour_mix.jpeg",
    pixels:886,width:1.9,height:2.43,depth:.57,color:"#8d3f52",form:"upright",
    print:[[84, 153, 742], [116, 171, 734], [148, 149, 695], [180, 163, 726], [212, 169, 722], [244, 176, 699], [276, 189, 694], [308, 194, 688], [340, 188, 700], [372, 190, 697], [404, 190, 696], [436, 192, 694], [500, 199, 698], [532, 187, 701], [564, 193, 702], [596, 190, 702], [628, 206, 703], [660, 193, 703], [692, 204, 707], [724, 174, 715], [756, 335, 709], [788, 326, 701], [820, 146, 743]],
  },
};
for (const entry of Object.values(models)) {
  if (!entry.source) entry.source = new URL("../media/products/" + entry.file, import.meta.url).pathname;
}

export function productModel(item) {
  const code = item?.code?.replace(/^sweet_prize_/, "");
  const aliases = {marshmellou_duo_klubnika_vanil_z:"zerfer_marshmallow_duo",marmelad_zhevatelnyy_begemoty_ba:"babyfox_hippos"};
  const model = aliases[code] || code;
  return Object.prototype.hasOwnProperty.call(models,model) ? models[model] : null;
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

function loadProductModel(modal, item, reduceMotion, springBack = false) {
  const model=productModel(item);
  const host=modal.querySelector(".pack-preview");
  if(!host||!model)return;
  import("../games/product-pack-view.js").then(({mountPackageView})=>{
    mountPackageView(host,model,{reduceMotion,springBack});
  }).catch(error=>console.warn("3D-упаковка недоступна",error));
}


const giftVariants = new Set(["classic", "chocolate", "snacks", "large"]);

export function sweetGiftVariant(poolCode) {
  const variant = poolCode?.replace(/^sweet-gift-/, "");
  return poolCode?.startsWith("sweet-gift-") && giftVariants.has(variant) ? variant : null;
}

export function sweetFragmentVariant(itemCode) {
  const variant = itemCode?.replace(/^sweet_fragment_/, "");
  return itemCode?.startsWith("sweet_fragment_") && giftVariants.has(variant) ? variant : null;
}

export function sweetGiftPoster(variant) {
  return new URL("../media/sweet-gifts/" + variant + ".webp", import.meta.url).href;
}

export function itemPreviewMarkup(item) {
  if (item.code === "beta_token") {
    const poster = new URL("../media/kovboxes/beta-token-still.webp", import.meta.url).href;
    return `<div class="kovbox-preview beta-token-preview">
      <div class="kovbox-view" role="group" aria-label="Повернуть жетон">
        <img src="${poster}" alt="" draggable="false">
      </div>
    </div>`;
  }
  const fragment = sweetFragmentVariant(item.code);
  const gift = fragment || sweetGiftVariant(item.lootbox_pool_code);
  if (gift) {
    return `<div class="kovbox-preview sweet-gift-preview" data-gift="${gift}">
      <div class="kovbox-view" role="group" aria-label="${fragment ? "Повернуть фрагмент" : "Повернуть подарок"}">
        <img src="${sweetGiftPoster(fragment ? "fragment-" + gift : gift)}" alt="" draggable="false">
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
  if (item.code === "beta_token") return mountBetaTokenView(modal.querySelector(".kovbox-view"), reduceMotion);
  const fragment = sweetFragmentVariant(item.code);
  const gift = fragment || sweetGiftVariant(item.lootbox_pool_code);
  if (gift) {
    return mountSweetGiftView(modal.querySelector(".sweet-gift-preview .kovbox-view"), {
      code: gift, fragment: Boolean(fragment), reduceMotion,
    });
  }
  const model = kovboxModelName(item.lootbox_pool_code);
  if (model) {
    modal.querySelector(".kovbox-preview").dataset.model = model;
    return mountKovboxView(modal.querySelector(".kovbox-view"), {
      code:item.lootbox_pool_code, interactive:true, freeRotation:true, returnToPose:true, reduceMotion,
    });
  }
  loadProductModel(modal, item, reduceMotion, modal.classList.contains("inventory-item-dialog"));
  return null;
}
