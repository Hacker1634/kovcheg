import * as T from "./kovzone-renderer/three.module.min.js";
import {makeFir,prizeForCode,thinCoin} from "./road-home-art.js";

const STEP = 10;
const SLOPE = .79;
const COS = Math.sqrt(1-SLOPE*SLOPE);
export const roadX = level => Math.sin(level*.7-.25)*1.67 + Math.sin(level*.27)*.24;
const tween = (a,b,t) => a+(b-a)*t;
const materials = (color, options={}) => new T.MeshStandardMaterial({color,...options});
const boxGeometry=new T.BoxGeometry(1,1,1);
const coneGeometry=new T.ConeGeometry(1,1,8);
const quartzGeometry=new T.IcosahedronGeometry(1,0);
const orbGeometry=new T.IcosahedronGeometry(1,1);
const TAU=Math.PI*2;
const palette=[
  [0x29466c,0x88afcf,0xdbeaf7],
  [0x243f67,0x79a3cd,0xd8eefb],
  [0x393e68,0x91a9d8,0xe5edfc],
  [0x353c59,0x9caee0,0xecedfa],
  [0x283c62,0x84b9d1,0xe4eff7],
];
const biome = i => Math.min(4,Math.floor(i/6));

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
  if(kind==="trail"){
    for(let i=0;i<690;i++){
      const x=rng()*size,y=rng()*size;
      ctx.globalAlpha=.026+rng()*.09;
      ctx.fillStyle=i%4?"#4a6790":"#ffffff";
      ctx.beginPath();ctx.ellipse(x,y,1+rng()*3,.37+rng()*.81,rng()*Math.PI,0,TAU);ctx.fill();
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

function island(group, mat, level, r=5.8, depth=5.37, x=0, z=0) {
  const vertices=[], indices=[], uv=[], sides=22;
  const cuts=[[.78,-1.33],[1.08,-.50],[1.035,-.20],[.96,0]];
  for(let j=0;j<cuts.length;j++){
    const [scale,height]=cuts[j];
    for(let i=0;i<sides;i++){
      const a=i*TAU/sides, noise=1+Math.sin(i*2.7+level*.81)*.034+Math.cos(i*.81+level)*.10;
      const X=Math.cos(a)*r*noise*scale, Z=Math.sin(a)*depth*noise*scale;
      vertices.push(X,height+(j===2?Math.sin(i*2.1)*.065:0),Z);
      uv.push(X*.19,Z*.19);
      if(j){
        const k=(j-1)*sides+i,l=(j-1)*sides+(i+1)%sides;
        indices.push(k,l,k+sides,l,l+sides,k+sides);
      }
    }
  }
  vertices.push(0,.026,0);
  uv.push(0,0);
  for(let i=0;i<sides;i++)indices.push(3*sides+i,4*sides,3*sides+(i+1)%sides);
  const geo=new T.BufferGeometry();
  geo.setAttribute("position",new T.Float32BufferAttribute(vertices,3));
  geo.setAttribute("uv",new T.Float32BufferAttribute(uv,2));
  geo.setIndex(indices);
  geo.addGroup(0,sides*12,0);
  geo.addGroup(sides*12,sides*9,1);
  geo.computeVertexNormals();
  const deck=mesh(group,geo,mat,x,0,z);
  deck.castShadow=true;
  return deck;
}

function ribbon(z0,z1,width,y,mode="trail"){
  const n=Math.ceil((z1-z0)/.34),points=[],uv=[],faces=[],colors=[];
  const light=new T.Color(0xceddec), track=new T.Color(0x9db6cf), c=new T.Color();
  const band=7;
  for(let i=0;i<=n;i++){
    const z=tween(z0,z1,i/n),x=roadX(z/STEP)+.115*Math.sin(z*.55)+.10*Math.sin(z*1.05);
    const bend=width*(.91+.30*Math.sin(z*.37)+.15*Math.sin(z*.74));
    for(let j=0;j<band;j++){
      const t=2*j/(band-1)-1;
      const height=y-Math.abs(t)**2*.041+.011*Math.sin(z*2+j*.48);
      points.push(x+t*bend,height,z);
      uv.push(j/(band-1),z*.63);
      c.copy(light).lerp(track,mode==="trail"?(.92*(1-Math.abs(t)**2)):0);
      colors.push(c.r,c.g,c.b);
      if(i && j<band-1){
        const a=i*band+j;
        faces.push(a-band,a,a-band+1,a-band+1,a,a+1);
      }
    }
  }
  const g=new T.BufferGeometry();
  g.setAttribute("position",new T.Float32BufferAttribute(points,3));
  g.setAttribute("uv",new T.Float32BufferAttribute(uv,2));
  g.setAttribute("color",new T.Float32BufferAttribute(colors,3));
  g.setIndex(faces);g.computeVertexNormals();
  return g;
}

export class RoadHomeScene {
  constructor(canvas,total,rewards,prizes) {
    this.canvas=canvas;
    this.total=total;
    this.rewards=rewards;
    this.prizes=prizes;
    this.renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:false,powerPreference:"high-performance"});
    this.renderer.outputColorSpace=T.SRGBColorSpace;
    this.renderer.setClearColor(0x0d1529,1);
    this.renderer.toneMapping=T.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure=1.09;
    this.renderer.shadowMap.enabled=true;
    this.renderer.shadowMap.type=T.PCFSoftShadowMap;
    this.scene=new T.Scene();
    this.camera=new T.OrthographicCamera(-1,1,1,-1,.1,100);
    this.scene.add(new T.HemisphereLight(0xc0d9fc,0x33396d,2.0));
    this.sun=new T.DirectionalLight(0xb7d8ff,2.1);
    this.sun.castShadow=true;
    this.sun.shadow.mapSize.set(1024,1024);
    Object.assign(this.sun.shadow.camera,{left:-14,right:14,top:18,bottom:-18,near:1,far:65});
    this.sun.shadow.bias=-.00015;
    this.sun.shadow.normalBias=.018;
    this.scene.add(this.sun,this.sun.target);

    this.snowTex=texture("snow");
    this.trailTex=texture("trail");
    this.pines=[0,1,2,3,4].map(makeFir);
    this.woodTex=texture("wood");
    this.glow=atmosphere();
    this.m={
      fir:materials(0xffffff,{vertexColors:true,roughness:.90,side:T.DoubleSide}),
      prize:materials(0xffffff,{vertexColors:true,roughness:.46,metalness:.18}),
      ion:materials(0x398bd4,{metalness:.55,roughness:.31,emissive:0x194171,emissiveIntensity:.70}),
      pine:materials(0x55464e,{map:this.woodTex,roughness:.86}),
      wood:materials(0x8e6060,{map:this.woodTex,roughness:.75}),
      snow:materials(0xe2edff,{map:this.snowTex,roughness:.9}),
      route:materials(0xffffff,{roughness:.92,map:this.trailTex,vertexColors:true,transparent:true,opacity:.93}),
      print:materials(0xa6c0d8,{roughness:.96,transparent:true,opacity:.40,depthWrite:false}),
      ice:materials(0x2979a9,{roughness:.32,metalness:.26}),
      trim:materials(0xf8d4a0,{roughness:.48}),
      coal:materials(0x342c42,{roughness:.86}),
      glass:materials(0xf8ba71,{emissive:0xff9a32,emissiveIntensity:1.55,roughness:.35}),
      crystal:materials(0x82bded,{emissive:0x21498a,emissiveIntensity:.48,metalness:.33,roughness:.28}),
      river:materials(0x193955,{roughness:.44,metalness:.32}),
      gold:materials(0xffc15a,{metalness:.62,roughness:.25,emissive:0x8c4a0b,emissiveIntensity:.48}),
      chalk:materials(0xe4f6ff,{metalness:.18,roughness:.26,emissive:0x619cda,emissiveIntensity:.60}),
      fox:materials(0xca7255,{roughness:.87}),
      deer:materials(0x917573,{roughness:.9}),
    };
    this.islands=palette.map(([rock,ice,snow])=>[
      materials(ice,{roughness:.83,flatShading:true,vertexColors:false,side:T.DoubleSide}),
      materials(snow,{roughness:.91,map:this.snowTex,side:T.DoubleSide}),
      materials(rock,{roughness:.77,flatShading:true,side:T.DoubleSide}),
    ]);
    this.boxM=new Map();
    this.stages=new Map();
    this.claims=new Map();
    this.collected=new Set();
    this.time=0;
    this.reduced=matchMedia("(prefers-reduced-motion: reduce)").matches;
    this.originalDpr=Math.min(devicePixelRatio||1,matchMedia("(pointer:coarse)").matches?1.27:1.56);
    this.dpr=this.originalDpr;
    this.stressed=0;
    const world=STEP*total;
    this.floor=mesh(this.scene,boxGeometry,this.m.river,0,-1.72,world/2,120,.2,world+48);
    const drift=mesh(this.scene,ribbon(-4,world-6,1.04,.034,"bank"),this.m.snow,0,0,0);
    drift.receiveShadow=true;
    const path=mesh(this.scene,ribbon(-4,world-6,.48,.082),this.m.route,0,0,0);
    path.receiveShadow=true;
    path.renderOrder=1;
    this.setupWeather();
  }

  light(group,x,y,z,color=0xffb05c,scale=2.3) {
    const light=new T.Sprite(new T.SpriteMaterial({map:this.glow,color,transparent:true,
      opacity:.42,blending:T.AdditiveBlending,depthWrite:false}));
    light.scale.setScalar(scale);
    light.position.set(x,y,z);
    group.add(light);
    return light;
  }

  tree(group,x,z,size,tilt) {
    const g=new T.Group();
    g.position.set(x,0,z);
    g.rotation.y=tilt*6.2;
    group.add(g);
    block(g,this.m.pine,0,size*.35,0,size*.10,size*.7,size*.10);
    mesh(g,this.pines[Math.abs(Math.round(tilt*97))%this.pines.length],this.m.fir,
      0,0,0,size*.74,size*.80,size*.74).castShadow=true;
    return g;
  }

  cabin(group,x,z,size,final=false) {
    const house=new T.Group();
    house.position.set(x,0,z);
    house.scale.setScalar(size);
    house.rotation.y=final?-.25:.16;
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

  animal(g,kind,x,z) {
    const a=new T.Group();
    a.position.set(x,.04,z);
    a.rotation.y=kind==="fox"?-.9:1.4;
    g.add(a);
    const m=kind==="deer"?this.m.deer:kind==="fox"?this.m.fox:this.m.snow;
    const s=kind==="deer"?1.1:kind==="fox"?.64:.42;
    const height=kind==="deer"?1.03:.78;
    mesh(a,orbGeometry,m,0,s*height,0,s*.60,s*.38,s*.83);
    mesh(a,orbGeometry,m,0,s*(height+.24),-.69*s,s*.35,s*.34,s*.46);
    mesh(a,orbGeometry,this.m.coal,0,s*(height+.18),-1.08*s,s*.10,s*.08,s*.09);
    for(const side of [-1,1]) {
      for(const z of [-.44,.45]){
        const leg=block(a,m,side*s*.30,s*.42,z*s,s*.16,s*.81,s*.18);
        leg.rotation.x=z*.23;
      }
      const ear=mesh(a,coneGeometry,m,side*s*.23,s*(height+.61),-.62*s,s*.12,s*(kind==="deer"?.44:.42),s*.13);
      ear.rotation.z=side*.19;
      if(kind==="deer") {
        const horn=block(a,this.m.trim,side*s*.20,1.97*s,-.62*s,.075*s,.54*s,.08*s);
        horn.rotation.z=-side*.33;
        const tine=block(a,this.m.trim,side*s*.31,2.00*s,-.77*s,.07*s,.24*s,.07*s);
        tine.rotation.x=-.59;
      }
    }
    const tail=mesh(a,orbGeometry,kind==="deer"?this.m.snow:m,0,s*(height+.04),s*.72,s*.26,s*.24,s*.56);
    tail.rotation.x=-.29;
    if(kind==="fox")mesh(a,orbGeometry,this.m.snow,0,s*.97,s*1.08,s*.20,s*.19,s*.26);
  }

  bridge(g,i) {
    for(let n=0;n<10;n++) {
      const x=roadX(i+(2.32+n*.54)/STEP)-roadX(i);
      block(g,this.m.wood,x,.122,2.32+n*.54,2.77,.12,.49);
    }
    for(const side of [-1,1]){
      block(g,this.m.pine,side*1.43,.78,4.66,.08,.09,5.1).rotation.y=(roadX(i+.72)-roadX(i+.25))/5;
      for(const z of [2.4,4.65,7])block(g,this.m.pine,side*1.44,.42,z,.115,.80,.115);
    }
  }

  footprints(group,i,final) {
    const count=final?12:19;
    const marks=new T.InstancedMesh(orbGeometry,this.m.print,count);
    marks.renderOrder=2;
    const pose=new T.Object3D();
    for(let n=0;n<count;n++){
      const dz=-4.5+n*.465;
      const z=STEP*i+dz;
      const trail=roadX(z/STEP)-roadX(i)+.115*Math.sin(z*.55)+.10*Math.sin(z*1.05);
      const side=n%2===0?-1:1;
      pose.position.set(trail+side*(.128+Math.sin(z*1.2)*.021),.097,dz);
      pose.rotation.y=.20*side+Math.cos(z*.44)*.14;
      pose.scale.set(.088,.012,.153);
      pose.updateMatrix();
      marks.setMatrixAt(n,pose.matrix);
    }
    group.add(marks);
  }

  stage(i) {
    const group=new T.Group(), x=roadX(i), b=biome(i), final=i===this.total-1;
    group.position.set(x,0,i*STEP);
    this.scene.add(group);
    const tile=this.islands[b];
    island(group,tile,i,final?7.2:5.54+(i%3)*.74,5.52);
    this.footprints(group,i,final);
    const twig=[];
    for(const side of [-1,1]){
      const clear=final || (i===8 || i===20) && side===1;
      for(let k=0;k<(clear?2:4);k++){
        const offset=2.8+((i*3+k*5+side+1)%9)*.30;
        if(clear && side===1 && k===1)continue;
        const z=-3.6+k*2.25+(i%3)*.27;
        const size=.92+((i+k*7)%7)*.23+(b===0?.34:.0);
        const t=this.tree(group,side*offset,z,size,i*.15+k*.6);
        if(k===0)twig.push(t);
      }
    }
    if(i%3===0 || [5,11,17,23].includes(i)) {
      this.lantern(group,-1.84,1.16);
      this.lantern(group,1.94,-1.65,.83);
    }
    if([6,7,8,9,10,11].includes(i)) {
      island(group,[this.m.ice,this.m.ice],i,3.1,2.5,-8.4,1.48).position.y=-1.24;
      for(let k=0;k<4;k++){
        const shard=mesh(group,quartzGeometry,this.m.crystal,4.6+k*.41,.52,-3.15+k*.43,.21,.87+.11*k,.28);
        shard.rotation.z=.14+k*.15;
      }
      if(i%2===0)this.bridge(group,i);
    }
    if([12,13,14,15,16,17].includes(i)) {
      for(let k=0;k<4;k++){
        const ridge=mesh(group,quartzGeometry,tile[2],-5.8-k*.88,.12+(k%2)*.62,-3.5+k*1.64,1.31,1.8+(k%3)*.65,1.84);
        ridge.rotation.y=i+k*.7;
        mesh(group,quartzGeometry,this.m.snow,ridge.position.x,.83+(k%2)*.63,ridge.position.z,
          1.19,1.21+(k%3)*.58,1.65).rotation.y=ridge.rotation.y;
      }
    }
    if(i===3 || i===19 || i===22 || i===26)this.animal(group,["fox","deer","hare"][i%3],i%2===0?-3.8:3.5,.85);
    if(i===8 || i===20 || i===25) this.cabin(group,4.6,-.84,.77);
    const house=final?this.cabin(group,-.45,-2.14,1.42,true):null;
    const plinth=new T.TorusGeometry(.66,.024,7,48);
    const marker=mesh(group,plinth,final?this.m.gold:this.m.crystal,0,.112,final?1.75:0);
    marker.rotation.x=-Math.PI*.5;
    const glow=this.light(group,0,.34,final?1.75:0,final?0xf9bd76:0x58abfa,1.36);
    glow.material.opacity=.26;
    const reward=this.makeReward(this.rewards.get(i+1));
    group.add(reward);
    reward.position.set(0,final?1.65:1.15,final?1.96:0);
    return {group,twig,reward,house,final};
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

  claim(level){
    this.claims.set(level-1,this.time);
  }

  render({width,height,stride,scroll,lead,selected,dt}) {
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
    const focus=(scroll+height/2-lead)/stride*STEP;
    const right=span*.5, half=height*scale*.5;
    Object.assign(this.camera,{left:-right,right,top:half,bottom:-half});
    this.camera.position.set(0,38*SLOPE,focus+38*COS);
    this.camera.lookAt(0,0,focus);
    this.camera.updateProjectionMatrix();
    this.sun.position.set(-11,34,focus+9);
    this.sun.target.position.set(0,0,focus);
    const center=Math.round(focus/STEP), radius=Math.ceil(height/stride/2)+2;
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
      s.reward.rotation.y=angle+.22+bounce*2.9;
      const base=s.final?1.64:1.18;
      s.reward.position.y=base+Math.sin(time*1.95)*.14+bounce*1.35;
      s.reward.position.x=(selected===index+1?.16:0)*Math.sin(time*1.4);
      s.reward.scale.setScalar((s.final?1.18:1)+bounce*.24);
      if(s.house && age<.8) {
        const progress=Math.min(1,age/.8);
        s.reward.position.z=tween(.04,1.96,1-(1-progress)**3);
      } else if(s.final) s.reward.position.z=1.96;
      if(s.house) s.house.userData.door.rotation.y=-bounce*1.1;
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
      if(![boxGeometry,coneGeometry,quartzGeometry,orbGeometry,...this.pines].includes(o.geometry) && o.material!==this.m.prize)o.geometry?.dispose();
      if(o.material?.isSpriteMaterial)o.material.dispose();
    });
    for(const m of Object.values(this.m))m.dispose();
    for(const mats of [...this.islands,...this.boxM.values()])mats.forEach(m=>m.dispose());
    this.snow.material.dispose();
    this.nearSnow.material.dispose();
    this.pines.forEach(g=>g.dispose());
    this.snowTex.dispose();this.trailTex.dispose();this.woodTex.dispose();this.glow.dispose();
    this.renderer.dispose();
    this.renderer.forceContextLoss();
  }
}
