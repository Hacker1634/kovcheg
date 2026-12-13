import * as T from "./kovzone-renderer/three.module.min.js";
import {prepareKovboxMeshes,kovboxModelName} from "./kovbox-view.js";
import {KOVBOX_MODELS} from "./kovbox-models.js";

function unpack(box) {
  return box.batches.map(batch=>{
    const data=new DataView(batch.vertexBytes.buffer,batch.vertexBytes.byteOffset,batch.vertexBytes.byteLength);
    const indices=new DataView(batch.indexBytes.buffer,batch.indexBytes.byteOffset,batch.indexBytes.byteLength);
    const count=data.byteLength/batch.stride;
    const position=new Float32Array(count*3), normal=new Float32Array(count*3), color=new Float32Array(count*3);
    const emission=new Float32Array(count*3);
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
      for(let j=0;j<3;j++) emission[at+j]=data.getUint8(cursor+12+j)/255;
    }
    for(let i=0;i<index.length;i++)index[i]=indices.getUint16(i*2,true);
    const geo=new T.BufferGeometry();
    geo.setIndex(new T.BufferAttribute(index,1));
    geo.setAttribute("position",new T.BufferAttribute(position,3));
    geo.setAttribute("normal",new T.BufferAttribute(normal,3));
    geo.setAttribute("color",new T.BufferAttribute(color,3));
    geo.setAttribute("panelLight",new T.BufferAttribute(emission,3));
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

export function prizeMaterial(){
  const material=new T.MeshPhysicalMaterial({
    vertexColors:true, roughness:.34, metalness:.16, clearcoat:.56,
    clearcoatRoughness:.29, emissive:0x6199c5, emissiveIntensity:.23,
  });
  material.onBeforeCompile=shader=>{
    shader.vertexShader="attribute vec3 panelLight; varying vec3 vPanelLight;\n"+shader.vertexShader;
    shader.vertexShader=shader.vertexShader.replace("#include <begin_vertex>",
      "#include <begin_vertex>\n vPanelLight = panelLight;");
    shader.fragmentShader="varying vec3 vPanelLight;\n"+shader.fragmentShader;
    shader.fragmentShader=shader.fragmentShader.replace("#include <emissivemap_fragment>",
      "#include <emissivemap_fragment>\n totalEmissiveRadiance += vPanelLight*vPanelLight*.98 + min(diffuseColor.rgb*.31, vec3(.24));");
  };
  return material;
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
