import * as T from "./kovzone-renderer/three.module.min.js";
import {clamp,groundHeight,landscapeMaterials,lerp,makeLandscape,radians} from "./kovzone-landscape.js";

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

function aircraft() {
  const group=new T.Group();
  const hull=mat("#b5c8ce",.38,.4),blue=mat("#3d6173",.42,.32),trim=mat("#2f414b",.45,.44);
  const windows=mat("#234355",.26,.36);
  const body=piece(group,new T.CylinderGeometry(.96,1.2,9.7,24,5),hull,0,0,0);
  body.rotation.x=-Math.PI/2;
  const nose=piece(group,new T.SphereGeometry(1,22,12),hull,0,.01,-4.68);
  nose.scale.set(.985,.95,1.79);
  const tail=piece(group,new T.ConeGeometry(1.18,3.65,22),hull,0,.14,5.85);
  tail.rotation.x=Math.PI/2;
  const visor=piece(group,new T.SphereGeometry(1,20,10),windows,0,.46,-5.15);visor.scale.set(.88,.48,1.02);
  const wing=box(group,blue,19.7,.25,2.95,0,-.08,-.42);
  wing.rotation.z=.011;
  for(const sign of [-1,1]) {
    const tip=box(group,hull,2.27,.2,1.69,sign*9.6,.11,.21);tip.rotation.z=sign*.17;
    const jet=piece(group,new T.CylinderGeometry(.49,.58,2.4,16),trim,sign*4,-.38,-.65);jet.rotation.x=Math.PI/2;
    const ring=piece(group,new T.TorusGeometry(.404,.060,8,20),hull,sign*4,-.38,-1.88);ring.rotation.z=.23;
    box(group,blue,4.1,.16,1.67,sign*1.9,.68,5.01);
    for(let i=0;i<5;i++)box(group,windows,.045,.188,.374,sign*1.00,.29,i*.72-2.8);
  }
  const fin=box(group,blue,.17,2.36,1.4,0,1.1,5.0);fin.rotation.x=-.25;
  return group;
}

function buggy() {
  const g=new T.Group(),shell=mat("#838c74",.46,.31),detail=mat("#2e3839",.76,.19);
  const seat=mat("#222627"),tyre=mat("#2c3132",.98,0),metal=mat("#8b9999",.47,.41);
  const lamp=new T.MeshStandardMaterial({color:"#e9d8b1",emissive:"#f6cf8b",emissiveIntensity:.6});
  box(g,detail,1.78,.29,3.58,0,.57,0);
  box(g,shell,1.81,.45,1.08,0,.88,-1.18);
  box(g,shell,1.71,.30,1.24,0,.83,1.10);
  for(const a of [-1,1]) {
    box(g,seat,.62,.23,.63,a*.42,.96,.17);
    box(g,seat,.61,.64,.20,a*.42,1.14,.47);
    box(g,lamp,.48,.16,.09,a*.57,.86,-1.745);
    for(const zz of [-1.035,1.035]) {
      const wheel=piece(g,new T.CylinderGeometry(.40,.40,.28,20),tyre,a*.95,.425,zz);
      wheel.rotation.z=Math.PI/2;
      const rim=piece(g,new T.CylinderGeometry(.22,.22,.29,12),metal,a*.99,.425,zz);
      rim.rotation.z=Math.PI/2;
    }
    for(const z of [-.57,.68])box(g,metal,.07,.77,.07,a*.78,1.31,z);
    for(const y of [1.73])box(g,metal,.08,.065,1.38,a*.78,y,.055);
  }
  for(const z of [-.57,.68])box(g,metal,1.61,.076,.074,0,1.73,z);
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
    this.scene.fog=new T.FogExp2("#a8bbc2",.0076);
    this.renderer=new T.WebGLRenderer({canvas,antialias:true,powerPreference:"high-performance",alpha:false});
    this.renderer.setClearColor("#b9ced8");
    this.renderer.toneMapping=T.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure=1.17;
    this.renderer.shadowMap.enabled=true;
    this.renderer.shadowMap.type=T.PCFSoftShadowMap;
    this.renderer.shadowMap.autoUpdate=false;
    this.renderer.outputColorSpace=T.SRGBColorSpace;
    this.onContextLost=onContextLost;
    this.canvas.addEventListener("webglcontextlost",onContextLost,{once:true});
    this.scene.add(new T.HemisphereLight("#d5e4f2","#658268",2.0));
    const sun=new T.DirectionalLight("#ffe1b2",2.45);
    sun.position.set(-83,87,61);
    sun.target.position.set(0,0,0);
    sun.castShadow=true;
    const shadow=sun.shadow;
    shadow.mapSize.set(2048,2048);
    Object.assign(shadow.camera,{left:-99,right:99,top:105,bottom:-105,near:3,far:275});
    shadow.camera.updateProjectionMatrix();
    shadow.normalBias=.058;shadow.bias=-.00026;shadow.radius=2;
    this.sun=sun;
    this.scene.add(sun,sun.target);
    const materials=landscapeMaterials(this.renderer);
    this.landscape=makeLandscape(this.scene,world,materials);
    this.people=new Map();
    this.buggies=new Map();
    this.drops=new Map();
    this.lootTypes=new Map();
    this.parachute=canopy();
    this.plane=aircraft();this.plane.visible=false;this.scene.add(this.plane);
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
    if(this.qualityClock>2&&this.userQuality==="auto") {
      const fps=this.samples/this.cost;
      const next=fps<39?Math.max(.64,this.resolution-.13):fps>57?Math.min(1,this.resolution+.035):this.resolution;
      if(next!==this.resolution){this.width=0;this.resolution=next;}
      this.samples=this.cost=this.qualityClock=0;
    }
    const w=this.canvas.clientWidth,h=this.canvas.clientHeight;
    if(!w||!h)return false;
    if(this.width!==w||this.height!==h) {
      this.width=w;this.height=h;
      const max=this.userQuality==="high"?2:this.userQuality==="low"?1:this.big?1.8:1.48;
      const limit=this.big?1700000:1040000;
      const ratio=Math.max(.62,Math.min(max,devicePixelRatio||1,Math.sqrt(limit/(w*h)))*this.resolution);
      this.renderer.setPixelRatio(ratio);
      this.renderer.setSize(w,h,false);
      this.camera.aspect=w/h;this.camera.updateProjectionMatrix();
    }
    return true;
  }

  contacts(battle,view,dt,instant) {
    const ready=new Set();
    for(const p of battle.players) {
      const near=p.stage!=="out"&&p.stage!=="plane"&&p.car<0&&Math.hypot(p.x-view.x,p.z-view.z)<81;
      if(!near)continue;
      let obj=this.people.get(p.id);
      if(!obj) {
        const tone=battle.duo ? (p.team===0?PAINT.team0:PAINT.team1) : PAINT.solo[(Number(p.id.slice(1))||0)%4];
        obj=runner(tone,this.parachute);
        obj.group.position.set(p.x,p.y,p.z);this.people.set(p.id,obj);this.scene.add(obj.group);
      }
      ready.add(p.id);
      obj.group.visible=!(p.id===view.id&&view.first);
      const goals=[p.x,p.y,p.z];
      if(obj.group.position.distanceToSquared(this.position.set(...goals))>144)obj.group.position.copy(this.position);
      else obj.group.position.lerp(this.position,1-Math.exp(-dt*17));
      const forward=-p.yaw;
      let delta=(forward-obj.group.rotation.y)%(Math.PI*2);
      delta=(delta+Math.PI*3)%(Math.PI*2)-Math.PI;
      obj.group.rotation.y+=delta*Math.min(1,dt*14);
      obj.group.rotation.x=damp(obj.group.rotation.x,p.knock?-.71:p.stage==="fall"?-.60:0,dt);
      obj.parachute.visible=p.stage==="chute";
      obj.gear.visible=Boolean(p.weapon&&!p.knock&&p.stage==="ground");
      obj.gear.scale.z=p.weapon==="horizon"?1.24:p.weapon==="spark"?.61:1;
      const swing=Math.sin(instant*(p.knock?8:15)+Number(p.id.slice(1))*2)*clamp(Math.hypot(p.vx,p.vz)*.10,0,.80);
      const legs=p.stage==="fall"?.38:swing;
      obj.limbs.leftLeg.rotation.x=legs;
      obj.limbs.rightLeg.rotation.x=-legs;
      obj.limbs.leftArm.rotation.z=p.stage==="fall"?-.93:p.stage==="chute"?-.45:-.05;
      obj.limbs.rightArm.rotation.z=-obj.limbs.leftArm.rotation.z;
      obj.limbs.leftArm.rotation.x=p.stage==="chute"?-1.22:p.weapon?-.54:swing;
      obj.limbs.rightArm.rotation.x=p.stage==="chute"?-1.22:p.weapon?-.72:-swing;
    }
    for(const [id,obj] of this.people)if(!ready.has(id))obj.group.visible=false;
    for(const [id,x,y,z,yaw] of battle.cars) {
      let obj=this.buggies.get(id);
      if(!obj) {
        obj=this.vehicleTemplate.clone();obj.position.set(x,y,z);
        this.buggies.set(id,obj);this.scene.add(obj);
      }
      obj.visible=Math.hypot(x-view.x,z-view.z)<119;
      obj.position.lerp(this.position.set(x,y,z),1-Math.exp(-dt*15));
      obj.rotation.y=-yaw;
    }
    const seen=new Set();
    for(const [id,kind,x,z,y] of battle.drops) {
      seen.add(id);
      let model=this.drops.get(id);
      if(!model) {
        if(!this.lootTypes.has(kind))this.lootTypes.set(kind,lootModel(kind));
        model=this.lootTypes.get(kind).clone();
        this.drops.set(id,model);this.scene.add(model);
      }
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
      const s=Math.sin(view.yaw),c=Math.cos(view.yaw);
      const direct=view.stage==="ground"&&view.aim&&view.car<0&&!view.knock;
      view.first=direct;
      const high=view.stage==="plane"?9:view.stage==="fall"?2.6:view.stage==="chute"?2.2:view.car>=0?2.7:view.knock?1.08:1.2;
      const behind=view.stage==="plane"?17:view.stage==="chute"?6.5:view.stage==="fall"?5.3:view.car>=0?5.9:3.35;
      const elevation=view.stage==="plane"?1.0:view.knock?.48:1.48;
      const frame=new T.Vector3(view.x,view.y+elevation,view.z);
      const altitude=view.stage==="plane"?-.34:view.pitch;
      this.aimAt.set(frame.x+s*Math.cos(altitude)*26,frame.y+Math.sin(altitude)*26,frame.z-c*Math.cos(altitude)*26);
      const scale=direct?0:1;
      const goal=new T.Vector3(frame.x-s*behind*scale+c*.46*scale,frame.y+high*scale,
        frame.z+c*behind*scale+s*.46*scale);
      if(!direct&&view.stage==="ground"&&view.car<0) {
        for(let j=1;j<=7;j++) {
          const t=j/7,x=lerp(frame.x,goal.x,t),y=lerp(frame.y,goal.y,t),z=lerp(frame.z,goal.z,t);
          if(this.world.walls.some(([a,b,w,d,lo,hi])=>y>lo-.18&&y<hi+.22&&Math.abs(x-a)<w/2+.16&&Math.abs(z-b)<d/2+.16)) {
            goal.lerpVectors(frame,goal,Math.max(0,(j-1)/7));break;
          }
        }
      }
      if(this.lastView!==view.id||this.eye.distanceToSquared(goal)>460)this.eye.copy(goal);
      else this.eye.lerp(goal,1-Math.exp(-dt*(direct?28:23)));
      this.lastView=view.id;
      this.camera.fov=damp(this.camera.fov,direct?47:view.stage==="plane"?66:69,dt,15);
    }
    this.camera.position.copy(this.eye);
    if(this.recoil){this.kick=.135;this.recoil=false;}
    this.kick*=Math.exp(-14*dt);
    this.aimAt.y+=this.kick;
    this.camera.lookAt(this.aimAt);this.camera.updateProjectionMatrix();
    this.landscape.sky.position.copy(this.eye);
  }

  draw(battle,view,dt,time) {
    if(!this.resize(dt))return;
    const accent=this.userQuality==="low";
    this.updateCamera(battle,view,dt,time);
    this.hands.visible=Boolean(view?.first&&view.weapon);
    this.hands.position.y=-.29+this.kick*.21;
    this.landscape.ocean.material.uniforms.instant.value=time%3600;
    if(battle&&view) {
      this.contacts(battle,view,dt,time);
      const [px,pz,py,pyaw]=battle.plane;
      this.plane.visible=battle.time<19.5;
      this.plane.position.set(px,py,pz);this.plane.rotation.y=-pyaw;
      this.zone.visible=battle.time>19;
      this.zone.position.set(battle.zone[0],24,battle.zone[1]);this.zone.scale.set(battle.zone[2],1,battle.zone[2]);
      this.zone.material.uniforms.elapsed.value=time;
    } else {
      this.plane.visible=true;
      this.plane.position.set(-46+Math.sin(time*.11)*22,15,50+Math.sin(time*.091)*7);
      this.plane.rotation.y=-Math.PI/3;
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
    if(!accent&&(this.needsShadow||time-this.shadowAt>(battle?.phase==="ground"?.20:1.2))) {
      this.renderer.shadowMap.needsUpdate=true;this.shadowAt=time;this.needsShadow=false;
    }
    this.renderer.render(this.scene,this.camera);
    this.canvas.dataset.draws=String(this.renderer.info.render.calls);
  }

  dispose() {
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
    this.sun.shadow.dispose();
    this.renderer.dispose();this.renderer.forceContextLoss();
  }
}
