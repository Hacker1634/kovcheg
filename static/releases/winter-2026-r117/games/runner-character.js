import * as T from "./kovzone-renderer/three.module.min.js";

export function createCourierRider(box, materials) {
  const rider = new T.Group();
  box(rider,.58,.64,.34,materials.coat,0,.83,0);
  box(rider,.58,.12,.39,materials.red,0,1.14,0);
  const scarf = box(rider,.21,.08,.47,materials.red,.2,1.11,.36);
  scarf.rotation.x = -.3;
  box(rider,.46,.43,.43,materials.skin,0,1.39,-.02);
  box(rider,.47,.12,.45,materials.hair,0,1.54,.01);
  box(rider,.48,.21,.13,materials.hair,0,1.43,.17);
  box(rider,.53,.16,.50,materials.red,0,1.66,0);
  box(rider,.55,.09,.52,materials.white,0,1.59,0);
  for (const x of [-.17,.17]) {
    box(rider,.19,.19,.57,materials.coat,x,.5,-.28);
    box(rider,.19,.17,.27,materials.hair,x,.45,-.57);
  }
  const arms = [-.36,.36].map(x => {
    const arm = box(rider,.16,.43,.16,materials.coat,x,.91,-.14);
    arm.rotation.x = .58;
    box(rider,.16,.14,.16,materials.red,x,.69,-.27);
    return arm;
  });
  return {rider, scarf, arms};
}
