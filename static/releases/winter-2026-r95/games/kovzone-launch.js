import * as T from "./kovzone-renderer/three.module.min.js";
import {mergeGeometries} from "./kovzone-renderer/utils/BufferGeometryUtils.js";

function surface(color,roughness=.72,metalness=0) {
  return new T.MeshStandardMaterial({color,roughness,metalness});
}

function solid(group,material,geometry,x,y,z,ry=0,rz=0) {
  const mesh=new T.Mesh(geometry,material);
  mesh.position.set(x,y,z);mesh.rotation.set(0,ry,rz);
  group.add(mesh);
  return mesh;
}

function block(group,material,w,h,d,x,y,z,ry=0,rz=0) {
  return solid(group,material,new T.BoxGeometry(w,h,d),x,y,z,ry,rz);
}

function bake(group) {
  const materials=new Map();
  for(const mesh of [...group.children]) {
    if(!mesh.isMesh)continue;
    mesh.updateMatrix();
    const pieces=materials.get(mesh.material)||[];
    pieces.push(mesh.geometry.applyMatrix4(mesh.matrix));
    materials.set(mesh.material,pieces);
    mesh.removeFromParent();
  }
  for(const [material,pieces] of materials) {
    const mesh=new T.Mesh(mergeGeometries(pieces),material);
    mesh.castShadow=mesh.receiveShadow=true;group.add(mesh);
    for(const geometry of pieces)geometry.dispose();
  }
}

export function launchBoat(woodMaps) {
  const root=new T.Group(),bob=new T.Group(),hull=new T.Group();
  root.add(bob);bob.add(hull);
  const oak=surface("#a66e3d"),oakLight=surface("#c99961"),board=surface("#86532c");
  for(const m of [oak,oakLight,board]) {
    m.map=woodMaps.map;m.normalMap=woodMaps.normalMap;m.normalScale.setScalar(.48);
  }
  const paint=surface("#23565e",.46,.16),edge=surface("#17373b",.37,.26);
  const metal=surface("#5f6b77",.4,.61),steel=surface("#c5c8ce",.26,.71);
  const warm=surface("#b8793d",.42,.38),dark=surface("#262c31",.86,.11);
  const lamp=new T.MeshStandardMaterial({color:"#f8f5ff",emissive:"#a5e4f8",emissiveIntensity:1.25,roughness:.31});
  const red=new T.MeshStandardMaterial({color:"#fecb8b",emissive:"#ed5a19",emissiveIntensity:1.3,roughness:.45});

  // Six timber strakes, raised bow, seat and a darker keel.
  for(let row=0;row<7;row++) {
    block(hull,row%2?oak:oakLight,2.60,.17,.44,0,-.51,row*.44-1.43);
  }
  block(hull,edge,2.27,.19,3.18,0,-.67,-.10);
  block(hull,board,2.64,.64,.23,0,-.18,1.85);
  block(hull,paint,2.79,.23,.19,0,.21,1.90);
  block(hull,oakLight,2.73,.19,.65,0,-.03,-.59);
  block(hull,oak,2.60,.16,.57,0,-.01,1.01);
  block(hull,oak,1.62,.27,1.06,0,-.41,-2.18);
  block(hull,oakLight,.95,.31,.46,0,-.31,-2.80);
  for(const side of [-1,1]) {
    for(let row=0;row<3;row++) {
      const material=row===2?paint:row===1?oak:board;
      block(hull,material,.17,.25,3.71,side*(1.34+row*.078),-.42+row*.215,-.035,0,side*.17);
      block(hull,material,.18,.26,1.83,side*(.99+row*.062),-.38+row*.21,-2.20,side*-.54,side*.13);
    }
    block(hull,edge,.127,.09,3.77,side*1.57,-.13,-.08);
    block(hull,oakLight,.24,.11,3.72,side*1.50,.24,-.08);
    block(hull,oakLight,.24,.11,1.76,side*1.15,.24,-2.17,side*-.54);
    for(const z of [-1.39,-.48,.48,1.38]) {
      block(hull,metal,.062,.106,.075,side*1.60,.111,z);
    }
    block(hull,metal,.44,.18,.21,side*.77,-.11,1.96);
    block(hull,red,.17,.075,.085,side*.87,-.10,2.105);
  }

  // Match the tip of the last stroke to the rear of the seated sheep.
  const frame=new T.Group(),ram=new T.Group();
  frame.position.set(-.68,1.20,3.80);frame.rotation.y=-.322;root.add(frame);frame.add(ram);
  block(frame,metal,1.30,1.22,1.21,0,0,0);
  block(frame,dark,1.34,1.08,.20,0,0,.64);
  block(frame,edge,1.31,.26,1.26,0,-.40,0);
  for(const side of [-1,1]) {
    for(const x of [-.49,.49])block(frame,steel,.17,.17,.078,x,side*.42,.756);
    block(frame,warm,.10,.18,1.25,side*.66,.27,0);
    block(frame,red,.06,.11,.27,side*.724,.27,-.23);
    block(ram,dark,.083,.48,.08,side*.31,0,-.59);
  }
  block(ram,steel,.30,.30,.93,0,0,-.72);
  block(ram,warm,1.03,1.03,.13,0,0,-1.045);
  block(ram,dark,.37,.36,.12,0,0,-1.17);
  block(ram,lamp,.17,.17,1.36,0,0,-1.845);
  block(ram,lamp,.225,.225,.109,0,0,-2.58);
  for(const side of [-1,1]){
    block(frame,edge,.13,.16,1.62,side*.49,-.51,-.69);
    block(frame,metal,.19,.44,.16,side*.49,-.36,-1.45);
  }
  bake(hull);bake(frame);bake(ram);

  const sheep=new T.Group(),head=new T.Group();bob.add(sheep);
  const wool=surface("#deddd0"),cream=surface("#f1eddf"),pale=surface("#e5d8c2"),
    skin=surface("#ccb59d"),snout=surface("#b99189"),hoof=surface("#423737"),
    iris=surface("#202733"),scarf=surface("#476e94",.53),seam=surface("#b3d5dd",.56);
  sheep.position.set(.17,.17,-.40);
  head.position.set(.01,1.49,-1.02);sheep.add(head);
  block(sheep,wool,1.90,1.38,2.12,0,.99,0);
  block(sheep,cream,1.58,.25,1.87,0,1.72,-.03);
  block(sheep,pale,1.62,.32,1.78,0,.27,.01);
  for(const side of [-1,1]) {
    for(const z of [-.64,.57]) {
      block(sheep,skin,.39,.58,.43,side*.57,.16,z);
      block(sheep,hoof,.41,.15,.45,side*.57,-.143,z);
    }
    block(sheep,cream,.16,.87,.79,side*.97,1.11,-.48);
    block(sheep,pale,.14,.79,.68,side*.97,.93,.46);
    for(let row=0;row<4;row++) {
      const x=side*(.989+row%2*.03);
      block(sheep,row%2?cream:wool,.075,.11+row*.027,.22,x,1.43-row*.25,-.58+.36*row);
    }
  }
  block(sheep,scarf,1.75,.22,.53,0,1.04,-.92);
  block(sheep,seam,1.77,.049,.58,0,1.02,-.92);
  block(sheep,scarf,.26,.63,.14,.88,.78,-.87,0,.19);
  block(head,skin,1.23,1.17,1.10,0,.16,-.25);
  block(head,cream,1.27,.40,1.15,0,.67,-.23);
  block(head,wool,.91,.19,.96,-.08,.86,-.25);
  block(head,pale,1.11,.52,.28,0,-.14,-.88);
  block(head,snout,.43,.18,.055,0,-.10,-1.041);
  for(const side of [-1,1]) {
    block(head,pale,.37,.343,.53,side*.76,.32,-.15,0,side*.19);
    block(head,snout,.055,.159,.301,side*.93,.31,-.15,0,side*.19);
    block(head,wool,.267,.224,.093,side*.38,.28,-.827);
    block(head,iris,.124,.13,.016,side*.34,.276,-.882);
    block(head,cream,.045,.052,.025,side*.321,.326,-.89);
    block(head,hoof,.053,.061,.016,side*.113,-.086,-1.075);
  }
  bake(sheep);bake(head);
  return {root,bob,ram,sheep,head};
}

export function animateLaunch({bob,ram,sheep,head},time,still=false) {
  const phase=(time%1.43)/1.43;
  const smooth=n=>n*n*(3-2*n);
  const stroke=still?0:phase<.21?smooth(phase/.21):1-smooth(Math.min(1,(phase-.21)/.55));
  const hop=still?0:Math.sin(Math.min(1,Math.max(0,(phase-.10)/.74))*Math.PI);
  ram.position.z=-.91*stroke;
  bob.position.set(.38*stroke,.23*hop,-.32*stroke);
  bob.rotation.set(.045*hop, -.13*stroke, -.11*stroke);
  sheep.rotation.x=.059*hop;
  head.rotation.set(-.13*hop,still?-.44:-.46+.22*Math.sin(time*2.1),.068*stroke);
}
