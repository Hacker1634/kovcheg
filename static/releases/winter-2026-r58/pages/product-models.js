const FRONT = new URL("../media/products/zerfer-duo-front.jpeg", import.meta.url).href;

export function hasProductModel(item) {
  return item?.code === "zerfer_marshmallow_duo";
}

export function productModelMarkup() {
  return [
    '<div class="pack-preview" role="group" aria-label="Вращение 3D-упаковки Zerfer">',
    '<img src="' + FRONT + '" alt="Упаковка Zerfer Duo, клубника и ваниль" draggable="false">',
    '</div>',
  ].join("");
}

export function loadProductModel(modal, reduceMotion) {
  const host=modal.querySelector(".pack-preview");
  if(!host)return;
  import("../games/zerfer-view.js").then(({mountZerferView})=>{
    mountZerferView(host,{reduceMotion});
  }).catch(error=>console.warn("3D-упаковка Zerfer недоступна",error));
}
