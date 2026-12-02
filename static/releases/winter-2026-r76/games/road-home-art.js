import * as T from "./kovzone-renderer/three.module.min.js";
import {prepareKovboxMeshes,kovboxModelName} from "./kovbox-view.js";
import {KOVBOX_MODELS} from "./kovbox-models.js";

function unpack(box) {
  return box.batches.map(batch=>{
    const data=new DataView(batch.vertexBytes.buffer,batch.vertexBytes.byteOffset,batch.vertexBytes.byteLength);
    const indices=new DataView(batch.indexBytes.buffer,batch.indexBytes.byteOffset,batch.indexBytes.byteLength);
    const count=data.byteLength/batch.stride;
    const position=new Float32Array(count*3), normal=new Float32Array(count*3), color=new Float32Array(count*3);
    const index=new Uint16Array(batch.indices);
    const c=new T.Color();
    for(let i=0;i<count;i++){
      const cursor=i*batch.stride, at=i*3;
      for(let j=0;j<3;j++){
        position[at+j]=data.getInt16(cursor+2*j,true)/8192;
        normal[at+j]=Math.max(-1,data.getInt8(cursor+6+j)/127);
      }
      c.setRGB(data.getUint8(cursor+9)/255,data.getUint8(cursor+10)/255,data.getUint8(cursor+11)/255,T.SRGBColorSpace);
      color.set([c.r,c.g,c.b],at);
    }
    for(let i=0;i<index.length;i++)index[i]=indices.getUint16(i*2,true);
    const geo=new T.BufferGeometry();
    geo.setIndex(new T.BufferAttribute(index,1));
    geo.setAttribute("position",new T.BufferAttribute(position,3));
    geo.setAttribute("normal",new T.BufferAttribute(normal,3));
    geo.setAttribute("color",new T.BufferAttribute(color,3));
    return geo;
  });
}

let prizeAssets;
export function loadRoadPrizes(){
  if(!prizeAssets)prizeAssets=prepareKovboxMeshes().then(entries=>new Map(entries.flatMap((entry,i)=>{
    if(entry.status!=="fulfilled")return [];
    return [[KOVBOX_MODELS[i],{geometry:unpack(entry.value),radius:entry.value.radius}]];
  })));
  return prizeAssets;
}

export function prizeForCode(code,assets,material) {
  if(!code.startsWith("lootbox_"))return null;
  const entry=assets?.get(kovboxModelName(code.slice("lootbox_".length)));
  if(!entry)return null;
  const model=new T.Group();
  for(const geo of entry.geometry)model.add(new T.Mesh(geo,material));
  const size=1.03/entry.radius;
  model.scale.setScalar(size);
  return model;
}

// A set of irregular branch clusters baked into a single mesh per fir.
export function makeFir(variant) {
  const pos=[],rgb=[];
  const snow=new T.Color(0xd0e6f4), dark=new T.Color(0x122f40), green=new T.Color(0x376d73);
  const c=new T.Color();
  let rand=(variant+1)*59113;
  const noise=()=>((rand=(Math.imul(rand,1664525)+1013904223)>>>0)/4294967296);
  function face(a,b,c0,cover){
    const n=new T.Vector3().subVectors(b,a).cross(new T.Vector3().subVectors(c0,a)).normalize();
    const frost=cover*Math.max(0,Math.min(1,(n.y+.03)*1.8));
    c.copy(dark).lerp(green,noise()*.70+.16).lerp(snow,frost);
    for(const v of [a,b,c0]) {
      pos.push(v.x,v.y,v.z);
      rgb.push(c.r,c.g,c.b);
    }
  }
  for(let tier=0;tier<9;tier++){
    const y=.43+tier*.188, length=.69*(1-tier*.092);
    const branches=5+((tier+variant)%3);
    for(let i=0;i<branches;i++){
      const a=i/branches*Math.PI*2+tier*2.15+(noise()-.5)*.49;
      const r=length*(.70+noise()*.53);
      for(let k=0;k<4;k++){
        const d=r*(.84+k*.062), drift=(k-1.6)*.115;
        const angle=a+drift,rise=(noise()-.4)*.14;
        const x=Math.cos(angle),z=Math.sin(angle);
        const base=new T.Vector3(x*.024,y+.18+rise,z*.024);
        const crest=new T.Vector3(x*d*.40,y+.08+rise,z*d*.40);
        const peak=crest.clone().add(new T.Vector3(0,.15+length*.105,0));
        const le=crest.clone().add(new T.Vector3(-z*.115*(1-k*.10),-.028,x*.115*(1-k*.10)));
        const ri=crest.clone().add(new T.Vector3(z*.115*(1-k*.10),-.025,-x*.115*(1-k*.10)));
        const under=crest.clone().add(new T.Vector3(0,-.061,0));
        const tip=new T.Vector3(x*d,y-.125+rise,z*d);
        const cap=k===1||k===2?.82+noise()*.13:noise()*.41;
        face(base,le,peak,cap);
        face(base,peak,ri,cap);
        face(peak,le,tip,cap);
        face(peak,tip,ri,cap);
        face(tip,le,under,0);
        face(tip,under,ri,0);
      }
    }
  }
  const geo=new T.BufferGeometry();
  geo.setAttribute("position",new T.Float32BufferAttribute(pos,3));
  geo.setAttribute("color",new T.Float32BufferAttribute(rgb,3));
  geo.computeVertexNormals();
  return geo;
}

export function thinCoin(material,glint) {
  const view=new T.Group();
  const rim=new T.Mesh(new T.TorusGeometry(.61,.052,8,56),material);
  view.add(rim);
  const glyph=new T.Shape();
  glyph.moveTo(-.22,.32);glyph.lineTo(-.12,.32);glyph.lineTo(-.12,.01);glyph.lineTo(.18,.32);
  glyph.lineTo(.32,.32);glyph.lineTo(.01,0);glyph.lineTo(.34,-.32);glyph.lineTo(.20,-.32);
  glyph.lineTo(-.12,-.031);glyph.lineTo(-.12,-.32);glyph.lineTo(-.22,-.32);glyph.closePath();
  const k=new T.Mesh(new T.ExtrudeGeometry(glyph,{depth:.077,bevelEnabled:true,bevelSize:.014,bevelThickness:.016,
    bevelSegments:2,steps:1,curveSegments:2}),glint);
  k.position.z=-.039;
  view.add(k);
  return view;
}
