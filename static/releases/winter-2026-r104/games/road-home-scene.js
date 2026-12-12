import * as T from "./kovzone-renderer/three.module.min.js";
import {prizeForCode,prizeMaterial,thinCoin} from "./road-home-art.js";
import {buildCamp,animateCamp,buildSeatedPlayer} from "./road-home-camp.js";

export const STEP = 7.6;
export const SLOPE = .77;
const START_SHORE = -6.7;
export const SHORE_TRIM = 2.5;
const ICE_Y = -.31;
const FISHING_HOLE = {x:.86, z:-1.90, radius:.35};
const COS = Math.sqrt(1-SLOPE*SLOPE);
export const roadX = level => Math.sin(level*.79-.32)*1.02 + Math.sin(level*.38)*.33;
const tween = (a,b,t) => a+(b-a)*t;
const materials = (color, options={}) => new T.MeshStandardMaterial({color,...options});
const boxGeometry=new T.BoxGeometry(1,1,1);
const coneGeometry=new T.ConeGeometry(1,1,8);
const quartzGeometry=new T.IcosahedronGeometry(1,0);
const orbGeometry=new T.IcosahedronGeometry(1,2);
const trunkGeometry=new T.CylinderGeometry(.76,1,1,13);
const firGeometry=new T.LatheGeometry([
  [.00,.00],[.68,.016],[.96,.07],[1,.14],[.94,.23],[.81,.36],
  [.63,.54],[.47,.72],[.28,.88],[.12,.99],[0,1.04],
].map(([x,y])=>new T.Vector2(x,y)),12);
const flameGeometry=new T.LatheGeometry([
  [0,0],[.64,0],[1,.18],[.77,.43],[.37,.67],[.13,.91],[0,1.08],
].map(([x,y])=>new T.Vector2(x,y)),7);
const plaqueGeometry=new T.PlaneGeometry(1,1);
const sharedGeometry=new Set([plaqueGeometry,boxGeometry,coneGeometry,quartzGeometry,orbGeometry,trunkGeometry,firGeometry,flameGeometry]);
const TAU=Math.PI*2;
const riverAfter=i=>[4,10,16,22].includes(i);

function mesh(group, geometry, material, x,y,z,sx=1,sy=sx,sz=sx) {
  const part=new T.Mesh(geometry,material);
  part.position.set(x,y,z);
  part.scale.set(sx,sy,sz);
  part.receiveShadow=true;
  group.add(part);
  return part;
}
const block=(g,m,x,y,z,w,h,d)=>mesh(g,boxGeometry,m,x,y,z,w,h,d);

function texture(kind) {
  const size=128, canvas=document.createElement("canvas");
  canvas.width=canvas.height=size;
  const ctx=canvas.getContext("2d");
  ctx.fillStyle=kind==="wood"?"#a28278":"#edf7ff";
  ctx.fillRect(0,0,size,size);
  let seed=48831;
  const rng=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
  for(let i=0;i<2900;i++){
    const x=rng()*size,y=rng()*size;
    ctx.globalAlpha=rng()*(kind==="wood"?.17:.067);
    ctx.fillStyle=i%3?"#617a9f":"#ffffff";
    ctx.fillRect(x,y,kind==="wood"?5+rng()*21:.75+rng()*1.7,.67+rng()*1.3);
  }
  if(kind==="ice") {
    const pixels=ctx.createImageData(size,size);
    for(let y=0;y<size;y++)for(let x=0;x<size;x++){
      const u=x*TAU/size,v=y*TAU/size;
      const wave=11*Math.cos(u+v)+5*Math.sin(2*u-v)+3*Math.cos(4*u-3*v);
      const n=(y*size+x)*4;
      pixels.data.set([153+wave,197+wave,225+wave,255],n);
    }
    ctx.putImageData(pixels,0,0);
    for(let i=0;i<34;i++){
      const x=rng()*size,y=rng()*size;
      ctx.globalAlpha=.14+rng()*.15;
      ctx.strokeStyle=i%3?"#d4f7ff":"#255175";
      ctx.lineWidth=i%8?.48:.98;
      const dx=(rng()-.5)*53,dy=8+rng()*24;
      for(const wx of [-size,0,size])for(const wy of [-size,0,size]){
        ctx.beginPath();
        ctx.moveTo(x+wx,y+wy);
        ctx.lineTo(x+wx+dx*.31,y+wy+4);
        ctx.lineTo(x+wx+dx*.76,y+wy+7);
        ctx.lineTo(x+wx+dx,y+wy+dy);
        ctx.stroke();
      }
    }
  }
  const map=new T.CanvasTexture(canvas);
  map.colorSpace=T.SRGBColorSpace;
  map.wrapS=map.wrapT=T.RepeatWrapping;
  map.anisotropy=4;
  return map;
}

function atmosphere() {
  const canvas=document.createElement("canvas");
  canvas.width=canvas.height=64;
  const ctx=canvas.getContext("2d"), grad=ctx.createRadialGradient(32,32,1,32,32,31);
  grad.addColorStop(0,"rgba(255,255,255,1)");
  grad.addColorStop(.24,"rgba(255,255,255,.62)");
  grad.addColorStop(1,"rgba(255,255,255,0)");
  ctx.fillStyle=grad;
  ctx.fillRect(0,0,64,64);
  return new T.CanvasTexture(canvas);
}

function floorHeight(x,z) {
  const edge=Math.min(1,Math.max(0,(Math.abs(x)-1.9)/4.3));
  return .011*Math.sin(z*.53+x*2)+edge*(.13+.12*Math.sin(z*.53+x*1.12)+.13*Math.cos(x*1.74-z*.37));
}

const ease = t => t*t*(3-2*t);
const clamp01 = t => Math.max(0,Math.min(1,t));
const trailX = (index,z) => roadX(index+z/STEP)+.07*Math.sin((index*STEP+z)*1.22);

function distanceToPath(x,z,points) {
  let nearest=Infinity;
  for(let i=1;i<points.length;i++){
    const [ax,az]=points[i-1],[bx,bz]=points[i];
    const dx=bx-ax,dz=bz-az;
    const t=clamp01(((x-ax)*dx+(z-az)*dz)/(dx*dx+dz*dz));
    nearest=Math.min(nearest,Math.hypot(x-ax-dx*t,z-az-dz*t));
  }
  return nearest;
}

function powderedTerrain(index,low,high,final) {
  const pos=[],uv=[],faces=[],colors=[],nz=44;
  const columns=Array.from({length:109},(_,i)=>{
    const x=(i-54)/54;
    return Math.sign(x)*(Math.abs(x)*4+Math.abs(x)**5*19);
  });
  const nx=columns.length;
  const approach=final?new T.SplineCurve([
    [trailX(index,low-.8),low-.8],[trailX(index,low+.13),low+.13],
    [2.26,low+.61],[2.48,-1.94],[2.40,-.28],[1.72,.47],[.70,.57],[.12,.06],[.12,-.66],
  ].map(([x,z])=>new T.Vector2(x,z))).getPoints(28).map(point=>point.toArray()):null;
  for(let j=0;j<nz;j++){
    const t=j/(nz-1);
    for(let i=0;i<nx;i++){
      const x=columns[i];
      const rim=.18*Math.sin(x*.65)+.12*Math.sin(x*1.78);
      const nearRiver=index===0?(1-t)**24*1.35:riverAfter(index-1)?(1-t)**4:0;
      const farRiver=final?t**24*1.34:riverAfter(index)?t**4:0;
      const local=tween(low,high,t)+(farRiver-nearRiver)*rim;
      const z=local+STEP*index;
      const distance=approach?distanceToPath(x,local,approach):Math.abs(x-trailX(index,local));
      const width=.60+.08*Math.sin(z*1.41)+.04*Math.sin(z*4.76+x*3.1);
      const packed=ease(clamp01((width-distance)/.30));
      const bank=Math.exp(-((distance-width)**2)/.025)*.031;
      const rough=.012*Math.sin(z*9+x*15)*Math.cos(x*7-z*3);
      const y=floorHeight(x,z)-.13*(farRiver+nearRiver)-.035*packed+bank+rough;
      const dust=packed*(.035*Math.sin(z*4.4+x*6.7)+.018*Math.cos(x*27+z*13));
      pos.push(x,y,local);
      uv.push(x*.52,z*.52);
      const pressure=packed*(.026*Math.cos(z*11.7+x*18.6)+.026*Math.sin(z*1.7+x*7.2));
      colors.push(1-.36*packed+dust+pressure,1-.28*packed+dust+pressure,1-.18*packed+dust+pressure);
      const a=i+j*nx;
      if(j&&i)faces.push(a-nx-1,a-1,a,a-nx-1,a,a-nx);
    }
  }
  const geo=new T.BufferGeometry();
  geo.setAttribute("position",new T.Float32BufferAttribute(pos,3));
  geo.setAttribute("uv",new T.Float32BufferAttribute(uv,2));
  geo.setAttribute("color",new T.Float32BufferAttribute(colors,3));
  geo.setIndex(faces);geo.computeVertexNormals();
  return geo;
}

function frozenDeck(curve) {
  const outline=new T.Shape();
  const segments=24;
  for(let i=0;i<=segments;i++){
    const z=tween(-1.68,1.68,i/segments);
    if(i===0)outline.moveTo(z,curve(z));
    else outline.lineTo(z,curve(z));
  }
  for(let i=segments;i>=0;i--){
    const z=tween(-1.68,1.68,i/segments);
    outline.lineTo(z,curve(z)-.12);
  }
  outline.closePath();
  const geo=new T.ExtrudeGeometry(outline,{depth:1.26,bevelEnabled:true,
    bevelThickness:.036,bevelSize:.038,bevelSegments:2});
  geo.rotateY(-Math.PI/2);
  geo.translate(.63,0,0);
  geo.computeVertexNormals();
  return geo;
}

export class RoadHomeScene {
  constructor(canvas,total,rewards,prizes) {
    this.canvas=canvas;
    this.total=total;
    this.rewards=rewards;
    this.prizes=prizes;
    this.renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:false,powerPreference:"high-performance"});
    this.renderer.outputColorSpace=T.SRGBColorSpace;
    this.renderer.setClearColor(0x15213c,1);
    this.renderer.toneMapping=T.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure=1.04;
    this.renderer.shadowMap.enabled=true;
    this.renderer.shadowMap.type=T.PCFSoftShadowMap;
    this.scene=new T.Scene();
    this.camera=new T.OrthographicCamera(-1,1,1,-1,.1,100);
    this.scene.add(new T.HemisphereLight(0xb7d2ef,0x333050,1.43));
    this.sun=new T.DirectionalLight(0xd0e2ff,2.0);
    this.sun.castShadow=true;
    this.sun.shadow.mapSize.set(1024,1024);
    Object.assign(this.sun.shadow.camera,{left:-14,right:14,top:18,bottom:-18,near:1,far:65});
    this.sun.shadow.bias=-.00015;
    this.sun.shadow.normalBias=.018;
    this.scene.add(this.sun,this.sun.target);

    this.snowTex=texture("snow");
    this.iceTex=texture("ice");
    this.guestMaterials=new Map();
    this.woodTex=texture("wood");
    this.glow=atmosphere();
    this.m={
      spruce:materials(0x287265,{roughness:.58,metalness:.035}),
      spruceDeep:materials(0x22545f,{roughness:.66}),
      snowCap:materials(0xe4f0ff,{map:this.snowTex,bumpMap:this.snowTex,bumpScale:.042,roughness:.74}),
      prize:prizeMaterial(),
      ion:materials(0x449fe5,{metalness:.45,roughness:.28,emissive:0x265d95,emissiveIntensity:.86}),
      pine:materials(0x554553,{map:this.woodTex,roughness:.82}),
      wood:materials(0x996c59,{map:this.woodTex,bumpMap:this.woodTex,bumpScale:.034,roughness:.74}),
      snow:materials(0xc6d8ed,{map:this.snowTex,bumpMap:this.snowTex,bumpScale:.075,roughness:.88}),
      rock:materials(0x768dae,{roughness:.84}),
      trail:materials(0xc6d8ed,{map:this.snowTex,bumpMap:this.snowTex,bumpScale:.041,roughness:.88,vertexColors:true}),
      frozenDeck:new T.MeshPhysicalMaterial({color:0x9fc8e3,map:this.snowTex,bumpMap:this.snowTex,bumpScale:.028,
        roughness:.47,clearcoat:.65,clearcoatRoughness:.35,metalness:.14,emissive:0x295a79,emissiveIntensity:.31}),
      frozenRail:new T.MeshPhysicalMaterial({color:0xb8dff2,roughness:.32,clearcoat:.64,
        clearcoatRoughness:.25,metalness:.16,emissive:0x2a7196,emissiveIntensity:.39}),
      ice:materials(0xb9def1,{roughness:.32,metalness:.12,map:this.iceTex,bumpMap:this.iceTex,bumpScale:.055,emissive:0x5287a4,emissiveIntensity:.22}),
      ridge:materials(0x9bd5ed,{roughness:.38,metalness:.12}),
      trim:materials(0xf8d4a0,{roughness:.48}),
      coal:materials(0x342c42,{roughness:.86}),
      glass:materials(0xf8ba71,{emissive:0xff9a32,emissiveIntensity:1.55,roughness:.35}),
      crystal:materials(0x82bded,{emissive:0x21498a,emissiveIntensity:.65,metalness:.33,roughness:.28}),
      river:materials(0x183955,{roughness:.54,metalness:.24}),
      gold:materials(0xffc15a,{metalness:.62,roughness:.25,emissive:0x8c4a0b,emissiveIntensity:.48}),
      chalk:materials(0xb4e4ff,{metalness:.18,roughness:.25,emissive:0x619cda,emissiveIntensity:.75}),
      flame:new T.MeshBasicMaterial({color:0xff722d}),
      flameInner:new T.MeshBasicMaterial({color:0xffd184}),
      ember:new T.MeshBasicMaterial({color:0xffb84f}),
    };
    this.boxM=new Map();
    this.amountArt=new Map();
    this.stages=new Map();
    this.claims=new Map();
    this.previews=new Map();
    this.collected=new Set();
    this.time=0;
    this.reduced=matchMedia("(prefers-reduced-motion: reduce)").matches;
    this.originalDpr=Math.min(devicePixelRatio||1,matchMedia("(pointer:coarse)").matches?1.55:1.8);
    this.dpr=this.originalDpr;
    this.stressed=0;
    const world=STEP*total;
    mesh(this.scene,boxGeometry,this.m.river,0,-.48,world/2,180,.11,world+116);
    this.buildFrozenRiver(world);
    this.shore=this.buildShore();
    this.setupWeather();
  }

  buildFrozenRiver(world) {
    const sheet=new T.Shape();
    sheet.moveTo(-90,-world-58);
    sheet.lineTo(90,-world-58);
    sheet.lineTo(90,58);
    sheet.lineTo(-90,58);
    sheet.closePath();
    const cutout=new T.Path();
    cutout.absarc(FISHING_HOLE.x,-START_SHORE-FISHING_HOLE.z,FISHING_HOLE.radius,0,TAU,true);
    sheet.holes.push(cutout);
    const geometry=new T.ShapeGeometry(sheet,32);
    const position=geometry.attributes.position;
    const uv=geometry.attributes.uv;
    for(let i=0;i<uv.count;i++)uv.setXY(i,position.getX(i)*.27,position.getY(i)*.30);
    geometry.rotateX(-Math.PI/2);
    mesh(this.scene,geometry,this.m.ice,0,ICE_Y,0);
  }

  buildShore() {
    const dock=new T.Group();
    dock.position.z=START_SHORE;
    this.scene.add(dock);
    for(let i=0;i<10;i++) {
      const z=1-i*.25;
      block(dock,this.m.wood,-.76,-.07,z,1.52,.16,.232).castShadow=true;
      if(i%4===0)block(dock,this.m.snowCap,-1.37,.024,z,.18,.025,.17);
    }
    for(const x of [-1.52,0])for(const z of [.63,-1.15]) {
      block(dock,this.m.pine,x,-.18,z,.14,.86,.14).castShadow=true;
      mesh(dock,orbGeometry,this.m.snowCap,x,.26,z,.11,.041,.115);
    }
    this.lantern(dock,.30,.39,-1.10);

    const angler=buildSeatedPlayer(this,"ice",{rightArm:-1.20,leftArm:-.43,headPitch:.19,lean:-.06});
    angler.position.set(-.73,-.13,-.91);
    angler.rotation.y=Math.atan2(FISHING_HOLE.x-angler.position.x,FISHING_HOLE.z-angler.position.z)-.42;
    const seat=this.decor(dock,"log",-.73,.22,-.91,.56,.45,.51);
    seat.rotation.y=angler.rotation.y;
    dock.add(angler);
    angler.updateMatrix();

    // Position the handle in the same mitten that the seated pose draws.
    const hand=new T.Vector3(.34,1.19-.56*Math.cos(1.20),.56*Math.sin(1.20)).applyMatrix4(angler.matrix);
    const tip=new T.Vector3(FISHING_HOLE.x,.72,FISHING_HOLE.z);
    const butt=hand.clone().lerp(tip,-.16);
    const bend=hand.clone().lerp(tip,.64);
    bend.y+=.13;
    const rod=new T.CatmullRomCurve3([butt,hand,bend,tip]);
    mesh(dock,new T.TubeGeometry(rod,18,.022,7,false),this.m.pine,0,0,0).castShadow=true;
    const reel=mesh(dock,trunkGeometry,this.m.trim,hand.x,hand.y-.055,hand.z,.059,.067,.059);
    reel.rotation.z=Math.PI/2;
    const line=new T.Line(
      new T.BufferGeometry().setFromPoints([tip,new T.Vector3(tip.x,-.394,tip.z)]),
      new T.LineBasicMaterial({color:0xe6f4ff,transparent:true,opacity:.88}),
    );
    dock.add(line);
    this.guestMaterials.set("fishing-line",line.material);
    const rim=new T.TorusGeometry(FISHING_HOLE.radius,.033,6,40);
    rim.rotateX(-Math.PI/2);
    mesh(dock,rim,this.m.ridge,FISHING_HOLE.x,ICE_Y+.012,FISHING_HOLE.z);
    for(let i=0;i<8;i++){
      const a=i/8*TAU, distance=FISHING_HOLE.radius+.06+(i%3)*.035;
      const chip=mesh(dock,quartzGeometry,this.m.snowCap,
        FISHING_HOLE.x+Math.cos(a)*distance,ICE_Y+.027,FISHING_HOLE.z+Math.sin(a)*distance,
        .052+(i%3)*.018,.024,.044+(i%2)*.020);
      chip.rotation.y=a;
    }
    const floatMaterial=materials(0xea746a,{roughness:.5});
    this.guestMaterials.set("fishing-float",floatMaterial);
    const bob=mesh(dock,orbGeometry,floatMaterial,FISHING_HOLE.x,-.39,FISHING_HOLE.z,.040,.057,.040);
    const ringGeometry=new T.RingGeometry(.88,1,36);
    ringGeometry.rotateX(-Math.PI/2);
    const ripples=Array.from({length:2},(_,i)=>{
      const ripple=mesh(dock,ringGeometry,new T.MeshBasicMaterial({
        color:0x9cd3ef,transparent:true,opacity:.2,depthWrite:false,
      }),FISHING_HOLE.x,-.420+i*.001,FISHING_HOLE.z);
      ripple.scale.setScalar(.04);
      this.guestMaterials.set("fishing-ripple-"+i,ripple.material);
      return ripple;
    });
    return {dock,bob,ripples};
  }

  addAmount(root, reward) {
    if (!reward || reward.item_code?.startsWith("lootbox_")) return;
    const amount=Number(reward.value);
    if(!Number.isFinite(amount) || amount<=0)return;
    const currency=reward.item_code==="snowflake" ? "snow" : "coin";
    const key=currency+amount;
    if(!this.amountArt.has(key)){
      const canvas=document.createElement("canvas");
      canvas.width=384;canvas.height=112;
      const c=canvas.getContext("2d");
      if(!c)return;
      const text=amount.toLocaleString("ru-RU");
      const fill=c.createLinearGradient(0,22,0,91);
      fill.addColorStop(0,"#f7fdff");
      fill.addColorStop(.59,currency==="snow"?"#c2f0ff":"#b3daff");
      fill.addColorStop(1,currency==="snow"?"#71c7ed":"#639df7");
      c.font="800 83px system-ui";
      c.textAlign="center";c.textBaseline="middle";
      c.lineJoin="round";c.lineWidth=10;c.strokeStyle="#1d4168";
      c.shadowColor="#87dfff";c.shadowBlur=11;
      c.strokeText(text,192,60,345);
      c.fillStyle=fill;c.fillText(text,192,60,345);
      const map=new T.CanvasTexture(canvas);
      map.colorSpace=T.SRGBColorSpace;
      this.amountArt.set(key,new T.MeshBasicMaterial({map,transparent:true,depthWrite:false,toneMapped:false}));
    }
    const ink=this.amountArt.get(key);
    const front=mesh(root,plaqueGeometry,ink,0,-.64,.25,1.63,.48);
    const back=mesh(root,plaqueGeometry,ink,0,-.64,-.25,1.63,.48);
    front.receiveShadow=false;back.receiveShadow=false;
    front.rotation.x=-.48;
    back.rotation.set(.48,Math.PI,0);
  }

  light(group,x,y,z,color=0xffb05c,scale=2.3) {
    const light=new T.Sprite(new T.SpriteMaterial({map:this.glow,color,transparent:true,
      opacity:.42,blending:T.AdditiveBlending,depthWrite:false}));
    light.scale.setScalar(scale);
    light.position.set(x,y,z);
    group.add(light);
    return light;
  }

  tree(group,x,z,size,variation) {
    const tree=new T.Group();
    tree.position.set(x,0,z);
    tree.rotation.y=variation*3.1;
    group.add(tree);
    mesh(tree,trunkGeometry,this.m.pine,0,size*.19,0,size*.085,size*.44,size*.085);
    for(let j=0;j<3;j++){
      const r=size*(.338-j*.081), h=size*(.52-j*.047), y=size*(.19+j*.25);
      const color=variation%2<1?this.m.spruce:this.m.spruceDeep;
      mesh(tree,firGeometry,color,0,y,0,r,h,r).castShadow=j===0;
      mesh(tree,firGeometry,this.m.snowCap,0,y+h*.175,0,r*.91,h*.88,r*.91);
    }
    return tree;
  }

  guestPart(group,tint,x,y,z,w,h,d) {
    if(!this.guestMaterials.has(tint))this.guestMaterials.set(tint,materials(tint,{roughness:.72}));
    const limb=block(group,this.guestMaterials.get(tint),x,y,z,w,h,d);
    limb.castShadow=h>.37;
    return limb;
  }

  decor(group,kind,x,y,z,w,h,d) {
    const g=kind.startsWith("flame")?flameGeometry:kind==="log"?trunkGeometry:orbGeometry;
    return mesh(group,g,kind==="log"?this.m.wood:this.m[kind],x,y,z,w,h,d);
  }

  cabin(group,x,z,size,final=false) {
    const house=new T.Group();
    house.position.set(x,0,z);
    house.scale.setScalar(size);
    house.rotation.y=final?.042:.16;
    group.add(house);
    block(house,this.m.coal,0,.14,0,3.54,.32,2.65).castShadow=true;
    for(let i=0;i<8;i++){
      const y=.32+i*.22;
      block(house,this.m.wood,0,y,0,3.38,.208,2.46);
      for(const side of [-1,1])block(house,this.m.pine,side*1.63,y,0,.16,.210,2.67);
    }
    const gableGeom=new T.BufferGeometry();
    gableGeom.setAttribute("position",new T.Float32BufferAttribute([
      -1.68,1.92,1.21, 1.68,1.92,1.21, 0,3.38,1.21,
      1.68,1.92,-1.21, -1.68,1.92,-1.21, 0,3.38,-1.21],3));
    gableGeom.setAttribute("uv",new T.Float32BufferAttribute([0,0,1,0,.5,1,0,0,1,0,.5,1],2));
    gableGeom.computeVertexNormals();
    mesh(house,gableGeom,this.m.wood,0,0,0);
    for(const sign of [-1,1]){
      const roof=block(house,this.m.pine,sign*.91,2.66,0,2.5,.20,3.03);
      roof.castShadow=true;
      roof.rotation.z=-sign*.71;
      const blanket=block(house,this.m.snow,sign*.95,2.81,0,2.51,.19,3.08);
      blanket.rotation.z=roof.rotation.z;
      for(let j=0;j<7;j++){
        const gutter=mesh(house,orbGeometry,this.m.snow,sign*1.96,2.08,-1.34+j*.45,.13,.12,.32);
        gutter.rotation.z=roof.rotation.z*.4;
      }
    }
    block(house,this.m.snow,0,3.53,0,.23,.18,3.07);
    block(house,this.m.coal,.88,3.27,-.50,.43,1.23,.43).castShadow=true;
    block(house,this.m.snow,.88,3.90,-.50,.57,.13,.54);
    const window=(x,y,w,h)=>{
      block(house,this.m.pine,x,y,1.253,w+.16,h+.16,.17);
      block(house,this.m.glass,x,y,1.355,w,h,.025);
      block(house,this.m.wood,x,y,1.374,.06,h,.045);
      block(house,this.m.wood,x,y,1.374,w,.055,.039);
      block(house,this.m.snow,x,y-h/2,1.40,w+.19,.075,.22);
      this.light(house,x,y,1.423,0xffa758,w*3.1);
    };
    window(-1.04,1.17,.54,.52);
    window(1.04,1.17,.54,.52);
    window(0,2.55,.43,.36);
    block(house,this.m.coal,0,.82,1.31,.76,1.16,.16);
    const pivot=new T.Group();
    pivot.position.set(-.315,.81,1.41);
    house.add(pivot);
    block(pivot,this.m.wood,.315,0,0,.63,1.08,.054);
    block(pivot,this.m.trim,.525,-.05,.052,.063,.067,.053);
    house.userData.door=pivot;
    block(house,this.m.snow,0,.20,1.69,1.19,.25,.61);
    for(const sign of [-1,1])this.lantern(house,sign*1.21,1.99,.64);
    if(final) {
      const porch=new T.PointLight(0xffa255,13,9,2);
      porch.position.set(0,1.5,2.1);
      house.add(porch);
      house.userData.smoke=Array.from({length:10},(_,i)=>{
        const plume=this.light(house,.89,4.0,-.52,0xc3d4ff,.36);
        plume.material.blending=T.NormalBlending;
        return plume;
      });
    }
    return house;
  }

  lantern(g,x,z,size=1) {
    block(g,this.m.pine,x,.57*size,z,.08*size,1.12*size,.08*size);
    block(g,this.m.glass,x,1.08*size,z,.18*size,.24*size,.18*size);
    block(g,this.m.coal,x,1.25*size,z,.25*size,.10*size,.25*size);
    block(g,this.m.snow,x,1.31*size,z,.20*size,.04*size,.20*size);
    this.light(g,x,1.08*size,z,0xffb368,size*.94);
  }

  crossing(g,i,center) {
    const z=STEP/2;
    const ice=new T.PlaneGeometry(46,2.8);
    ice.rotateX(-Math.PI/2);
    const uv=ice.attributes.uv;
    for(let n=0;n<uv.count;n++)uv.setXY(n,uv.getX(n)*9,uv.getY(n)*.86);
    mesh(g,ice,this.m.ice,0,-.141,z);
    for(let n=0;n<13;n++){
      const drift=(n*1.77+i*.43)%19-9.5+center;
      if(Math.abs(drift-center)<.82)continue;
      const shard=mesh(g,quartzGeometry,this.m.ridge,drift,-.10,z+Math.sin(n*2.7)*.78,
        .21+(n%4)*.08,.04,.17+(n%3)*.10);
      shard.rotation.y=n*.84;
    }
    for(let j=0;j<12;j++){
      const x=(j%6-2.5)*2.1, side=j<6?-1:1;
      const dz=z+side*(1.15+.16*Math.sin(x*1.9));
      mesh(g,orbGeometry,j%3===0?this.m.ridge:this.m.snow,x,-.025,dz,.85+(j%3)*.35,.20,.31);
    }
    const bridge=new T.Group();
    bridge.position.set(center,0,z);
    bridge.rotation.y=Math.atan2(trailX(i,z+.6)-trailX(i,z-.6),1.2);
    g.add(bridge);
    const height=z=>.04+.164*Math.cos(z*.91);
    mesh(bridge,frozenDeck(height),this.m.frozenDeck,0,0,0).castShadow=true;
    for(const side of [-1,1]) {
      const railCurve=new T.CatmullRomCurve3(Array.from({length:15},(_,j)=>{
        const local=tween(-1.53,1.53,j/14);
        return new T.Vector3(side*.637,height(local)+.405,local);
      }));
      mesh(bridge,new T.TubeGeometry(railCurve,33,.057,10,false),this.m.frozenRail,0,0,0).castShadow=true;
      for(const post of [-1.46,0,1.46])
        mesh(bridge,trunkGeometry,this.m.frozenRail,side*.637,height(post)+.185,post,.051,.385,.051);
    }
    this.lantern(g,center-1.10,z-1.75,.65);
    this.lantern(g,center+1.12,z+1.70,.69);
  }

  rewardX(i) {
    return i===this.total-1?.12:roadX(i);
  }

  stage(i) {
    const group=new T.Group(), x=roadX(i), final=i===this.total-1;
    group.position.z=i*STEP;
    this.scene.add(group);
    const start=i===0?START_SHORE:-STEP/2+(riverAfter(i-1)?1.03:0);
    const end=final?8.12:STEP/2-(riverAfter(i)?1.03:0);
    mesh(group,powderedTerrain(i,start,end,final),this.m.trail,0,0,0);
    const twig=[];
    for(const side of [-1,1]){
      for(let j=0;j<(final?5:7);j++){
        const d=2.45+(j%3)*1.24+((i*3+j*5)%9)*.13+.42*Math.cos(i*1.11+j*1.83);
        const z=final?j*1.81-4.1:(j-3)*1.10+Math.sin(j*3+i)*.37;
        if(!final&&(z<start+.08||z>end-.15))continue;
        const edge=final?Math.max(d,3.54):d;
        const px=x*.38+side*edge;
        const size=1.18+((i*5+j*7+side+1)%10)*.125+(j===2?.32:0);
        const t=this.tree(group,px,z,size,i*.39+j*.68+side*.37);
        t.position.y=floorHeight(px,z+i*STEP);
        if(j===0 || j===4)twig.push(t);
        const bx=px+side*.32;
        const pillow=mesh(group,orbGeometry,this.m.snowCap,bx,.06,z+.29,
          .46+(j%3)*.18,.16+(j%3)*.042,.35+(i%3)*.14);
        pillow.rotation.y=i*.91+j*.74;
        if((i+j)%3===0)
          mesh(group,orbGeometry,this.m.rock,px-side*.64,.09,z-.24,.26,.18,.27);
      }
    }
    if(i===0 || final) {
      // Extend the bookends with close, off-route props so the viewport stays filled.
      for(let j=0;j<(final?7:4);j++) {
        const px=(j%2?1:-1)*(2.6+(j%4)*1.43);
        const z=final?4.6+j*.43:-4.6-j*.91;
        this.tree(group,px,z,1.39+(j%4)*.26,j*.61);
        mesh(group,orbGeometry,this.m.snowCap,px*.84,.03,z+.22,.78,.22,.53);
      }
    }
    if(i%3===0 && !final){
      this.lantern(group,x-1.61,.62,.7);
      mesh(group,orbGeometry,this.m.snowCap,x+1.38,.05,-.86,.75,.19,.52);
    }
    if (riverAfter(i) && !final) this.crossing(group,i,trailX(i,STEP/2));
    const house=final?this.cabin(group,.12,-2.16,.98,true):null;
    const camp=final?buildCamp(this,group):null;


    const reward=new T.Group();
    const model=this.makeReward(this.rewards.get(i+1));
    reward.add(model);
    this.addAmount(reward,this.rewards.get(i+1));
    group.add(reward);
    reward.position.set(this.rewardX(i),final?1.14:1.02,final?.81:0);
    const glow=this.light(group,reward.position.x,.35,reward.position.z,final?0xffb365:0x5daaf7,1.72);
    glow.material.opacity=.32;
    const halo=this.light(group,reward.position.x,reward.position.y,reward.position.z,final?0xffb76b:0x66ccff,2.02);
    halo.material.opacity=.23;
    return {group,twig,reward,house,final,camp,halo,glow};
  }

  makeReward(r) {
    const root=new T.Group(), code=r?.item_code||"";
    const original=prizeForCode(code,this.prizes,this.m.prize);
    if(original){
      root.add(original);
      return root;
    }
    if(r?.kind?.startsWith("coins")){
      root.add(thinCoin(this.m.ion,this.m.chalk));
    } else if (code==="snowflake"){
      mesh(root,quartzGeometry,this.m.chalk,0,0,0,.13,.13,.052);
      for(let i=0;i<6;i++) {
        const branch=new T.Group();
        branch.rotation.z=i*TAU/6;
        root.add(branch);
        block(branch,this.m.chalk,0,.31,0,.065,.63,.062);
        for(const s of [-1,1]) {
          block(branch,this.m.chalk,s*.094,.41,0,.061,.245,.051).rotation.z=-s*.85;
          block(branch,this.m.crystal,s*.074,.53,0,.043,.175,.050).rotation.z=-s*.86;
        }
      }
    } else {
      const [color,rim]=code.includes("seasonal")?[0xc94655,0xf8c66d]:code.includes("epic")?[0x8060d6,0xcab4ee]:
        code.includes("rare")?[0x228d87,0x9eeacf]:[0x4288cc,0xb7eaff];
      const key=color+":"+rim;
      if(!this.boxM.has(key))this.boxM.set(key,[materials(color,{metalness:.27,roughness:.31,emissive:color,emissiveIntensity:.23}),
        materials(rim,{metalness:.51,roughness:.24,emissive:rim,emissiveIntensity:.12})]);
      const [m,band]=this.boxM.get(key);
      block(root,m,0,0,0,.89,.86,.89);
      for(const x of [-.44,.44])for(const y of [-.43,.43])for(const z of [-.44,.44]){
        block(root,band,x,y,z,.19,.19,.19);
        if(y>0)mesh(root,orbGeometry,this.m.snow,x,y+.095,z,.15,.068,.15);
      }
      for(const sign of [-1,1]){
        for(const y of [-.37,.37]) {
          block(root,band,0,y,sign*.455,.66,.054,.041);
          block(root,band,sign*.455,y,0,.041,.054,.66);
        }
      }
      for(const side of [-1,1]){
        const face=block(root,band,0,0,side*.457,.38,.38,.032);
        face.rotation.z=Math.PI/4;
        const middle=block(root,m,0,0,side*.484,.28,.28,.032);
        middle.rotation.z=Math.PI/4;
      }
      root.rotation.x=.14;
    }
    return root;
  }

  setupWeather(){
    const coords=new Float32Array(715*3);
    const geo=new T.BufferGeometry();
    geo.setAttribute("position",new T.BufferAttribute(coords,3));
    this.snow=new T.Points(geo,new T.PointsMaterial({color:0xe9f8ff,map:this.glow,size:.145,
      transparent:true,opacity:.81,depthWrite:false}));
    this.snow.frustumCulled=false;
    const near=geo.clone();
    near.setDrawRange(0,170);
    this.nearSnow=new T.Points(near,new T.PointsMaterial({color:0xf4f9ff,map:this.glow,size:.247,
      transparent:true,opacity:.51,depthWrite:false}));
    this.nearSnow.frustumCulled=false;
    this.scene.add(this.snow,this.nearSnow);
  }

  setClaimed(levels){
    this.collected=new Set(levels);
  }

  preview(level) {
    this.previews.set(level-1,this.time);
  }

  claim(level){
    this.claims.set(level-1,this.time);
  }

  render({width,height,stride,scroll,lead,shoreInset=0,selected,dt}) {
    if(width<2 || height<2)return 0;
    this.time+=this.reduced ? Math.min(dt,.033)*.42 : dt;
    this.stressed=dt>.031?Math.min(50,this.stressed+1):Math.max(0,this.stressed-.38);
    if(this.dpr>1 && this.stressed>=50) {
      this.dpr=Math.max(1,this.dpr-.19);
      this.width=0;
      this.stressed=0;
    }
    if(this.width!==width||this.height!==height){
      this.width=width;this.height=height;
      this.renderer.setPixelRatio(this.dpr);
      this.renderer.setSize(width,height,false);
    }
    const scale=STEP*SLOPE/stride, span=width*scale;
    const nightEdge=Math.round(lead-shoreInset+(START_SHORE/STEP)*stride-scroll-Math.min(156,height*.20));
    if(nightEdge!==this.nightEdge) {
      this.nightEdge=nightEdge;
      this.canvas.parentElement.style.setProperty("--rh-night-edge",nightEdge+"px");
    }
    const focus=(scroll+height/2-lead)/stride*STEP;
    const right=span*.5, half=height*scale*.5;
    Object.assign(this.camera,{left:-right,right,top:half,bottom:-half});
    this.camera.position.set(0,38*SLOPE,focus+38*COS);
    this.camera.lookAt(0,0,focus);
    this.camera.updateProjectionMatrix();
    this.sun.position.set(-11,34,focus+9);
    this.sun.target.position.set(0,0,focus);
    const center=Math.round(focus/STEP), radius=Math.ceil(height/stride/2)+1;
    this.shore.dock.visible=center-radius<=0;
    if(this.shore.dock.visible && !this.reduced) {
      this.shore.bob.position.y=-.396+Math.sin(this.time*1.6)*.018;
      this.shore.ripples.forEach((ripple,index)=>{
        const travel=(this.time*.68+index*.5)%1;
        ripple.scale.setScalar(.045+travel*.27);
        ripple.material.opacity=.27*(1-travel);
      });
    }
    for(let i=Math.max(0,center-radius);i<=Math.min(this.total-1,center+radius);i++){
      if(!this.stages.has(i))this.stages.set(i,this.stage(i));
    }
    for(const [index,s] of this.stages){
      const visible=Math.abs(index-center)<=radius;
      s.group.visible=visible;
      if(!visible)continue;
      s.twig.forEach((g,j)=>{
        g.rotation.z=this.reduced?0:Math.sin(this.time*.86+index+j*.84)*.029;
        g.rotation.x=this.reduced?0:Math.cos(this.time*.61+index)*.018;
      });
      const time=this.time+index*.8, collected=this.claims.get(index);
      const age=collected===undefined?Infinity:this.time-collected;
      const active=age<.8;
      s.reward.visible=active || !this.collected.has(index+1);
      const bounce=active?Math.sin(age/.8*Math.PI):0;
      const angle=Math.sin(time*.67)*1.04;
      const preview=this.previews.get(index);
      const look=preview===undefined?0:Math.min(1,(this.time-preview)/.9);
      if(look===1)this.previews.delete(index);
      s.reward.rotation.y=angle*.78+.23+bounce*2.9 + (this.reduced ? 0 : look*look*(3-2*look)*TAU);
      const base=s.final?1.14:1.02;
      s.reward.position.y=base+Math.sin(time*1.95)*.14+bounce*1.35;
      s.reward.position.x=this.rewardX(index)+(selected===index+1?.075:0)*Math.sin(time*1.4);
      s.halo.material.opacity=s.reward.visible?.14+bounce*.25:0;
      s.glow.material.opacity=s.reward.visible?.25:0;
      s.reward.scale.setScalar((s.final?1.02:1)+bounce*.24);
      if(s.house && age<.8) {
        const progress=Math.min(1,age/.8);
        s.reward.position.x=.12;
        s.reward.position.z=tween(-.73,.81,1-(1-progress)**3);
      } else if(s.final) s.reward.position.z=.81;
      s.halo.position.copy(s.reward.position);
      if(s.house) s.house.userData.door.rotation.y=-bounce*1.1;
      if(s.camp)animateCamp(s.camp,this.time,this.reduced);
      if(s.house) s.house.userData.smoke.forEach((cloud,i)=>{
        const age=(i/10+this.time*.18)%1;
        cloud.position.set(.89+age*.85+Math.sin(i+time*.4)*age*.22,3.98+age*2.1,-.53-age*.17);
        cloud.material.opacity=Math.sin(age*Math.PI)*.48;
        cloud.scale.setScalar(.32+age*.89);
      });
    }
    const w=span*.58, coords=this.snow.geometry.attributes.position, t=this.time;
    const wrap=(v,m)=>((v%m)+m)%m;
    for(let i=0;i<coords.count;i++){
      const a=wrap(i*.618+t*(.041+i%4*.009)+Math.sin(t*.43+i*.27)*.024,1);
      coords.setXYZ(i,(a*2-1)*w,7-wrap(i*.384+t*(.104+i%7*.011),7),
        focus+(wrap(i*.339+t*.034,1)-.5)*(radius+1)*STEP*2);
    }
    coords.needsUpdate=true;
    const near=this.nearSnow.geometry.attributes.position;
    for(let i=0;i<170;i++){
      const a=wrap(i*.618+t*(.095+i%5*.018),1);
      const z=focus+(wrap(i*.731+t*.083,1)-.5)*(radius+1)*STEP*2;
      near.setXYZ(i,(a*2-1)*w,9-wrap(i*.69+t*(.43+i%7*.013),9),z);
    }
    near.needsUpdate=true;
    this.renderer.render(this.scene,this.camera);
    return span;
  }

  dispose() {
    this.scene.traverse(o=>{
      if(!sharedGeometry.has(o.geometry) && o.material!==this.m.prize)o.geometry?.dispose();
      if(o.material?.isSpriteMaterial)o.material.dispose();
    });
    for(const m of Object.values(this.m))m.dispose();
    for(const mats of this.boxM.values())mats.forEach(m=>m.dispose());
    for(const material of this.guestMaterials.values())material.dispose();
    for(const ink of this.amountArt.values()) {
      ink.map.dispose();
      ink.dispose();
    }
    this.snow.material.dispose();
    this.nearSnow.material.dispose();
    this.snowTex.dispose();this.iceTex.dispose();this.woodTex.dispose();this.glow.dispose();
    this.renderer.dispose();
    this.renderer.forceContextLoss();
  }
}
