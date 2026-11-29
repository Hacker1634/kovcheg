import * as T from "./kovzone-renderer/three.module.min.js";
import {mergeGeometries} from "./kovzone-renderer/utils/BufferGeometryUtils.js";

const BASE=new URL("../media/kovzone/world/",import.meta.url);
const DEFAULTS={head:"wardrobe_head_crop",torso:"wardrobe_torso_tee",
  legs:"wardrobe_legs_shorts",feet:"wardrobe_feet_trainers"};
const FLOOR=-1.755,WAIST=-.447,SHOULDER=.861,ARM_CENTER=.5995,ARM_EDGE=.436;
const pivots={body:[0,0,0],head:[0,SHOULDER,0],cape:[0,SHOULDER,-.218],
  leftArm:[ARM_CENTER,SHOULDER,0],rightArm:[-ARM_CENTER,SHOULDER,0],
  leftLeg:[.218,WAIST,0],rightLeg:[-.218,WAIST,0]};

export async function loadWardrobe() {
  const [index,buffer]=await Promise.all([
    fetch(new URL("wardrobe.json",BASE)).then(checked).then(r=>r.json()),
    fetch(new URL("wardrobe.bin.gz",BASE)).then(checked).then(async r=>{
      const raw=await r.arrayBuffer();
      // Servers with content negotiation may already have decoded the gzip.
      if(new Uint8Array(raw)[0]===75)return raw;
      const stream=new Blob([raw]).stream().pipeThrough(new DecompressionStream("gzip"));
      return new Response(stream).arrayBuffer();
    }).catch(()=>fetch(new URL("wardrobe.bin",BASE)).then(checked).then(r=>r.arrayBuffer())),
  ]);
  return {data:new DataView(buffer),index};
}

function checked(response) {
  if(!response.ok)throw new Error("Avatar assets unavailable");
  return response;
}

function partition(code,x,nx) {
  if(code.includes("_head_"))return "head";
  if(code.includes("_cape_"))return "cape";
  if(code.includes("_feet_")||code.includes("_legs_"))return x>0?"leftLeg":"rightLeg";
  if(code==="person"||(Math.abs(x)>ARM_EDGE+.001||Math.abs(Math.abs(x)-ARM_EDGE)<.001&&x*nx<-.1))return x>0?"leftArm":"rightArm";
  return "body";
}

function decode({data,index},code) {
  const [base]=index[code];
  if(data.getUint16(base+4,true)!==2)throw new Error("Unexpected avatar mesh");
  const chunks=data.getUint16(base+6,true);
  const result=new Map(),color=new T.Color();
  let at=base+12;
  for(let chunk=0;chunk<chunks;chunk++) {
    const verts=data.getUint32(at,true),len=data.getUint32(at+4,true);
    at+=8;
    const indices=at+18*verts;
    for(let i=0;i<len;i+=3) {
      const triangle=[0,2,4].map(d=>at+18*data.getUint16(indices+2*i+d,true));
      const center=triangle.reduce((sum,v)=>sum+data.getInt16(v,true),0)/(8192*3);
      const nx=data.getInt8(triangle[0]+6)/127;
      const part=partition(code,center,nx);
      const out=result.get(part)||{position:[],normal:[],color:[]};
      const [x,y,z]=pivots[part];
      for(const v of triangle) {
        out.position.push(data.getInt16(v,true)/8192-x,data.getInt16(v+2,true)/8192-y,data.getInt16(v+4,true)/8192-z);
        out.normal.push(data.getInt8(v+6)/127,data.getInt8(v+7)/127,data.getInt8(v+8)/127);
        color.setRGB(data.getUint8(v+9)/255,data.getUint8(v+10)/255,data.getUint8(v+11)/255,T.SRGBColorSpace);
        out.color.push(color.r,color.g,color.b);
      }
      result.set(part,out);
    }
    at=indices+2*len;
  }
  return new Map([...result].map(([part,attrs])=>{
    const geometry=new T.BufferGeometry();
    for(const [key,values] of Object.entries(attrs))geometry.setAttribute(key,new T.Float32BufferAttribute(values,3));
    return [part,geometry];
  }));
}

export class WardrobeRig {
  constructor(bundle) {
    this.bundle=bundle;this.parts=new Map();this.outfits=new Map();
    this.material=new T.MeshStandardMaterial({vertexColors:true,roughness:.87});
  }

  geometry(wardrobe={}) {
    const codes=["person"];
    for(const slot of ["head","torso","legs","feet","cape"]) {
      const item=wardrobe[slot];
      if(item?.startsWith("wardrobe_"+slot+"_")&&this.bundle.index[item])codes.push(item);
      else if(DEFAULTS[slot])codes.push(DEFAULTS[slot]);
    }
    const key=codes.join(" ");
    if(this.outfits.has(key))return this.outfits.get(key);
    const parts=new Map();
    for(const code of codes) {
      if(!this.parts.has(code))this.parts.set(code,decode(this.bundle,code));
      for(const [part,geometry] of this.parts.get(code)) {
        const list=parts.get(part)||[];
        list.push(geometry);parts.set(part,list);
      }
    }
    const geometry=new Map([...parts].map(([part,pieces])=>[part,pieces.length===1?pieces[0]:mergeGeometries(pieces)]));
    this.outfits.set(key,geometry);
    return geometry;
  }

  create(wardrobe,canopy,gear) {
    const group=new T.Group(),pose=new T.Group(),orientation=new T.Group(),limbs={};
    orientation.rotation.y=Math.PI;
    orientation.position.y=-FLOOR*.488;
    orientation.scale.setScalar(.488);
    group.add(pose);pose.add(orientation);
    for(const [part,geometry] of this.geometry(wardrobe)) {
      const pivot=new T.Group();
      pivot.position.set(...pivots[part]);
      const model=new T.Mesh(geometry,this.material);
      model.castShadow=true;model.receiveShadow=true;
      orientation.add(pivot);pivot.add(model);limbs[part]=pivot;
    }
    const parachute=canopy.clone(),wing=new T.Group();
    wing.add(parachute);group.add(wing);parachute.visible=false;
    gear.position.set(.14,1.13,-.35);gear.visible=false;pose.add(gear);
    return {group,pose,wing,limbs,parachute,gear,stride:0,ready:true};
  }

  dispose() {
    const unique=new Set();
    for(const source of [...this.parts.values(),...this.outfits.values()])for(const g of source.values())unique.add(g);
    for(const geometry of unique)geometry.dispose();
    this.material.dispose();
  }
}
