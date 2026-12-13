import * as T from "./kovzone-renderer/three.module.min.js";
import {mergeGeometries} from "./kovzone-renderer/utils/BufferGeometryUtils.js";

const CYCLE = .94 / 1.3;
const EXTEND_TIME = .09 / 1.3;
const RETRACT_AT = .401;
const RETRACT_TIME = .115 / 1.3;
const PISTON_TRAVEL = 1.10;

function surface(color, roughness=.8, metalness=0) {
  return new T.MeshStandardMaterial({color,roughness,metalness});
}

function block(group,material,w,h,d,x,y,z,ry=0,rz=0) {
  const mesh=new T.Mesh(new T.BoxGeometry(w,h,d),material);
  mesh.position.set(x,y,z);
  mesh.rotation.set(0,ry,rz);
  group.add(mesh);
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
    mesh.castShadow=mesh.receiveShadow=true;
    group.add(mesh);
    for(const geometry of pieces)geometry.dispose();
  }
}

function buildHull(hull) {
  const dark=surface("#704525"),oak=surface("#aa6d39"),honey=surface("#d59650");
  const rim=surface("#edba73"),iron=surface("#535969",.55,.28);
  block(hull,dark,2.50,.24,3.55,0,-.55,-.12);
  for(let i=0;i<6;i++)block(hull,i%2?oak:honey,2.42,.12,.58,0,-.39,i*.60-1.64);
  block(hull,oak,2.54,.48,.21,0,-.11,1.66);
  block(hull,honey,2.09,.43,.23,0,-.14,-2.16);
  block(hull,rim,2.67,.10,.28,0,.15,1.67);
  block(hull,rim,2.24,.10,.29,0,.11,-2.18);
  for(const side of [-1,1]) {
    block(hull,oak,.18,.48,3.04,side*1.25,-.13,-.02);
    block(hull,honey,.20,.25,3.10,side*1.29,.01,-.02);
    block(hull,rim,.30,.105,3.20,side*1.31,.155,-.04);
    block(hull,honey,.20,.46,.91,side*1.13,-.12,-1.84,side*.30);
    block(hull,rim,.29,.105,.94,side*1.13,.14,-1.84,side*.30);
    block(hull,dark,.09,.13,2.96,side*1.37,-.31,-.02);
    for(const z of [-1.22,-.41,.4,1.21]) {
      block(hull,oak,.035,.15,.07,side*1.401,.01,z);
    }

    const oar=new T.Group();
    oar.position.set(side*1.30,.16,-.48);
    oar.rotation.set(0,-side*.37,-side*.36);
    hull.add(oar);
    block(oar,iron,.25,.23,.23,0,0,0);
    block(oar,rim,1.72,.085,.105,side*.46,.075,0);
    block(oar,honey,.62,.10,.36,side*1.36,.075,0);
    block(oar,dark,.11,.11,.36,side*1.67,.075,0);
    bake(oar);
  }
  bake(hull);
}

function buildPiston(housing,ram) {
  const shell=surface("#535864",.62,.35),edge=surface("#303743",.69,.29);
  const inset=surface("#737a87",.59,.48),bolt=surface("#d6be97",.38,.54);
  const copper=surface("#bb7c45",.57,.3),shaft=surface("#f1dfae",.53,.24);
  const pad=surface("#6ca36a",.64),padInset=surface("#3d754d",.75);
  block(housing,shell,1.72,1.72,1.56,0,0,0);
  block(housing,edge,1.78,1.78,.22,0,0,.67);
  block(housing,inset,1.30,1.30,.18,0,0,.80);
  block(housing,copper,1.83,1.83,.24,0,0,-.68);
  for(const side of [-1,1]) {
    block(housing,inset,.056,.17,1.01,side*.88,.04,.05);
    block(housing,edge,.077,.15,.86,side*.89,-.29,.07);
    for(const y of [-.69,.69]) {
      block(housing,bolt,.10,.15,.18,side*.90,y,-.68);
      block(housing,bolt,.15,.15,.10,side*.68,y,.91);
    }
  }
  block(ram,shaft,.31,.31,1.47,0,0,.60);
  block(ram,copper,1.52,1.52,.23,0,0,0);
  block(ram,pad,1.25,1.25,.078,0,0,-.14);
  const plunger=surface("#fffaf0",.53);
  block(ram,plunger,.21,.21,.76,0,0,-.51);
  for(const [x,y,w,h] of [[-.35,.30,.32,.20],[.29,.32,.25,.36],[-.18,-.34,.40,.27],[.34,-.24,.21,.23]]) {
    block(ram,padInset,w,h,.03,x,y,-.19);
  }
  bake(housing);
  bake(ram);
}

function buildSheep(sheep,head) {
  const wool=surface("#f2eadc"),shade=surface("#dcd2c2"),highlight=surface("#fff8e9");
  const skin=surface("#c6ae98"),pink=surface("#c88488"),hoof=surface("#514040");
  const pupil=surface("#292e39"),white=surface("#f9f4e4"),cloth=surface("#386e81");
  block(sheep,wool,1.61,1.24,2.24,0,1.09,0);
  block(sheep,shade,1.50,.20,2.13,0,.44,.03);
  block(sheep,highlight,1.04,.15,1.45,-.08,1.77,-.06);
  for(const side of [-1,1]) {
    for(const z of [-.68,.64]) {
      block(sheep,skin,.29,.58,.34,side*.56,.28,z);
      block(sheep,hoof,.31,.15,.36,side*.56,.015,z);
    }
    block(sheep,shade,.035,.26,.56,side*.815,.77,.33);
    block(sheep,highlight,.043,.19,.33,side*.816,1.43,-.45);
  }
  block(sheep,cloth,.52,.24,.14,0,.65,-1.15);
  head.position.set(0,1.44,-1.00);
  sheep.add(head);
  block(head,wool,1.16,1.02,1.04,0,.08,-.24);
  block(head,skin,.91,.70,.11,0,-.055,-.78);
  block(head,highlight,1.20,.28,1.10,0,.52,-.25);
  block(head,pink,.37,.15,.055,0,-.22,-.86);
  block(head,hoof,.26,.048,.052,0,-.37,-.85);
  for(const side of [-1,1]) {
    block(head,skin,.28,.21,.36,side*.66,.14,-.27);
    block(head,pink,.09,.13,.23,side*.80,.14,-.29);
    block(head,white,.20,.21,.044,side*.288,.06,-.856);
    block(head,pupil,.078,.15,.044,side*.265,.045,-.884);
  }
  bake(sheep);
  bake(head);
}

export function launchBoat() {
  const root=new T.Group(),bob=new T.Group(),hull=new T.Group();
  const housing=new T.Group(),ram=new T.Group(),sheep=new T.Group(),head=new T.Group();
  root.add(bob,housing,ram);
  bob.add(hull,sheep);
  housing.position.set(0,1.05,3.31);
  ram.position.set(0,1.05,2.44);
  sheep.position.set(0,-.25,.27);
  buildHull(hull);
  buildPiston(housing,ram);
  buildSheep(sheep,head);
  return {root,bob,ram,sheep,head};
}

export function pistonCycle(time) {
  const cycle=Math.floor(time/CYCLE);
  return {cycle,phase:time-cycle*CYCLE};
}

export function animateLaunch({bob,ram,sheep,head},time,still=false) {
  const phase=time%CYCLE;
  const smooth=n=>n*n*(3-2*n);
  const drive=still?0:smooth(Math.min(1,phase/EXTEND_TIME));
  const release=still?0:smooth(Math.max(0,Math.min(1,(phase-RETRACT_AT)/RETRACT_TIME)));
  const stroke=drive*(1-release);
  const buck=still?0:Math.sin(Math.PI*Math.min(1,Math.max(0,(phase-.031)/.188)));
  ram.position.z=2.44-PISTON_TRAVEL*stroke;
  bob.position.set(0,.15*buck,-.27*stroke);
  bob.rotation.x=-.062*buck;
  sheep.rotation.x=.037*buck;
  head.rotation.x=-.10*buck;
  head.rotation.y=still?-.64:-.76+.15*Math.sin(time*1.7);
}
