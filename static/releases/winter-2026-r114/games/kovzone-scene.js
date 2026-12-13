import * as T from "./kovzone-renderer/three.module.min.js";
import {clamp,groundHeight,landscapeMaterials,lerp,makeLandscape,radians} from "./kovzone-landscape.js";
import {launchBoat,animateLaunch} from "./kovzone-launch.js";
import {WardrobeRig,loadWardrobe} from "./kovzone-avatar.js";
import {loadWorldArt,cityStreets,disposeWorldArt} from "./kovzone-art.js";

const colors={spark:"#78acd7",vector:"#6bc1ab",surge:"#edbb82",horizon:"#ba9dd5",
  armor:"#79aecb",heavy:"#a093d6",ammo:"#e8ba71",med:"#7fd6a9"};
const PAINT={team0:"#2c687b",team1:"#886b4d",solo:["#657b73","#7c686b","#536b82","#8b765c"]};
const cyan=new T.Color("#9ee6ff");

function mat(color,roughness=.8,metalness=.08) {
  return new T.MeshStandardMaterial({color,roughness,metalness});
}
function piece(parent,geometry,material,x,y,z) {
  const mesh=new T.Mesh(geometry,material);
  mesh.position.set(x,y,z);mesh.castShadow=true;mesh.receiveShadow=true;parent.add(mesh);
  return mesh;
}
function box(parent,material,w,h,d,x,y,z) {
  return piece(parent,new T.BoxGeometry(w,h,d),material,x,y,z);
}
function pill(parent,material,rad,length,x,y,z) {
  return piece(parent,new T.CapsuleGeometry(rad,length,4,10),material,x,y,z);
}

function buggy() {
  const g=new T.Group(),shell=mat("#838c74",.46,.31),detail=mat("#2e3839",.76,.19);
  const seat=mat("#222627"),tyre=mat("#2c3132",.98,0),metal=mat("#8b9999",.47,.41);
  const lamp=new T.MeshStandardMaterial({color:"#e9d8b1",emissive:"#f6cf8b",emissiveIntensity:.6});
  box(g,detail,1.78,.29,3.58,0,.57,0);
  box(g,shell,1.81,.45,1.08,0,.88,-1.18);
  box(g,shell,1.71,.30,1.24,0,.83,1.10);
  for(const a of [-1,1]) {
    box(g,seat,.62,.22,.63,a*.42,.927,.17);
    box(g,seat,.61,.64,.20,a*.42,1.14,.47);
    box(g,lamp,.48,.16,.09,a*.57,.86,-1.745);
    for(const zz of [-1.035,1.035]) {
      const axle=new T.Group();
      axle.name=zz<0?"front":"rear";
      axle.position.set(a*.95,.41,zz);
      g.add(axle);
      const wheel=piece(axle,new T.CylinderGeometry(.40,.40,.28,20),tyre,0,0,0);
      wheel.rotation.z=Math.PI/2;
      const rim=piece(axle,new T.CylinderGeometry(.22,.22,.29,12),metal,0,0,0);
      rim.rotation.z=Math.PI/2;
      for(let i=0;i<3;i++) box(axle,detail,.03,.35,.035,a*.15,0,0).rotation.x=i*Math.PI/3;
    }
    for(const z of [-.57,.68])box(g,metal,.07,1.46,.07,a*.89,1.61,z);
    for(const y of [2.34])box(g,metal,.08,.065,1.38,a*.89,y,.055);
  }
  for(const z of [-.57,.68])box(g,metal,1.85,.076,.074,0,2.34,z);
  const wheel=piece(g,new T.TorusGeometry(.181,.025,8,24),seat,-.42,1.52,-.30);
  wheel.rotation.x=-.42;
  box(g,metal,.31,.033,.036,-.42,1.52,-.30);
  return g;
}

function canopy() {
  const group=new T.Group();
  const clothA=new T.MeshStandardMaterial({color:"#d69558",roughness:.89,side:T.DoubleSide});
  const clothB=new T.MeshStandardMaterial({color:"#cdd2c5",roughness:.9,side:T.DoubleSide});
  const width=2.85,depth=1.19,slices=12,rows=10;
  const positions=[],index=[];
  for(let j=0;j<=rows;j++)for(let i=0;i<=slices;i++) {
    const u=i/slices,v=j/rows,z=(v-.53)*2*depth;
    const x=(u-.5)*2*width*(.82+.18*Math.sin(v*Math.PI));
    const y=3.94+.55*Math.sin(Math.PI*u)+.44*Math.sin(Math.PI*v)-.095*Math.sin(i*.9)**2;
    positions.push(x,y,z);
  }
  const geo=new T.BufferGeometry();
  geo.setAttribute("position",new T.Float32BufferAttribute(positions,3));
  for(let i=0;i<slices;i++) {
    const start=index.length;
    for(let j=0;j<rows;j++) {
      const a=j*(slices+1)+i,b=a+slices+1;
      index.push(a,b,b+1,a,b+1,a+1);
    }
    geo.addGroup(start,index.length-start,i===3||i===8?1:0);
  }
  geo.setIndex(index);geo.computeVertexNormals();
  const top=piece(group,geo,[clothA,clothB],0,0,0);top.castShadow=false;
  const ropes=[];
  for(const a of [-1,1])for(const o of [0,2,4])for(const z of [0,rows]) {
    const i=(a<0?o:slices-o)+z*(slices+1);
    ropes.push(a*.24,1.32,0,...positions.slice(i*3,i*3+3));
  }
  const ropeGeo=new T.BufferGeometry();
  ropeGeo.setAttribute("position",new T.Float32BufferAttribute(ropes,3));
  group.add(new T.LineSegments(ropeGeo,new T.LineBasicMaterial({color:"#d3d6cb",transparent:true,opacity:.84})));
  return group;
}

function impulseTool() {
  const group=new T.Group(),casing=mat("#404a4d",.52,.39),edge=mat("#8c9b98",.55,.31);
  const accent=mat("#67a9b5",.36,.20);
  box(group,casing,.105,.114,.59,0,.004,-.07);
  box(group,casing,.083,.098,.24,0,-.026,.315);
  box(group,casing,.077,.139,.095,0,-.104,.091);
  const collar=piece(group,new T.CylinderGeometry(.036,.041,.18,12),edge,0,.016,-.407);
  collar.rotation.x=Math.PI/2;
  box(group,edge,.061,.044,.26,0,.071,-.163);
  box(group,accent,.111,.024,.24,0,.021,-.04);
  return group;
}

function runner(color,canopies) {
  const group=new T.Group(),jacket=mat(color),under=mat("#303b41"),fit=mat("#485254"),boots=mat("#2a3032");
  const skin=mat("#c2a087",.89,0),helmet=mat("#556065",.54,.26),visor=mat("#263947",.28,.32);
  pill(group,jacket,.248,.395,0,1.126,0).scale.set(1.18,1,.72);
  box(group,fit,.49,.13,.34,0,.754,.018);
  const head=pill(group,skin,.158,.075,0,1.55,-.025);
  head.scale.set(1,1,.98);
  const bucket=piece(group,new T.SphereGeometry(.183,16,10,0,Math.PI*2,0,Math.PI*.69),helmet,0,1.598,-.033);
  bucket.scale.set(1,1.10,1.05);
  const goggle=box(group,visor,.254,.074,.061,0,1.589,-.189);
  goggle.rotation.x=.07;
  const pack=pill(group,under,.165,.25,0,1.134,.18);
  pack.scale.set(1.12,1,.62);
  for(const a of [-1,1])box(group,under,.06,.49,.048,a*.161,1.114,-.167);
  const limbs={};
  for(const sign of [-1,1]) {
    const arm=new T.Group();arm.position.set(sign*.324,1.31,.006);
    pill(arm,jacket,.087,.206,0,-.143,0);
    pill(arm,fit,.066,.105,0,-.349,-.021);
    pill(arm,boots,.068,.037,0,-.441,-.032);
    group.add(arm);limbs[sign<0?"leftArm":"rightArm"]=arm;
    const leg=new T.Group();leg.position.set(sign*.127,.776,0);
    pill(leg,under,.104,.35,0,-.231,.009);
    pill(leg,fit,.086,.185,0,-.514,.018);
    box(leg,boots,.192,.13,.30,0,-.694,-.044);
    group.add(leg);limbs[sign<0?"leftLeg":"rightLeg"]=leg;
  }
  const parachute=canopies.clone();
  parachute.visible=false;group.add(parachute);
  const gear=impulseTool();
  gear.position.set(.14,1.13,-.35);
  gear.visible=false;group.add(gear);
  return {group,limbs,parachute,gear};
}

function lootModel(kind) {
  const g=new T.Group(),trim=mat("#555f5b"),status=mat(colors[kind]||"#c5dce3",.63,.11);
  if(kind==="armor"||kind==="heavy") {
    pill(g,status,.17,.17,0,.22,0).scale.set(1.15,1,.58);
    box(g,trim,.39,.10,.19,0,.26,.03);
  } else if(kind==="med") {
    box(g,mat("#e9dfc8"),.46,.24,.30,0,.135,0);
    box(g,status,.235,.027,.067,0,.26,0);
    box(g,status,.067,.028,.219,0,.26,0);
  } else if(kind==="ammo") {
    box(g,trim,.32,.16,.27,0,.105,0);
    for(const x of [-.10,0,.10])box(g,status,.052,.071,.18,x,.209,0);
  } else {
    box(g,trim,.55,.104,.088,-.042,.19,0);
    box(g,status,.34,.112,.101,-.043,.19,0);
    box(g,trim,.23,.055,.060,.265,.19,0);
    box(g,trim,.085,.17,.063,-.07,.11,0);
    if(kind==="horizon")box(g,status,.20,.057,.084,-.04,.286,0);
  }
  const ring=piece(g,new T.RingGeometry(.30,.34,32),new T.MeshBasicMaterial({
    color:colors[kind]||"#d9e0e0",transparent:true,opacity:.56,side:T.DoubleSide,depthWrite:false,
  }),0,.05,0);
  ring.rotation.x=-Math.PI/2;
  ring.castShadow=false;
  return g;
}

const zoneVertex=`
varying vec3 wall;
void main(){
 vec4 world=modelMatrix*vec4(position,1.0);wall=world.xyz;
 gl_Position=projectionMatrix*viewMatrix*world;
}`;
const zoneFragment=`
precision mediump float;
uniform float elapsed;
varying vec3 wall;
void main(){
 vec3 n=normalize(vec3(wall.x-cameraPosition.x,0.,wall.z-cameraPosition.z));
 float flicker=pow(.5+.5*sin(wall.y*1.3+elapsed*1.45),3.);
 float wave=.5+.5*sin((wall.x+wall.z)*.13+wall.y*.56-elapsed*1.84);
 float low=1.-smoothstep(1.4,18.,wall.y);
 float alpha=.085+flicker*.10+low*.16+wave*.045;
 alpha*=1.-smoothstep(55.,160.,distance(cameraPosition,wall))*.56;
 gl_FragColor=vec4(.32,.70,.96,alpha);
 #include <colorspace_fragment>
}`;

function damp(a,b,dt,strength=16) {
  return lerp(a,b,1-Math.exp(-dt*strength));
}

export class ZoneScene {
  constructor(canvas,world,onContextLost) {
    this.canvas=canvas;this.world=world;
    this.camera=new T.PerspectiveCamera(70,1,.11,790);
    this.scene=new T.Scene();
    this.scene.add(this.camera);
    this.hands=impulseTool();
    this.hands.visible=false;
    this.hands.scale.setScalar(.62);
    this.hands.position.set(.02,-.29,-.57);
    this.hands.traverse(p=>{p.castShadow=false;p.receiveShadow=false;});
    this.camera.add(this.hands);
    this.scene.fog=new T.FogExp2("#a4bed3",.0063);
    this.renderer=new T.WebGLRenderer({canvas,antialias:true,powerPreference:"high-performance",alpha:false});
    this.renderer.setClearColor("#b9ced8");
    this.renderer.toneMapping=T.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure=1.12;
    this.renderer.shadowMap.enabled=true;
    this.renderer.shadowMap.type=T.PCFSoftShadowMap;
    this.renderer.shadowMap.autoUpdate=false;
    this.renderer.outputColorSpace=T.SRGBColorSpace;
    this.onContextLost=onContextLost;
    this.canvas.addEventListener("webglcontextlost",onContextLost,{once:true});
    this.scene.add(new T.HemisphereLight("#cce6ff","#8e7962",1.05));
    const sun=new T.DirectionalLight("#ffdfa8",3.65);
    sun.position.set(-83,87,61);
    sun.target.position.set(0,0,0);
    sun.castShadow=true;
    const shadow=sun.shadow;
    shadow.mapSize.set(2048,2048);
    Object.assign(shadow.camera,{left:-54,right:54,top:54,bottom:-54,near:5,far:185});
    shadow.camera.updateProjectionMatrix();
    shadow.normalBias=.019;shadow.bias=-.000095;shadow.radius=2;
    this.lightDirection=new T.Vector3(-.62,.52,.37).normalize().multiplyScalar(82);
    this.shadowCenter=new T.Vector3(Infinity,0,Infinity);
    this.sun=sun;
    this.scene.add(sun,sun.target);
    const pending=[];
    const materials=landscapeMaterials(this.renderer,pending);
    this.textureReady=Promise.all(pending);
    this.landscape=makeLandscape(this.scene,world,materials);
    this.people=new Map();
    this.cameraBounds=[...world.walls,...world.objects].map(([x,z,w,d,lo,hi])=>
      new T.Box3(new T.Vector3(x-w/2,lo,z-d/2),new T.Vector3(x+w/2,hi,z+d/2)).expandByScalar(.16));
    this.cameraRay=new T.Ray();
    this.contactPoint=new T.Vector3();
    this.cameraGrid=new Map();
    const index=(bound,entry)=>{
      for(let x=Math.floor(bound.min.x/10);x<=Math.floor(bound.max.x/10);x++)
      for(let z=Math.floor(bound.min.z/10);z<=Math.floor(bound.max.z/10);z++){
        const key=x*128+z;
        if(!this.cameraGrid.has(key))this.cameraGrid.set(key,[]);
        this.cameraGrid.get(key).push(entry);
      }
    };
    for(const box of this.cameraBounds)index(box,box);
    for(const row of world.houses){
      const [x,z,w,d]=row;
      index({min:{x:x-w/2-1,z:z-d/2-1},max:{x:x+w/2+1,z:z+d/2+1}},row);
    }
    this.cameraNear=new Set();
    this.cameraHouses=[];
    this.boom=new T.Vector3();
    this.anchor=new T.Vector3();
    this.lookDirection=new T.Vector3();
    this.cameraOffset=new T.Vector3();
    this.buggies=new Map();
    this.drops=new Map();
    this.lootTypes=new Map();
    this.parachute=canopy();
    this.launch=launchBoat();
    this.launch.root.visible=false;this.scene.add(this.launch.root);
    this.vehicleTemplate=buggy();
    this.zone=new T.Mesh(new T.CylinderGeometry(1,1,66,96,1,true),new T.ShaderMaterial({
      vertexShader:zoneVertex,fragmentShader:zoneFragment,transparent:true,depthWrite:false,
      side:T.DoubleSide,uniforms:{elapsed:{value:0}},
    }));
    this.zone.visible=false;this.zone.renderOrder=5;this.scene.add(this.zone);
    this.sparks=[];
    this.aimAt=new T.Vector3();
    this.eye=new T.Vector3();
    this.position=new T.Vector3();
    this.lastView=null;
    this.width=this.height=0;
    this.resolution=1;
    this.userQuality=localStorage.getItem("kovzone.quality")||"auto";
    this.big=matchMedia("(pointer:fine)").matches;
    this.samples=0;this.cost=0;this.qualityClock=0;
    this.shadowAt=0;
    this.fixedScene=true;
    this.needsShadow=true;
    this.kick=0;
  }

  async prepare(signal){
    const r=this.renderer;
    const [textures]=await Promise.all([this.textureReady,this.loadArt()]);
    if(this.disposed||signal.aborted)return;
    if(!this.avatar||!this.environment||Number(this.canvas.dataset.assets)<6)
      throw Error("Не все модели острова загрузились. Повторите вход.");
    const frame=()=>new Promise(resolve=>requestAnimationFrame(resolve));
    for(let i=0;i<textures.length;i++){
      r.initTexture(textures[i]);
      if(i%5===4)await frame();
      if(this.disposed||signal.aborted)return;
    }
    const p={id:"preview",stage:"chute",x:0,y:2,z:0,yaw:0,pitch:0,vx:0,vy:0,vz:0,car:-1,wardrobe:{},team:0};
    const warm={time:24,flightDuration:22,players:[p],plane:[0,0,38,0],zone:[0,0,12],
      cars:[[0,2,.6,1,0,0,0,[]]],drops:Object.keys(colors).map((kind,i)=>[i,kind,i*.62-2,1,.65])};
    this.contacts(warm,p,.016,0);
    this.zone.visible=this.launch.root.visible=this.hands.visible=true;
    this.effect({kind:"fire",x:0,y:1,z:0,end:[0,1,1]});
    this.camera.position.set(0,4,9);this.camera.lookAt(0,2,0);
    r.shadowMap.enabled=this.userQuality!=="low";
    if(r.compileAsync)await r.compileAsync(this.scene,this.camera);
    else r.compile(this.scene,this.camera);
    if(this.disposed||signal.aborted)return;
    // Force real draws: compiling materials alone does not populate the shadow pass.
    r.setSize(256,144,false);
    this.width=this.height=0;
    this.updateSun(warm,p,0);
    r.render(this.scene,this.camera);
    await frame();
    if(this.disposed||signal.aborted)return;
    this.contacts({...warm,players:[],drops:[],cars:[]},p,.016,0);
    for(const car of this.buggies.values()){car.visible=false;car.resetPose=true;}
    for(const spark of this.sparks){this.scene.remove(spark.line);spark.line.geometry.dispose();spark.line.material.dispose();}
    this.sparks.length=0;
    this.draw(null,null,.016,0);
    await frame();
    this.cost=this.samples=this.qualityClock=0;
  }

  async loadArt() {
    const wardrobe=loadWardrobe().catch(error=>{console.warn("KOVZONE wardrobe",error);return null;});
    const [bundle,{art,environment,loaded}]=await Promise.all([wardrobe,loadWorldArt()]);
    if(this.disposed){
      disposeWorldArt(art);environment?.dispose();return;
    }
    if(bundle){
      const avatar=new WardrobeRig(bundle);
      try {
        avatar.geometry();
        this.avatar=avatar;
        // The match may have started while the wardrobe was still loading.
        // Remove temporary characters without disposing their shared canopy.
        for(const [id,obj] of this.people) {
          if(obj.ready)continue;
          obj.parachute.removeFromParent();
          obj.group.removeFromParent();
          const resources=new Set();
          obj.group.traverse(mesh=>{
            if(mesh.geometry)resources.add(mesh.geometry);
            if(mesh.material)resources.add(mesh.material);
          });
          for(const resource of resources)resource.dispose();
          this.people.delete(id);
        }
      } catch(error) {
        this.avatar=null;
        avatar.dispose();
        console.warn("KOVZONE wardrobe",error);
      }
    }
    this.art=art;
    cityStreets(this.scene,this.world,art);
    if(art.lights)this.landscape.streetFallback.visible=false;
    if(art.barriers)this.landscape.crateFallback.visible=false;
    if(environment){
      const generator=new T.PMREMGenerator(this.renderer);
      this.environment=generator.fromEquirectangular(environment);
      this.scene.environment=this.environment.texture;
      this.scene.environmentIntensity=.34;
      generator.dispose();environment.dispose();
    }
    this.canvas.dataset.assets=String(loaded+(this.avatar?1:0));
    this.needsShadow=true;
  }

  updateSun(battle,view,time) {
    const shadow=this.sun.shadow;
    const ground=view?.stage==="ground";
    const span=ground?(this.userQuality==="high"?39:32):view?60:72;
    const size=this.userQuality==="high"&&this.renderer.capabilities.maxTextureSize>=3072?3072:2048;
    if(shadow.mapSize.x!==size){
      shadow.map?.dispose();shadow.map=null;shadow.mapSize.setScalar(size);this.needsShadow=true;
    }
    if(shadow.camera.right!==span){
      Object.assign(shadow.camera,{left:-span,right:span,bottom:-span,top:span});
      shadow.camera.updateProjectionMatrix();this.needsShadow=true;
    }
    const snap=ground?5:14;
    const x=view?Math.round(view.x/snap)*snap:0,z=view?Math.round(view.z/snap)*snap:0;
    const changed=this.shadowCenter.x!==x||this.shadowCenter.z!==z;
    if(!changed&&!this.needsShadow&&time-this.shadowAt<(ground?.19:.82))return;
    this.shadowCenter.set(x,groundHeight(this.world,x,z)+2,z);
    this.sun.target.position.copy(this.shadowCenter);
    this.sun.position.copy(this.shadowCenter).add(this.lightDirection);
    this.renderer.shadowMap.needsUpdate=true;this.shadowAt=time;this.needsShadow=false;
  }

  setQuality(mode) {
    this.userQuality=mode;
    try{localStorage.setItem("kovzone.quality",mode);}catch(_){}
    this.resolution=1;
    this.width=0;
    this.needsShadow=true;
  }

  resize(dt) {
    this.samples++;this.cost+=Math.min(.08,dt);
    this.qualityClock+=dt;
    if(this.qualityClock>2.6&&this.userQuality==="auto") {
      const fps=this.samples/this.cost;
      const next=fps<42?Math.max(.76,this.resolution-.08):fps>56?Math.min(1,this.resolution+.04):this.resolution;
      if(next!==this.resolution){this.width=0;this.resolution=next;}
      this.samples=this.cost=this.qualityClock=0;
    }
    const w=this.canvas.clientWidth,h=this.canvas.clientHeight;
    if(!w||!h)return false;
    if(this.width!==w||this.height!==h) {
      this.width=w;this.height=h;
      const max=this.userQuality==="high"?2:this.userQuality==="low"?1:this.big?1.8:1.48;
      const limit=this.userQuality==="high"?2450000:this.big?1800000:Math.min(w,h)>=720?1640000:1180000;
      const ratio=Math.max(.62,Math.min(max,devicePixelRatio||1,Math.sqrt(limit/(w*h)))*this.resolution);
      this.renderer.setPixelRatio(ratio);
      this.renderer.setSize(w,h,false);
      this.camera.aspect=w/h;this.camera.updateProjectionMatrix();
    }
    return true;
  }

  contacts(battle,view,dt,instant) {
    const ready=new Set();
    for(const [id,x,y,z,yaw,speed] of battle.cars) {
      let car=this.buggies.get(id);
      if(!car) {
        car=this.vehicleTemplate.clone();
        car.position.set(x,y,z);
        car.rotation.order="YXZ";
        car.rotation.y=-yaw;
        car.axles=car.children.filter(part=>part.name==="front"||part.name==="rear");
        this.buggies.set(id,car);
        this.scene.add(car);
      }
      if(car.resetPose||car.position.distanceToSquared(this.position.set(x,y,z))>100){car.position.set(x,y,z);car.rotation.set(0,-yaw,0,"YXZ");car.resetPose=false;}
      car.visible=Math.hypot(x-view.x,z-view.z)<119;
      car.position.lerp(this.position.set(x,y,z),1-Math.exp(-dt*20));
      const turn=Math.atan2(Math.sin(-yaw-car.rotation.y),Math.cos(-yaw-car.rotation.y));
      car.rotation.y+=turn*(1-Math.exp(-dt*20));
      const height=(u,v)=>groundHeight(this.world,x+u*Math.cos(yaw)-v*Math.sin(yaw),z+u*Math.sin(yaw)+v*Math.cos(yaw));
      car.rotation.x=damp(car.rotation.x,Math.atan2(height(0,-1)-height(0,1),2),dt,13);
      car.rotation.z=damp(car.rotation.z,Math.atan2(height(1,0)-height(-1,0),2),dt,13);
      for(const axle of car.axles){
        axle.rotation.order="YXZ";
        axle.rotation.x-=speed*dt/.4;
        if(axle.name==="front") axle.rotation.y=damp(axle.rotation.y,-.48*(battle.cars.find(c=>c[0]===id)?.[8]||0),dt);
        const {x:u,z:v}=axle.position;
        const offset=height(u,v)-y+v*Math.sin(car.rotation.x)-u*Math.sin(car.rotation.z);
        axle.position.y=damp(axle.position.y,.41+clamp(offset,-.12,.12),dt);
      }
      car.updateMatrixWorld();
    }
    for(const p of battle.players) {
      const near=p.stage!=="out"&&p.stage!=="plane"&&Math.hypot(p.x-view.x,p.z-view.z)<81;
      if(!near)continue;
      let obj=this.people.get(p.id);
      if(!obj) {
        const tone=battle.duo ? (p.team===0?PAINT.team0:PAINT.team1) : PAINT.solo[(Number(p.id.slice(1))||0)%4];
        const skin=p.bot?{torso:["wardrobe_torso_henley","wardrobe_torso_jacket","wardrobe_torso_knit"][p.team%3],
          legs:"wardrobe_legs_cargo",feet:"wardrobe_feet_hiking"}:p.wardrobe;
        obj=this.avatar?this.avatar.create(skin,this.parachute,impulseTool()):runner(tone,this.parachute);
        obj.group.position.set(p.x,p.y,p.z);this.people.set(p.id,obj);this.scene.add(obj.group);
      }
      ready.add(p.id);
      obj.group.visible=!(p.id===view.id&&view.first);
      const target=p.id===view.id?view:p;
      this.position.set(target.x,target.y,target.z);
      if(p.id===view.id||obj.group.position.distanceToSquared(this.position)>144)obj.group.position.copy(this.position);
      else obj.group.position.lerp(this.position,1-Math.exp(-dt*19));
      const forward=-target.yaw;
      const delta=Math.atan2(Math.sin(forward-obj.group.rotation.y),Math.cos(forward-obj.group.rotation.y));
      obj.group.rotation.y+=delta*(1-Math.exp(-dt*20));
      const pose=obj.pose||obj.group;
      const seated=p.car>=0;
      const direction=obj.ready?-1:1;
      const limbs=obj.limbs;
      if(seated) {
        const car=this.buggies.get(p.car);
        const driver=battle.cars.find(c=>c[0]===p.car)?.[7]?.[0]===p.id;
        obj.group.position.set(driver?-.42:.42,obj.ready?.49:.40,.19).applyMatrix4(car.matrixWorld);
        obj.group.quaternion.copy(car.quaternion);
        if(obj.pose){obj.pose.rotation.set(0,0,0);obj.pose.position.set(0,0,0);obj.pose.scale.setScalar(1);}
        limbs.head?.rotation.set(0,0,0);
        for(const leg of [limbs.leftLeg,limbs.rightLeg])leg.rotation.set(1.43*direction,0,0);
        for(const arm of [limbs.leftArm,limbs.rightArm])arm.rotation.set((driver?1.03:.57)*direction,0,0);
        if(limbs.cape)limbs.cape.visible=false;
        obj.gear.visible=obj.parachute.visible=false;
        obj.riding=true;
        continue;
      }
      if(obj.riding) {
        obj.group.rotation.set(0,forward,0);
        obj.group.position.copy(this.position);
        obj.riding=false;
      }
      if(limbs.cape)limbs.cape.visible=true;
      const fall=p.stage==="fall",chute=p.stage==="chute",down=Boolean(p.knock);
      const speed=Math.hypot(p.vx,p.vz);
      const isGround=p.stage==="ground";
      const hop=isGround&&Math.abs(p.vy)>.35;
      const nowAir=fall||chute;
      if(obj.wasAir&&isGround)obj.landing=0;
      obj.wasAir=nowAir;
      obj.landing=(obj.landing??1)+dt;
      const t=clamp(obj.landing/.56,0,1);
      const flex=isGround&&!hop&&!down?Math.sin(Math.PI*Math.sqrt(t))**2:0;
      const speedRatio=clamp(speed/10,0,1);
      const bank=clamp(delta,-.55,.55);
      const wave=Math.sin(instant*3.1+p.x*.03);
      // Pitch around the hips rather than pushing the avatar through the ground.
      const tilt=fall?-1.14-.32*speedRatio:chute?.14:down?-.63:-.015-speed*.014-flex*.72;
      pose.rotation.x=damp(pose.rotation.x,tilt,dt,fall?6.8:12);
      pose.rotation.z=damp(pose.rotation.z,nowAir?bank*.61+.05*wave:0,dt,8);
      obj.parachute.visible=chute;
      obj.inflation=chute?Math.min(1,(obj.inflation||0)+dt/.46):0;
      if(obj.wing){
        const open=1-(1-obj.inflation)**3;
        obj.wing.rotation.set(chute?.053*wave+speed*.017:0,0,chute?bank*.4:0);
        obj.wing.scale.set(.16+.84*open,.49+.51*open,.25+.75*open);
      }
      obj.gear.visible=Boolean(p.weapon&&!down&&isGround);
      obj.gear.scale.z=p.weapon==="horizon"?1.24:p.weapon==="spark"?.61:1;
      obj.stride=(obj.stride||0)+dt*speed*2.15;
      const working=p.healing>0||p.helping||p.loading>0;
      obj.reach=damp(obj.reach||0,working?1:0,dt,12);
      if(obj.pose){
        const bob=isGround&&!hop?Math.abs(Math.sin(obj.stride))*Math.min(.052,speed*.009):0;
        pose.position.y=bob+.008*Math.sin(instant*3.1)+.84*(1-Math.cos(pose.rotation.x))-flex*.22;
        pose.position.z=-.84*Math.sin(pose.rotation.x);
        pose.scale.y=1-flex*.04;
        pose.rotation.x-=dt*(p.helping?4:0);
      }
      if(working)obj.gear.visible=false;
      const step=Math.sin(obj.stride),swing=step*clamp(speed*.16,0,.91);
      const stride=fall?-.54+wave*.13:chute?.32+wave*.08:hop?.48:swing*(1-flex)+flex*.96;
      limbs.leftLeg.rotation.x=damp(limbs.leftLeg.rotation.x,stride,dt,19);
      limbs.rightLeg.rotation.x=damp(limbs.rightLeg.rotation.x,fall?-.61-stride:chute?stride*.62:-stride+flex*.83,dt,19);
      const spread=(fall?1.32+wave*.07:chute?.42:.018+.54*flex)*(obj.ready?-1:1);
      limbs.leftArm.rotation.z=damp(limbs.leftArm.rotation.z,-spread,dt,16);
      limbs.rightArm.rotation.z=damp(limbs.rightArm.rotation.z,spread,dt,16);
      const lift=obj.ready?-1:1;
      limbs.leftArm.rotation.x=damp(limbs.leftArm.rotation.x, lift*(chute?-2.41:fall?-.18:p.weapon?-.56:-swing*.73),dt,16);
      limbs.rightArm.rotation.x=damp(limbs.rightArm.rotation.x,lift*(chute?-2.41:fall?-.29:p.weapon?-.78:swing*.73),dt,16);
      if(obj.reach>.01){
        const pulse=.15*Math.sin(instant*7);
        limbs.leftArm.rotation.x=lerp(limbs.leftArm.rotation.x,direction*(-1.08+pulse),obj.reach);
        limbs.rightArm.rotation.x=lerp(limbs.rightArm.rotation.x,direction*(-1.08-pulse),obj.reach);
      }
      if(limbs.head)limbs.head.rotation.x=damp(limbs.head.rotation.x,fall?.65:clamp(-target.pitch*.41,-.36,.36)+flex*.29,dt);
      if(limbs.cape)limbs.cape.rotation.x=damp(limbs.cape.rotation.x,clamp((fall?.12:chute?.34:speed*.045)+.035*Math.sin(instant*7),.008,.74),dt,11);
    }
    for(const [id,obj] of this.people)if(!ready.has(id))obj.group.visible=false;
    const seen=new Set();
    for(const [id,kind,x,z,y] of battle.drops) {
      seen.add(id);
      let model=this.drops.get(id);
      if(Math.abs(view.x-x)>65||Math.abs(view.z-z)>65){
        if(model)model.visible=false;
        continue;
      }
      if(!model) {
        if(!this.lootTypes.has(kind))this.lootTypes.set(kind,lootModel(kind));
        model=this.lootTypes.get(kind).clone();
        this.drops.set(id,model);this.scene.add(model);
      }
      model.visible=true;
      model.position.set(x,y+.029+Math.sin(instant*2+id)*.025,z);
      model.rotation.y=id*.82+instant*.45;
    }
    for(const [id,model] of this.drops)if(!seen.has(id)){this.scene.remove(model);this.drops.delete(id);}
  }

  effect(event) {
    if(event.kind!=="fire"||!event.end)return;
    const line=new T.Line(new T.BufferGeometry().setFromPoints([
      new T.Vector3(event.x,event.y+1.46,event.z),new T.Vector3(...event.end),
    ]),new T.LineBasicMaterial({color:"#ffddac",transparent:true,opacity:.78,depthWrite:false}));
    this.scene.add(line);
    this.sparks.push({line,life:.12});
  }

  updateCamera(battle,view,dt,instant) {
    if(!battle||!view) {
      const angle=.47+instant*.047;
      this.eye.set(-22+Math.sin(angle)*50,19.5+Math.sin(angle*.81)*4,14+Math.cos(angle)*49);
      this.aimAt.set(-10,.4,12);
      this.camera.fov=65;
    } else {
      const boarding=view.stage==="plane",air=view.stage==="fall"||view.stage==="chute";
      const riding=view.car>=0,car=riding&&battle.cars.find(c=>c[0]===view.car);
      const direct=view.stage==="ground"&&view.aim&&!riding&&!view.knock;
      const reset=this.lastView!==view.id;
      const yaw=car?car[4]:view.yaw;
      const sn=Math.sin(yaw),cs=Math.cos(yaw);
      const elevation=boarding?.71:riding?1.32:view.knock?.55:view.stage==="chute"?2.18:air?.97:1.42;
      const target=this.position.set(car?car[1]:view.x,(car?car[2]:view.y)+elevation,car?car[3]:view.z);
      const frame=this.anchor;
      if(reset||frame.distanceToSquared(target)>900)frame.copy(target);
      else {
        const y=frame.y;
        frame.lerp(target,1-Math.exp(-dt*(car?20:34)));
        frame.y=damp(y,target.y,dt,air?16:car?9:direct?34:14);
      }
      const tilt=boarding?.32:car?.32:view.stage==="fall"?clamp(.52-view.pitch,.15,1.14):
        air?clamp(.14-view.pitch,.07,1):clamp(-view.pitch,-1.23,1.35);
      const fit=boarding?clamp(.98/this.camera.aspect,1,1.85):1;
      const distance=direct?0:boarding?4*fit:riding?6.25:view.stage==="fall"?3.54:air?7.15:3.47;
      const side=direct?0:boarding?10.1*fit:riding?0:view.stage==="fall"?1.5:air?.46:.39;
      const behind=distance*Math.cos(tilt);
      const height=boarding?4.6*fit:Math.sin(tilt)*distance+(air||car||direct?0:.32);
      const off=this.cameraOffset.set(-sn*behind+cs*side,height,cs*behind+sn*side);
      if(reset){this.boom.copy(off);this.wallLimit=100;this.inside=false;}
      else this.boom.lerp(off,1-Math.exp(-dt*(boarding?9:riding?11:air?8:direct?26:19)));
      this.eye.copy(frame).add(this.boom);
      const look=this.position.set(sn*Math.cos(tilt),-Math.sin(tilt),-cs*Math.cos(tilt));
      if(boarding||air||riding)look.copy(this.boom).normalize().negate();
      if(reset)this.lookDirection.copy(look);
      else this.lookDirection.lerp(look,1-Math.exp(-dt*(boarding?9:air?12:riding?15:direct?45:24))).normalize();
      view.first=direct;
      if(view.stage!=="plane") {
        const ray=this.cameraRay;
        ray.origin.copy(frame);
        ray.direction.subVectors(this.eye,frame);
        let distance=ray.direction.length();
        if(distance>.001) {
          ray.direction.normalize();
          this.cameraNear.clear();this.cameraHouses.length=0;
          for(let x=Math.floor(Math.min(frame.x,this.eye.x)/10);x<=Math.floor(Math.max(frame.x,this.eye.x)/10);x++)
          for(let z=Math.floor(Math.min(frame.z,this.eye.z)/10);z<=Math.floor(Math.max(frame.z,this.eye.z)/10);z++){
            const objects=this.cameraGrid.get(x*128+z);
            if(objects)for(const obj of objects)this.cameraNear.add(obj);
          }
          for(const bound of this.cameraNear){
            if(Array.isArray(bound)){this.cameraHouses.push(bound);continue;}
            if(bound.containsPoint(frame)){distance=0;break;}
            if(ray.intersectBox(bound,this.contactPoint)) distance=Math.min(distance,Math.max(0,frame.distanceTo(this.contactPoint)-.03));
          }
          for(let t=.08;t<distance;t+=.11) {
            const {x,y,z}=ray.at(t,this.contactPoint);
            let stop=y<groundHeight(this.world,x,z)+.18;
            for(const [cx,cz,w,d,base,h,rise] of this.cameraHouses){
              if(Math.abs(x-cx)>w/2+.33||Math.abs(z-cz)>d/2+.38)continue;
              const roof=base+h+rise*(1-Math.abs(x-cx)/(w/2+.21));
              if(Math.abs(y-roof)<.2){stop=true;break;}
            }
            if(stop){distance=Math.max(0,t-.11);break;}
          }
          // Retract at once for solid surfaces, ease out with hysteresis at doorways.
          this.wallLimit=Math.min(distance,damp(this.wallLimit,distance,dt,8));
          ray.at(this.wallLimit,this.eye);
          this.inside=this.wallLimit<(this.inside?.87:.53);
          if(this.inside&&!riding)view.first=true;
        }
      }
      this.aimAt.copy(this.eye).addScaledVector(this.lookDirection,26);
      this.lastView=view.id;
      this.camera.fov=damp(this.camera.fov,direct?47:view.stage==="plane"?66:view.stage==="fall"?79:view.stage==="chute"?65:69,dt,15);
    }
    this.camera.position.copy(this.eye);
    if(this.recoil){this.kick=.135;this.recoil=false;}
    this.kick*=Math.exp(-14*dt);
    this.aimAt.y+=this.kick;
    this.camera.lookAt(this.aimAt);this.camera.updateProjectionMatrix();
    this.landscape.sky.position.copy(this.eye);
  }

  draw(battle,view,dt,time) {
    if(!battle)this.cost=this.samples=this.qualityClock=0;
    if(!this.resize(dt))return;
    const accent=this.userQuality==="low";
    this.updateCamera(battle,view,dt,time);
    this.hands.visible=Boolean(view?.first&&view.weapon);
    this.hands.position.y=-.29+this.kick*.21;
    this.landscape.ocean.material.uniforms.instant.value=time%3600;
    if(battle&&view) {
      this.contacts(battle,view,dt,time);
      const [px,pz,py,pyaw]=battle.plane;
      this.launch.root.visible=battle.time<battle.flightDuration+.40;
      this.launch.root.position.set(px,py,pz);this.launch.root.rotation.y=-pyaw;
      animateLaunch(this.launch,battle.renderTime??battle.time);
      this.zone.visible=battle.time>battle.flightDuration;
      this.zone.position.set(battle.zone[0],24,battle.zone[1]);this.zone.scale.set(battle.zone[2],1,battle.zone[2]);
      this.zone.material.uniforms.elapsed.value=time;
    } else {
      this.launch.root.visible=true;
      this.launch.root.position.set(-46+Math.sin(time*.11)*22,15,50+Math.sin(time*.091)*7);
      this.launch.root.rotation.y=-Math.PI/3;
      animateLaunch(this.launch,time,time===0);
      this.zone.visible=false;this.lastView=null;
      for(const obj of this.people.values())obj.group.visible=false;
      for(const obj of this.buggies.values())obj.visible=false;
      for(const obj of this.drops.values())obj.visible=false;
    }
    for(let i=this.sparks.length-1;i>=0;i--) {
      const spark=this.sparks[i];spark.life-=dt;
      if(spark.life<=0){
        this.scene.remove(spark.line);spark.line.geometry.dispose();spark.line.material.dispose();this.sparks.splice(i,1);
      }else spark.line.material.opacity=spark.life*6.4;
    }
    this.renderer.shadowMap.enabled=!accent;
    if(!accent)this.updateSun(battle,view,time);
    for(const obj of this.scene.children)obj.userData.cull?.(this.camera.position);
    this.renderer.render(this.scene,this.camera);
    this.canvas.dataset.draws=String(this.renderer.info.render.calls);
  }

  dispose() {
    this.disposed=true;
    this.canvas.removeEventListener("webglcontextlost",this.onContextLost);
    const geometries=new Set(),materials=new Set(),maps=new Set();
    const clean=(obj)=>{
      if(obj.geometry)geometries.add(obj.geometry);
      if(obj.material)for(const m of Array.isArray(obj.material)?obj.material:[obj.material])materials.add(m);
    };
    this.scene.traverse(clean);
    this.parachute.traverse(clean);
    this.vehicleTemplate.traverse(clean);
    for(const model of this.lootTypes.values())model.traverse(clean);
    for(const m of materials)for(const name of ["map","normalMap"])if(m[name])maps.add(m[name]);
    for(const value of [...geometries,...materials,...maps])value.dispose();
    this.avatar?.dispose();
    if(this.art)disposeWorldArt(this.art);
    this.environment?.dispose();
    this.sun.shadow.dispose();
    this.renderer.dispose();this.renderer.forceContextLoss();
  }
}
