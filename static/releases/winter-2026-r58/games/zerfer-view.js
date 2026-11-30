import * as T from "./kovzone-renderer/three.module.min.js";
import { RenderBudget } from "./render-budget.js";

const FRONT = new URL("../media/products/zerfer-duo-front.jpeg", import.meta.url);
const LENS = 33;
const POSE = { yaw: -.24, pitch: -.075 };
const PRINT = 600;
const WIDTH = 2.25;
const HEIGHT = 2.31;

// Contour of the photographed wrapper, from the upper seal to the lower seal.
const OUTLINE = [
  [7,1,598], [17,1,598], [40,3,596], [55,6,594],
  [70,14,589], [86,21,583], [106,24,573], [124,28,564], [163,36,561],
  [203,45,557], [245,55,553], [265,62,551], [285,73,549], [300,76,547],
  [318,71,545], [335,66,543], [385,63,537], [410,62,531], [432,60,517],
  [443,61,520], [455,63,532], [468,66,542], [480,60,550], [502,41,563],
  [520,30,572], [551,15,585], [565,8,592], [575,2,598], [588,2,598],
];
const smooth = T.MathUtils.smoothstep;
const mix = T.MathUtils.lerp;
const angle = (value) => Math.atan2(Math.sin(value), Math.cos(value));

function edgeAt(y) {
  const found = OUTLINE.findIndex(([row]) => row >= y);
  const index = found < 0 ? OUTLINE.length - 1 : found;
  const a = OUTLINE[Math.max(0,index-1)];
  const b = OUTLINE[index];
  const t = a===b ? 0 : (y-a[0])/(b[0]-a[0]);
  return [mix(a[1],b[1],t)+2.3,mix(a[2],b[2],t)-2.3];
}

function packageGeometry(front) {
  const nx=64,ny=132,positions=[],uvs=[],faces=[];
  for(let iy=0;iy<=ny;iy++) {
    const v=iy/ny;
    const row=mix(7,588,v);
    const [left,right]=edgeAt(row);
    for(let ix=0;ix<=nx;ix++) {
      const u=ix/nx, profile=2*u-1, side=Math.abs(profile);
      const arch=Math.sin(Math.PI*u);
      const y=row+arch*(7.1*(1-smooth(v,0,.081))-9.2*smooth(v,.942,1));
      const x=mix(left,right,u);
      const seal=Math.max(1-smooth(v,.045,.108),smooth(v,.907,.961));
      const edge=smooth(side,.59,1);
      const wall=Math.pow(Math.max(0,1-profile**2),.57);
      const puff=(1-seal)*wall;
      const weld=.013*Math.sin(4.2*profile+7.0*v)+.010*Math.sin(11*v-2.4*profile);
      const folds=.024*Math.sin(17*v+2.9*profile)+.011*Math.sin(35*v-5.8*profile);
      const crease= edge*(.027*Math.sin(v*22+side*10)+.012*Math.sin(v*65-profile*9));
      const crimp=seal*.0047*Math.cos((y+.38*profile)*2.28);
      const face=front ? .31 + .033*Math.sin(6.4*v+.95*profile) : .245 - .058*Math.sin(4.6*v-profile);
      const depth=.009+.014*seal+crimp+puff*(face+folds+crease);
      positions.push((x/PRINT-.5)*WIDTH,(.5-y/PRINT)*HEIGHT,weld+(front ? depth : -depth));
      uvs.push(x/PRINT,1-y/PRINT);
    }
  }
  for(let iy=0;iy<ny;iy++)for(let ix=0;ix<nx;ix++){
    const a=iy*(nx+1)+ix,b=a+1,c=a+(nx+1),d=c+1;
    if(front)faces.push(a,c,b,b,c,d);else faces.push(a,b,c,b,d,c);
  }
  const geometry=new T.BufferGeometry();
  geometry.setAttribute("position",new T.Float32BufferAttribute(positions,3));
  geometry.setAttribute("uv",new T.Float32BufferAttribute(uvs,2));
  geometry.setIndex(faces);geometry.computeVertexNormals();
  return {geometry,nx,ny};
}

function sealGeometry(front,back,nx,ny) {
  const ring=[];
  for(let i=0;i<=nx;i++)ring.push(i);
  for(let j=1;j<=ny;j++)ring.push(j*(nx+1)+nx);
  for(let i=nx-1;i>=0;i--)ring.push(ny*(nx+1)+i);
  for(let j=ny-1;j>0;j--)ring.push(j*(nx+1));
  const positions=[],idx=[];
  for(const i of ring)for(const vertices of [front,back]){
    positions.push(vertices.getX(i),vertices.getY(i),vertices.getZ(i));
  }
  for(let i=0;i<ring.length;i++){
    const a=i*2,b=((i+1)%ring.length)*2;
    idx.push(a,b,a+1,a+1,b,b+1);
  }
  const geometry=new T.BufferGeometry();
  geometry.setAttribute("position",new T.Float32BufferAttribute(positions,3));
  geometry.setIndex(idx);geometry.computeVertexNormals();
  return geometry;
}

function canvasTexture(width,height,draw) {
  const canvas=document.createElement("canvas");
  canvas.width=width;canvas.height=height;
  draw(canvas.getContext("2d"),width,height);
  const texture=new T.CanvasTexture(canvas);
  texture.colorSpace=T.SRGBColorSpace;
  return texture;
}

function reversePrint(photo) {
  return canvasTexture(1024,1024,(ctx,w,h)=>{
    // Back-facing UVs inherit the front contour, so only the print is mirrored.
    ctx.translate(w,0);ctx.scale(-1,1);ctx.scale(w/PRINT,h/PRINT);
    const base=ctx.createLinearGradient(0,0,600,570);
    base.addColorStop(0,"#081950");base.addColorStop(.4,"#123182");
    base.addColorStop(.68,"#153f98");base.addColorStop(1,"#06184d");
    ctx.fillStyle=base;ctx.fillRect(0,0,600,600);
    const sheen=ctx.createLinearGradient(0,0,600,0);
    sheen.addColorStop(0,"#b9d8ff2b");sheen.addColorStop(.19,"#b2ddff00");
    sheen.addColorStop(.72,"#9dd6ff12");sheen.addColorStop(1,"#b8dcff35");
    ctx.fillStyle=sheen;ctx.fillRect(0,0,600,600);
    ctx.strokeStyle="#7a9edb56";ctx.lineWidth=1.5;
    for(const top of [8,553])for(let i=0;i<14;i++){
      ctx.beginPath();ctx.moveTo(0,top+i*2.45);
      ctx.bezierCurveTo(180,top+4+i*2.45,400,top+6+i*2.45,600,top+i*2.45);ctx.stroke();
    }
    ctx.save();ctx.beginPath();ctx.ellipse(300,163,132,79,0,0,Math.PI*2);ctx.clip();
    ctx.drawImage(photo,159,83,282,169,168,84,264,158);ctx.restore();

    ctx.textAlign="center";ctx.fillStyle="#e7f4ff";
    ctx.font="750 29px system-ui,sans-serif";ctx.fillText("Маршмэллоу Duo",300,292);
    ctx.font="500 19px system-ui,sans-serif";ctx.fillStyle="#cae7ff";
    ctx.fillText("Клубника · ваниль",300,327);
    ctx.strokeStyle="#93c9ee70";ctx.lineWidth=2;ctx.beginPath();
    ctx.moveTo(144,348);ctx.lineTo(456,348);ctx.stroke();
    for(const [x,y,turn] of [[245,412,-.61],[331,446,.27],[369,395,.58]]){
      ctx.save();ctx.translate(x,y);ctx.rotate(turn);
      const candy=ctx.createLinearGradient(-34,0,35,0);
      candy.addColorStop(0,"#ff8ab7");candy.addColorStop(.4,"#ffa9cc");
      candy.addColorStop(.51,"#ffe4ec");candy.addColorStop(1,"#fff5f1");
      ctx.fillStyle=candy;ctx.beginPath();ctx.roundRect(-36,-19,72,38,18);ctx.fill();
      ctx.restore();
    }
    const seam=ctx.createLinearGradient(291,0,309,0);
    seam.addColorStop(0,"#06174e00");seam.addColorStop(.43,"#0b1e4682");
    seam.addColorStop(.52,"#d5e7ff57");seam.addColorStop(1,"#0b1e4600");
    ctx.fillStyle=seam;ctx.fillRect(291,62,18,487);
    ctx.fillStyle="#c0d9f860";ctx.fillRect(300,68,1,478);
  });
}

function cutHanger(shader) {
  shader.fragmentShader=shader.fragmentShader.replace("#include <alphatest_fragment>",[
    "#include <alphatest_fragment>",
    "vec2 printPoint = vec2(vMapUv.x, 1. - vMapUv.y) * 600.;",
    "vec2 slot = abs(printPoint - vec2(302.5,45.3)) - vec2(44.5,3.7);",
    "float slit = length(max(slot,0.)) + min(max(slot.x,slot.y),0.) - 4.;",
    "float neck = length((printPoint - vec2(301.6,38.4))/vec2(11.5,7.1));",
    "if(slit<0. || neck<1.) discard;",
  ].join("\n"));
}

function wrapMaterial(texture,front) {
  const material=new T.MeshPhysicalMaterial({
    map:texture,roughness:front?.39:.44,metalness:.045,
    clearcoat:.74,clearcoatRoughness:.26,
    specularIntensity:.61,envMapIntensity:.69,dithering:true,
  });
  material.onBeforeCompile=cutHanger;
  return material;
}

function studio(renderer) {
  const capture=canvasTexture(512,256,(ctx,w,h)=>{
    ctx.fillStyle="#5a6480";ctx.fillRect(0,0,w,h);
    for(const [x,y,rx,ry,tint] of [[76,92,53,42,"#fbfdff"],[406,104,35,56,"#e4edff"],[245,34,79,40,"#f2e7ff"]]){
      ctx.save();ctx.translate(x,y);ctx.scale(rx,ry);
      const light=ctx.createRadialGradient(0,0,.3,0,0,1);
      light.addColorStop(0,tint);light.addColorStop(.79,tint);light.addColorStop(1,tint+"00");
      ctx.fillStyle=light;ctx.fillRect(-1,-1,2,2);ctx.restore();
    }
  });
  capture.mapping=T.EquirectangularReflectionMapping;
  const generator=new T.PMREMGenerator(renderer);
  const result=generator.fromEquirectangular(capture);
  generator.dispose();capture.dispose();
  return result;
}

async function makePack(renderer) {
  const photo=await new T.TextureLoader().loadAsync(FRONT.href);
  const reverse=reversePrint(photo.image);
  for(const texture of [photo,reverse]) {
    texture.colorSpace=T.SRGBColorSpace;
    texture.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy());
    texture.minFilter=T.LinearMipmapLinearFilter;
  }
  const front=packageGeometry(true),back=packageGeometry(false);
  const edge=sealGeometry(front.geometry.attributes.position,back.geometry.attributes.position,front.nx,front.ny);
  const shell=new T.Group();
  shell.add(new T.Mesh(front.geometry,wrapMaterial(photo,true)));
  shell.add(new T.Mesh(back.geometry,wrapMaterial(reverse,false)));
  shell.add(new T.Mesh(edge,new T.MeshPhysicalMaterial({
    color:"#10246a",roughness:.32,metalness:.18,clearcoat:.65,side:T.DoubleSide,
  })));
  return shell;
}

function releasePack(pack) {
  for(const part of pack.children){
    part.geometry.dispose();part.material.map?.dispose();part.material.dispose();
  }
}

export function mountZerferView(host,{reduceMotion=false}={}) {
  if(!host?.isConnected)return;
  const canvas=document.createElement("canvas");
  canvas.setAttribute("aria-hidden","true");host.append(canvas);
  let renderer;
  try {
    renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true,powerPreference:"default"});
  } catch (_) {
    canvas.remove();return;
  }
  renderer.outputColorSpace=T.SRGBColorSpace;
  renderer.toneMapping=T.NeutralToneMapping;
  renderer.toneMappingExposure=1;
  renderer.setClearColor(0,0);

  const scene=new T.Scene(),pivot=new T.Group();
  const camera=new T.PerspectiveCamera(LENS,1,.1,30);
  let light;
  try {
    light = studio(renderer);
  } catch (error) {
    renderer.dispose();
    renderer.forceContextLoss();
    canvas.remove();
    throw error;
  }
  scene.environment=light.texture;
  scene.add(pivot,new T.HemisphereLight("#eff6ff","#a3a6c6",1.43));
  const key=new T.DirectionalLight("#fbf9ff",1.34);
  key.position.set(-2.8,3.6,4.3);scene.add(key);
  const fill=new T.DirectionalLight("#dbe9ff",.7);
  fill.position.set(3,1,-3);scene.add(fill);

  const motion=!reduceMotion&&!matchMedia("(prefers-reduced-motion: reduce)").matches;
  const budget=new RenderBudget(matchMedia("(pointer: coarse)").matches);
  const controls=new AbortController(),{signal}=controls;
  let frame=0,stamp=0,lastWidth=0,lastHeight=0,pack,drag,previousLost=false;
  let {yaw,pitch}=POSE;
  let targetYaw=yaw,targetPitch=pitch;
  const schedule=()=>{if(pack&&!frame&&!signal.aborted)frame=requestAnimationFrame(draw);};
  const resize=new ResizeObserver(schedule);
  const surface=host.closest(".modal")||host;
  const detached=new MutationObserver(()=>{if(!host.isConnected)dispose();});
  detached.observe(surface.parentNode,{childList:true,subtree:true});
  resize.observe(host);

  function draw(now) {
    frame=0;
    if(previousLost)return;
    const width=host.clientWidth,height=host.clientHeight;
    if(!width||!height)return;
    const dt=Math.min(.06,Math.max(.001,(now-(stamp||now-16))/1000));
    stamp=now;
    if(budget.observe(dt,dt<.045)||width!==lastWidth||height!==lastHeight) {
      lastWidth=width;lastHeight=height;
      camera.aspect=width/height;
      const tan=Math.tan(T.MathUtils.degToRad(LENS*.5));
      camera.position.set(0,.02,Math.max(4.46,1.21/(tan*camera.aspect)+.55));
      camera.updateProjectionMatrix();
      renderer.setPixelRatio(budget.ratio(width,height,devicePixelRatio,2,660000));
      renderer.setSize(width,height,false);
    }
    const ease=motion?1-Math.exp(-dt*18):1;
    yaw+=angle(targetYaw-yaw)*ease;
    pitch=mix(pitch,targetPitch,ease);
    pivot.rotation.set(pitch,yaw,0,"YXZ");
    renderer.render(scene,camera);
    host.classList.add("is-live");
    if(Math.abs(angle(targetYaw-yaw))>.001||Math.abs(targetPitch-pitch)>.001)schedule();
  }

  function dispose() {
    if(signal.aborted)return;
    controls.abort();resize.disconnect();detached.disconnect();cancelAnimationFrame(frame);
    if(pack)releasePack(pack);
    light.dispose();renderer.dispose();
    renderer.forceContextLoss();
  }

  host.addEventListener("pointerdown",event=>{
    if(!pack||drag||event.button!==0)return;
    drag={id:event.pointerId,x:event.clientX,y:event.clientY,yaw:targetYaw,pitch:targetPitch};
    try{host.setPointerCapture(event.pointerId);}catch(_){}
    host.classList.add("is-dragging");
  },{signal});
  host.addEventListener("pointermove",event=>{
    if(drag?.id!==event.pointerId)return;
    const unit=4.2/Math.max(150,Math.min(host.clientWidth,host.clientHeight));
    targetYaw=angle(drag.yaw+(event.clientX-drag.x)*unit);
    targetPitch=T.MathUtils.clamp(drag.pitch+(event.clientY-drag.y)*unit,-1.12,1.12);
    schedule();
  },{signal});
  for(const name of ["pointerup","pointercancel","lostpointercapture"])host.addEventListener(name,event=>{
    if(drag?.id!==event.pointerId)return;
    drag=null;host.classList.remove("is-dragging");
  },{signal});
  host.addEventListener("keydown",event=>{
    if(!pack)return;
    const direction={ArrowLeft:[-.29,0],ArrowRight:[.29,0],ArrowUp:[0,-.25],ArrowDown:[0,.25]}[event.key];
    if(event.key==="Home"){targetYaw=POSE.yaw;targetPitch=POSE.pitch;}
    else if(direction){
      targetYaw=angle(targetYaw+direction[0]);
      targetPitch=T.MathUtils.clamp(targetPitch+direction[1],-1.12,1.12);
    }else return;
    event.preventDefault();schedule();
  },{signal});
  canvas.addEventListener("webglcontextlost",event=>{
    event.preventDefault();previousLost=true;host.classList.remove("is-live");
  },{signal});
  canvas.addEventListener("webglcontextrestored",()=>{
    previousLost=false;lastWidth=0;schedule();
  },{signal});

  makePack(renderer).then(model=>{
    if(signal.aborted||!host.isConnected){releasePack(model);dispose();return;}
    pack=model;pivot.add(pack);host.tabIndex=0;schedule();
  }).catch(error=>{
    console.warn("3D-упаковка Zerfer недоступна",error);
    host.classList.remove("is-live");canvas.remove();dispose();
  });
}
