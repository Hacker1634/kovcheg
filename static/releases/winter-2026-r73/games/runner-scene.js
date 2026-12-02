import * as T from "./kovzone-renderer/three.module.min.js";
import {objects,ROW,LANES} from "./runner-engine.js";

const palette = [0xe14e52,0x297ea4,0x35a481,0x845dba,0xca8546];
const material = (color,opts={}) => new T.MeshStandardMaterial({color,...opts});
function box(root,w,h,d,m,x=0,y=0,z=0) {
  const mesh = new T.Mesh(new T.BoxGeometry(w,h,d),m);
  mesh.position.set(x,y,z);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  root.add(mesh);
  return mesh;
}
function texture(base, line, wood=false) {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 128;
  const ctx = canvas.getContext("2d");
  ctx.fillStyle = base;
  ctx.fillRect(0,0,128,128);
  let seed = 719;
  for (let i=0;i<1900;i++) {
    seed = Math.imul(seed,1664525)+1013904223 >>> 0;
    ctx.globalAlpha = .025+(seed&15)/115;
    ctx.fillStyle = seed&32768 ? line : "#ffffff";
    ctx.fillRect(seed&127,(seed>>>16)&127,wood?5+((seed>>>7)&31):1+(seed>>8&3),1+(seed>>10&1));
  }
  const map = new T.CanvasTexture(canvas);
  map.colorSpace = T.SRGBColorSpace;
  map.wrapS = map.wrapT = T.RepeatWrapping;
  map.anisotropy = 4;
  return map;
}

export class RunnerScene {
  constructor(canvas) {
    this.canvas = canvas;
    this.renderer = new T.WebGLRenderer({canvas,antialias:true,powerPreference:"high-performance"});
    this.renderer.outputColorSpace = T.SRGBColorSpace;
    this.renderer.toneMapping = T.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 1.15;
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = T.PCFSoftShadowMap;
    this.scene = new T.Scene();
    this.scene.background = new T.Color(0xc3deef);
    this.scene.fog = new T.FogExp2(0xc3deef,.016);
    this.camera = new T.PerspectiveCamera(54,1,.1,185);
    const sky = new T.Mesh(new T.SphereGeometry(160,20,12),new T.ShaderMaterial({
      side:T.BackSide,depthWrite:false,
      uniforms:{},
      vertexShader:"varying vec3 world; void main(){ world=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }",
      fragmentShader:"varying vec3 world; void main(){vec3 v=normalize(world); float h=smoothstep(-.075,.52,v.y); vec3 c=mix(vec3(.755,.861,.922),vec3(.31,.56,.81),h); float d=max(0.0,dot(v,normalize(vec3(-.48,.24,-1.0)))); c+=vec3(.32,.23,.10)*pow(d,24.0); c+=vec3(.38,.28,.14)*smoothstep(.9986,.9994,d); gl_FragColor=vec4(c,1.0); }"
    }));
    sky.renderOrder=-10;
    this.scene.add(sky);
    this.scene.add(new T.HemisphereLight(0xfff0e2,0x7daddc,2.1));
    const sun = new T.DirectionalLight(0xffe2c0,2.6);
    sun.position.set(-11,21,5);
    sun.castShadow = true;
    sun.shadow.mapSize.set(1024,1024);
    Object.assign(sun.shadow.camera,{left:-10,right:10,top:15,bottom:-14,near:.5,far:43});
    sun.shadow.normalBias = .035;
    this.scene.add(sun,sun.target);
    sun.target.position.z = -5;

    const snow = texture("#c1def0","#89b6d7");
    const wood = texture("#aa7159","#564339",true);
    const packed = snow.clone();
    packed.repeat.set(3,12);
    packed.needsUpdate = true;
    this.snow = material(0xe4f0ff,{map:snow,roughness:.89});
    this.ice = material(0xa6c9e6,{map:packed,bumpMap:packed,bumpScale:.036,roughness:.31,metalness:.07});
    this.wood = material(0xd2a68a,{map:wood,roughness:.72});
    this.fir = material(0x235d65,{flatShading:true});
    this.shine = material(0x7bdbff,{emissive:0x28a2e8,emissiveIntensity:.75,roughness:.23});
    this.chrome = material(0xd5effb,{roughness:.22,metalness:.55});
    this.gold = material(0xffd18a,{emissive:0xed833b,emissiveIntensity:.36,roughness:.36});
    this.red = material(0xcf3546,{roughness:.46});
    this.white = material(0xf6faff,{roughness:.77});
    this.coat = material(0x173958);
    this.skin = material(0xf1ba97);
    this.hair = material(0x302a31);
    this.giftMaterials = palette.map(c=>material(c,{roughness:.38}));
    this.track = new T.Group();
    this.scene.add(this.track);
    this.ground = box(this.scene,250,.22,186,this.snow,0,-.17,-65);
    this.ground.castShadow = false;
    this.road = box(this.scene,10.4,.15,111,this.ice,0,-.055,-42);
    this.road.castShadow = false;
    this.sets = Array.from({length:10},(_,i) => this.scenery(i));
    this.entities = new Map();
    this.pool = {};
    this.sled = new T.Group();
    this.scene.add(this.sled);
    this.basket = [];
    this.flights = [];
    this.groundGuides = this.guides();
    this.buildSled();
    this.setupWeather();
    this.time = 0;
    this.ratioChanged = true;
    this.slowFrames = 0;
    this.height = 0;
    this.cameraX = 0;
    this.dpr = Math.min(devicePixelRatio || 1,matchMedia("(pointer:coarse)").matches ? 1.25 : 1.6);
  }

  guides() {
    const mesh = new T.InstancedMesh(new T.BoxGeometry(.045,.018,1.22),this.white,72);
    mesh.receiveShadow = true;
    mesh.frustumCulled = false;
    this.scene.add(mesh);
    return mesh;
  }

  scenery(index) {
    const patch = new T.Group();
    const trunk = new T.InstancedMesh(new T.BoxGeometry(1,1,1),this.wood,8);
    const cone = new T.ConeGeometry(1,1,7);
    const bough = new T.InstancedMesh(cone,this.fir,24);
    const caps = new T.InstancedMesh(cone,this.snow,24);
    trunk.castShadow = bough.castShadow = true;
    const trunkMatrix = new T.Matrix4(), matrix = new T.Matrix4();
    let n=0;
    for (const sign of [-1,1]) {
      for (let k=0;k<4;k++,n++) {
        const jitter = ((index * 29 + k * 19 + (sign+1)*11)%23)/23;
        const x = sign*(6.35+jitter*10), z = -(k*3.5+jitter*1.6), size = 1.4+jitter*2;
        trunkMatrix.makeScale(.24,size*.75,.25).setPosition(x,size*.34,z);
        trunk.setMatrixAt(n,trunkMatrix);
        for (let ring=0;ring<3;ring++) {
          const radius = size*(.43-ring*.085);
          const y = size*(.67+ring*.36);
          matrix.makeScale(radius,size*.87,radius).setPosition(x,y,z);
          bough.setMatrixAt(n*3+ring,matrix);
          matrix.makeScale(radius*.84,size*.75,radius*.84).setPosition(x,y+size*.12,z);
          caps.setMatrixAt(n*3+ring,matrix);
        }
      }
      if (index % 2 === 0) {
        const x = 5.85*sign;
        box(patch,.15,2.1,.15,this.wood,x,1.05,-5);
        box(patch,.32,.38,.32,this.gold,x,2.12,-5);
        box(patch,.50,.08,.50,this.coat,x,2.36,-5);
        box(patch,.36,.10,.36,this.coat,x,1.9,-5);
      }
    }
    const drifts = new T.InstancedMesh(new T.IcosahedronGeometry(1,1),this.snow,6);
    for(let i=0;i<6;i++) {
      const side=i%2?1:-1;
      const x=side*(5.6+(i*2.9+index*.8)%4.4);
      matrix.makeScale(1.05+(i%3)*.51,.21+(i%3)*.13,1.9+(i%3)*.42)
        .setPosition(x,-.045,-i*2.1);
      drifts.setMatrixAt(i,matrix);
    }
    drifts.receiveShadow=true;
    patch.add(trunk,bough,caps,drifts);
    this.track.add(patch);
    return patch;
  }

  buildSled() {
    const sled = this.sled;
    for (const side of [-.61,.61]) {
      box(sled,.11,.08,2.75,this.chrome,side,.10,.12);
      const runner = new T.Mesh(new T.TorusGeometry(.24,.044,5,12,Math.PI*.65),this.chrome);
      runner.rotation.set(0,Math.PI/2,Math.PI);
      runner.position.set(side,.33,-1.23);
      sled.add(runner);
      for (const z of [-.65,.71]) box(sled,.12,.27,.12,this.red,side,.23,z);
    }
    for (let i=0;i<5;i++) box(sled,.245,.09,2.6,this.wood,(i-2)*.25,.36,.05);
    for (const x of [-.63,.63]) {
      for (const y of [.48,.63]) box(sled,.073,.105,1.05,this.wood,x,y,.81);
    }
    for (const z of [.29,1.35]) box(sled,1.29,.19,.075,this.wood,0,.59,z);
    for (let i=0;i<9;i++) {
      const gift = this.model("gift",i);
      gift.scale.setScalar(.60);
      gift.position.set((i%3-1)*.34,.53,.47+Math.floor(i/3)*.33);
      gift.visible = false;
      this.basket.push(gift);
      sled.add(gift);
    }
    this.rider = new T.Group();
    this.rider.position.z = -.55;
    sled.add(this.rider);
    box(this.rider,.58,.64,.34,this.coat,0,.83,0);
    box(this.rider,.58,.12,.39,this.red,0,1.14,0);
    const scarf = box(this.rider,.21,.08,.47,this.red,.2,1.11,.36);
    scarf.rotation.x = -.3;
    this.scarf = scarf;
    box(this.rider,.46,.43,.43,this.skin,0,1.39,-.02);
    box(this.rider,.47,.12,.45,this.hair,0,1.54,.01);
    box(this.rider,.48,.21,.13,this.hair,0,1.43,.17);
    box(this.rider,.53,.16,.50,this.red,0,1.66,0);
    box(this.rider,.55,.09,.52,this.white,0,1.59,0);
    for (const x of [-.17,.17]) {
      box(this.rider,.19,.19,.57,this.coat,x,.5,-.28);
      box(this.rider,.19,.17,.27,this.hair,x,.45,-.57);
    }
    this.arms = [-.36,.36].map(x => {
      const arm = box(this.rider,.16,.43,.16,this.coat,x,.91,-.14);
      arm.rotation.x = .58;
      box(this.rider,.16,.14,.16,this.red,x,.69,-.27);
      return arm;
    });
    this.booster = this.model("rocket");
    this.booster.rotation.x = -Math.PI/2;
    this.booster.position.set(0,.35,1.53);
    this.booster.visible = false;
    sled.add(this.booster);
    this.flame = new T.Mesh(new T.ConeGeometry(.22,1.35,12),new T.MeshBasicMaterial({color:0x8be4ff}));
    this.flame.rotation.x = Math.PI/2;
    this.flame.position.set(0,.35,2.5);
    this.flame.visible = false;
    sled.add(this.flame);
  }

  model(kind,variant=0) {
    const root = new T.Group();
    if (kind === "gift") {
      box(root,.49,.43,.45,this.giftMaterials[variant%palette.length]);
      box(root,.51,.06,.47,this.giftMaterials[variant%palette.length],0,.215,0);
      box(root,.105,.48,.46,this.gold);
      box(root,.50,.48,.081,this.gold);
      for (const x of [-.10,.10]) {
        const bow = new T.Mesh(new T.TorusGeometry(.09,.022,5,10),this.gold);
        bow.position.set(x,.28,0);
        bow.rotation.z = x;
        root.add(bow);
      }
    } else if (kind === "flake") {
      const center = new T.Mesh(new T.IcosahedronGeometry(.12,0),this.white);
      root.add(center);
      for (let i=0;i<6;i++) {
        const arm = new T.Group();
        root.add(arm);
        arm.rotation.z = i*Math.PI/3;
        box(arm,.078,.40,.078,this.shine,0,.20);
        for (const sign of [-1,1]) {
          const branch = box(arm,.057,.16,.06,this.white,sign*.057,.28);
          branch.rotation.z = -sign*.68;
        }
      }
    } else if (kind === "rocket") {
      const tube = new T.Mesh(new T.CylinderGeometry(.17,.18,.61,12),this.chrome);
      root.add(tube);
      const tip = new T.Mesh(new T.ConeGeometry(.18,.30,12),this.red);
      tip.position.y = .445;
      root.add(tip);
      box(root,.12,.45,.43,this.red,0,-.18);
      box(root,.43,.45,.12,this.red,0,-.18);
      const ring = new T.Mesh(new T.TorusGeometry(.18,.027,6,16),this.shine);
      ring.rotation.x = Math.PI/2;
      ring.position.y = -.31;
      root.add(ring);
    } else if (kind === "log") {
      const log = new T.Mesh(new T.CylinderGeometry(.29,.33,1.92,12),this.wood);
      log.rotation.z = Math.PI/2;
      log.castShadow = true;
      root.add(log);
      box(root,1.92,.17,.44,this.snow,0,.23,0);
    } else {
      for (const x of [-.84,.84]) box(root,.18,1.4,.18,this.wood,x,.52);
      for (const y of [.29,.88]) box(root,1.96,.21,.16,this.red,0,y,0);
      for (const x of [-.60,0,.60]) {
        box(root,.13,.21,.168,this.white,x,.88);
        box(root,.09,.11,.09,this.gold,x,1.04);
      }
      box(root,2.03,.07,.22,this.snow,0,1.02);
    }
    return root;
  }

  setupWeather() {
    const xyz = new Float32Array(270*3);
    for (let i=0;i<270;i++) {
      xyz[i*3] = ((i*97)%271)/271*45-22.5;
      xyz[i*3+1] = ((i*53)%271)/271*13+.2;
      xyz[i*3+2] = ((i*121)%271)/271*70-59;
    }
    const geo = new T.BufferGeometry();
    geo.setAttribute("position",new T.BufferAttribute(xyz,3));
    const points = new T.Points(geo,new T.PointsMaterial({color:0xffffff,size:.075,transparent:true,opacity:.75,depthWrite:false}));
    points.frustumCulled = false;
    const distant = new T.Group();
    const mountain = material(0x9caecc,{flatShading:true,roughness:1});
    for (let i=0;i<11;i++) {
      const height=11+(i*17%19), z=-115-(i*11%21);
      const peak = new T.Mesh(new T.ConeGeometry(12+(i*13%9),height,5),mountain);
      peak.position.set((i-5)*16,height*.34,z);
      peak.rotation.y=i*1.41;
      distant.add(peak);
    }
    this.scene.add(distant);
    this.snowfall = points;
    this.scene.add(points);
  }

  animatePickup(kind, state) {
    if (kind !== "gift" && kind !== "flake") return;
    if (kind === "gift" && state.gifts > 9) return;
    const mesh = this.model(kind,state.gifts-1);
    mesh.position.set(state.x*.006,.64,-.36);
    this.scene.add(mesh);
    this.flights.push({mesh,kind,slot:state.gifts-1,elapsed:0});
  }

  draw(state,seed,dt,distance,playerX,flakes) {
    const width = this.canvas.clientWidth, height = this.canvas.clientHeight;
    if (width === 0 || height === 0) return;
    this.slowFrames = dt > .027 ? Math.min(42,this.slowFrames+1) : Math.max(0,this.slowFrames-.28);
    if(this.slowFrames >= 42 && this.dpr>1) {
      this.dpr=Math.max(1,this.dpr-.20);
      this.ratioChanged=true;
      this.slowFrames=0;
    }
    if (this.ratioChanged || width !== this.width || height !== this.screenHeight) {
      this.ratioChanged=false;
      this.width = width;
      this.screenHeight = height;
      this.renderer.setPixelRatio(this.dpr);
      this.renderer.setSize(width,height,false);
      this.camera.aspect = width/height;
      this.camera.fov = width/height < .7 ? 61 : 54;
      this.camera.updateProjectionMatrix();
    }
    this.time += dt;
    this.road.material.map.offset.y = distance*.00013;
    const metres = distance*.006;
    const depth = 14;
    const offset = metres%depth;
    for (let i=0;i<this.sets.length;i++) this.sets[i].position.z = offset+(1-i)*depth;
    const matrix = new T.Matrix4();
    for (let i=0;i<72;i++) {
      matrix.makeTranslation(i%2?-1.44:1.44,.029,3+metres%2.3-Math.floor(i/2)*2.3);
      this.groundGuides.setMatrixAt(i,matrix);
    }
    this.groundGuides.instanceMatrix.needsUpdate = true;

    const alive = new Set();
    for (let row=Math.max(2,Math.floor(distance/ROW)-1);row<=Math.floor(distance/ROW)+13;row++) {
      for (const [kind,lane,at] of objects(seed,row)) {
        if (at<=distance || kind==="flake" && flakes>=25) continue;
        const id = kind+":"+lane+":"+at;
        alive.add(id);
        let mesh = this.entities.get(id);
        if (!mesh) {
          const skin = kind==="gift" ? row%palette.length : 0;
          const key = kind+":"+skin;
          mesh = this.pool[key]?.pop() || this.model(kind,skin);
          mesh.userData.key = key;
          this.entities.set(id,mesh);
          this.scene.add(mesh);
        }
        const obstacle = kind==="log" || kind==="barrier";
        mesh.position.set(LANES[lane]*.006,obstacle?.33:.71+Math.sin(this.time*3+row)*.11,-(at-distance)*.006);
        if (!obstacle) mesh.rotation.y = this.time*(kind==="flake"?1.65:1.1)+row*.7;
      }
    }
    for (const [id,mesh] of this.entities) {
      if (alive.has(id)) continue;
      this.entities.delete(id);
      this.scene.remove(mesh);
      (this.pool[mesh.userData.key] ||= []).push(mesh);
    }
    const boost = state.boost ? Math.min(1,(110-state.boost)/14,state.boost/18) : 0;
    const leap = state.jump ? Math.sin(state.jump/16*Math.PI)*1.36 : 0;
    const ease = 1-Math.exp(-dt*12);
    this.height += (leap+boost*2.7-this.height)*ease;
    const x = playerX*.006;
    this.sled.position.set(x,this.height+Math.sin(this.time*11)*.025,0);
    this.sled.rotation.z += (T.MathUtils.clamp((LANES[state.lane]*.006-x)*-.13,-.34,.34)-this.sled.rotation.z)*ease;
    this.sled.rotation.x = boost ? -.10+Math.sin(this.time*7)*.035 : Math.sin(this.time*9)*.018;
    this.rider.rotation.x = -boost*.20 + Math.sin(this.time*8)*.026;
    this.scarf.rotation.x = -.2+Math.sin(this.time*15)*.15;
    this.arms.forEach((arm,i)=>{arm.rotation.x=.58+Math.sin(this.time*9+i)*.08;});
    this.booster.visible = this.flame.visible = state.boost > 0;
    this.flame.scale.set(1+.15*Math.sin(this.time*24),boost*(1+.25*Math.sin(this.time*37))+.2,1);
    this.basket.forEach((item,i)=>{item.visible=i<state.gifts && !this.flights.some(f=>f.kind==="gift" && f.slot===i);});
    for (const flight of this.flights) {
      flight.elapsed += dt;
      const t = Math.min(1,flight.elapsed/.44);
      const slot = this.basket[flight.slot];
      const target = flight.kind==="gift" ? this.sled.localToWorld(slot.position.clone()) : new T.Vector3(x,1.8,0);
      flight.mesh.position.lerp(target,ease);
      flight.mesh.position.y += Math.sin(t*Math.PI)*dt*4;
      flight.mesh.rotation.y += dt*6;
      flight.mesh.scale.setScalar(1-t*(flight.kind==="gift"?.4:.9));
      if (t===1) {
        this.scene.remove(flight.mesh);
        flight.mesh.traverse(o=>o.geometry?.dispose());
      }
    }
    this.flights = this.flights.filter(f=>f.elapsed<.44);
    const flakesAttr = this.snowfall.geometry.attributes.position;
    for (let i=0;i<flakesAttr.count;i++) {
      const y = flakesAttr.getY(i)-dt*(.52+i%6*.14);
      const z = flakesAttr.getZ(i)+dt*(2+boost*6);
      flakesAttr.setXYZ(i,flakesAttr.getX(i)+Math.sin(this.time+i)*dt*.35,y<.03?13:y,z>11?-59:z);
    }
    flakesAttr.needsUpdate = true;

    const narrow = Math.max(0,.90-this.camera.aspect);
    this.cameraX += (x*(.58+narrow*.74)-this.cameraX)*(1-Math.exp(-dt*8));
    this.camera.position.set(this.cameraX,4.0+narrow*3.2+this.height*.48,6.6+narrow*6+boost*.7);
    this.camera.lookAt(this.cameraX*(.72+narrow*.42),.55+this.height*.42,-9.6);
    this.renderer.render(this.scene,this.camera);
  }

  dispose() {
    const clean = object => {
      object.geometry?.dispose();
      object.material?.map?.dispose();
      object.material?.dispose();
    };
    this.scene.traverse(clean);
    for (const group of Object.values(this.pool)) for (const mesh of group) mesh.traverse(clean);
    this.renderer.dispose();
    this.renderer.forceContextLoss();
  }
}
