import * as T from "./kovzone-renderer/three.module.min.js";
import { RenderBudget } from "./render-budget.js";
import { springStep } from "./kovbox-view.js";
import { readStaticBytes } from "../startup-assets.js";

const LENS = 33;
const POSE = { yaw: -.24, pitch: -.075 };
const AXES = ["yaw", "pitch"];
const smooth = T.MathUtils.smoothstep;
const mix = T.MathUtils.lerp;
const angle = (value) => Math.atan2(Math.sin(value), Math.cos(value));

function edgeAt(outline, y) {
  const found = outline.findIndex(([row]) => row >= y);
  const index = found < 0 ? outline.length - 1 : found;
  const a=outline[Math.max(0,index-1)],b=outline[index];
  const t=a===b?0:(y-a[0])/(b[0]-a[0]);
  return [mix(a[1],b[1],t),mix(a[2],b[2],t)];
}

function packageGeometry(front,model) {
  const {print,pixels,form,width,height,depth,curvedSeals}=model;
  const top=print[0][0],bottom=print[print.length-1][0];
  const maxWidth=Math.max(...print.map(([y,a,b])=>b-a));
  const center=(Math.min(...print.map(row=>row[1]))+Math.max(...print.map(row=>row[2])))/2;
  const nx=56,ny=80,positions=[],uvs=[],faces=[];
  for(let iy=0;iy<=ny;iy++) {
    const v=iy/ny,row=mix(top,bottom,v);
    const [left,right]=edgeAt(print,row);
    for(let ix=0;ix<=nx;ix++) {
      const u=ix/nx,profile=2*u-1,side=Math.abs(profile);
      const arch=Math.sin(Math.PI*u);
      const curve=curvedSeals?7.1*(1-smooth(v,0,.10))-9.2*smooth(v,.92,1):0;
      const y=row+arch*curve;
      const x=mix(left,right,u);
      let z;
      if(form==="carton"){
        const rim=smooth(side,.965,1)+smooth(Math.abs(2*v-1),.96,1);
        z=(front?1:-1)*(depth/2-Math.min(1,rim)*.018);
      }else{
        const horizontal=form==="horizontal";
        const seal=horizontal?smooth(side,.86,.995):
          Math.max(1-smooth(v,.047,.139),smooth(v,.875,.967));
        const wall=Math.pow(Math.max(0,1-profile**2),horizontal?.40:.60);
        const heightFalloff=horizontal?Math.pow(Math.max(0,1-(v*2-1)**2),.55):1;
        const fill=wall*heightFalloff*(1-seal);
        const weight=.88+.14*Math.exp(-((v-.57)**2)/.059);
        const swell=(.026*Math.sin(17*v+2.9*profile)+.016*Math.sin(28*v-4.1*profile))*weight;
        const fold=smooth(side,.59,1)*(.031*Math.sin(v*26+profile*10)+.012*Math.sin(v*59-profile*8));
        const seam=front?0:.009*Math.exp(-(profile**2)/.00026)*(1-seal);
        const crimp=seal*.0039*Math.cos((horizontal?x:y)*2.1);
        const dist=.009+.012*seal+crimp+fill*(depth*(front?.55:.45)*weight+swell+fold)+seam;
        z=.011*Math.sin(profile*4.1+v*7.5)+(front?dist:-dist);
      }
      positions.push((x-center)*width/maxWidth,(.5-(y-top)/(bottom-top))*height,z);
      uvs.push(x/pixels,1-y/pixels);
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

function closePrintedSlot(shader,model) {
  const {box,neck,sampleX,spread}=model.closedSlot;
  const number=value=>value.toFixed(3);
  const vec=values=>"vec2("+values.map(number).join(",")+")";
  shader.fragmentShader=shader.fragmentShader.replace("#include <map_fragment>",[
    "#include <map_fragment>",
    "vec2 pixel = vec2(vMapUv.x, 1. - vMapUv.y) * "+number(model.pixels)+";",
    "vec2 slot = abs(pixel - "+vec(box.slice(0,2))+") - "+vec(box.slice(2))+";",
    "float edge = length(max(slot,0.)) + min(max(slot.x,slot.y),0.) - 4.3;",
    "float neck = (length((pixel - "+vec(neck.slice(0,2))+") / "+vec(neck.slice(2))+") - 1.) * 9.;",
    "float foilMask = 1. - smoothstep(-1.,2.,min(edge,neck));",
    "float foilX = "+number(sampleX)+" + (pixel.x - "+number(box[0])+") * "+number(spread)+";",
    "vec2 nearbyFoil = vec2(foilX / "+number(model.pixels)+",vMapUv.y);",
    "diffuseColor.rgb = mix(diffuseColor.rgb, texture2D(map, nearbyFoil).rgb, foilMask);",
  ].join("\n"));
}

function wrapMaterial(model,texture) {
  const carton=model.form==="carton";
  const material=new T.MeshPhysicalMaterial({
    map:texture||null,color:texture?"#ffffff":model.color,
    roughness:carton?.51:.33,metalness:.045,clearcoat:carton?.26:.77,
    clearcoatRoughness:.25,specularIntensity:.61,envMapIntensity:.67,dithering:true,
  });
  if(texture&&model.closedSlot){
    material.onBeforeCompile=shader=>closePrintedSlot(shader,model);
    material.customProgramCacheKey=()=>model.file;
  }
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

const textures = new Map();

function loadPackImage(source) {
  if (!textures.has(source)) {
    const ready = readStaticBytes(source).then(bytes => new Promise((resolve, reject) => {
      const url = URL.createObjectURL(new Blob([bytes]));
      const image = new Image();
      image.onload = () => { URL.revokeObjectURL(url); resolve(image); };
      image.onerror = () => { URL.revokeObjectURL(url); reject(new Error("Текстура упаковки недоступна")); };
      image.src = url;
    })).catch(error => {
      textures.delete(source);
      throw error;
    });
    textures.set(source, ready);
  }
  return textures.get(source);
}

function makePack(renderer,model,image) {
  const photo=new T.Texture(image);
  photo.needsUpdate=true;
  photo.colorSpace=T.SRGBColorSpace;
  photo.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy());
  photo.minFilter=T.LinearMipmapLinearFilter;
  const front=packageGeometry(true,model),back=packageGeometry(false,model);
  const edge=sealGeometry(front.geometry.attributes.position,back.geometry.attributes.position,front.nx,front.ny);
  const shell=new T.Group();
  shell.add(new T.Mesh(front.geometry,wrapMaterial(model,photo)));
  shell.add(new T.Mesh(back.geometry,wrapMaterial(model)));
  const seam=wrapMaterial(model);
  seam.side=T.DoubleSide;
  shell.add(new T.Mesh(edge,seam));
  return shell;
}

function releasePack(pack) {
  for(const part of pack.children){
    part.geometry.dispose();part.material.map?.dispose();part.material.dispose();
  }
}

function packageStage(canvas) {
  const renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true,powerPreference:"default"});
  renderer.outputColorSpace=T.SRGBColorSpace;
  renderer.toneMapping=T.NeutralToneMapping;
  renderer.toneMappingExposure=1;
  renderer.setClearColor(0,0);
  const scene=new T.Scene(),pivot=new T.Group();
  const camera=new T.PerspectiveCamera(LENS,1,.1,30);
  let light;
  try {
    light=studio(renderer);
  } catch (error) {
    renderer.dispose();
    renderer.forceContextLoss();
    throw error;
  }
  scene.environment=light.texture;
  scene.add(pivot,new T.HemisphereLight("#eff6ff","#a3a6c6",1.43));
  const key=new T.DirectionalLight("#fbf9ff",1.34);
  key.position.set(-2.8,3.6,4.3);scene.add(key);
  const fill=new T.DirectionalLight("#dbe9ff",.7);
  fill.position.set(3,1,-3);scene.add(fill);
  return { renderer, scene, light, pivot, camera };
}

function framePackage(camera, model, aspect, closeup) {
  camera.aspect = aspect;
  const tan = Math.tan(T.MathUtils.degToRad(LENS * .5));
  const vertical = model.height * (closeup ? .47 : .53) / tan;
  const horizontal = model.width * (closeup ? .515 : .54) / (tan * aspect);
  camera.position.set(0, .02, Math.max(vertical, horizontal) + model.depth * .64);
  camera.updateProjectionMatrix();
}

export async function renderPackageFrames(models, accept) {
  const size = 320;
  const source = document.createElement("canvas");
  let stage;
  try {
    stage = packageStage(source);
    const { renderer, pivot, camera, scene } = stage;
    renderer.setSize(size, size, false);
    pivot.rotation.set(POSE.pitch, POSE.yaw, 0, "YXZ");
    await Promise.allSettled(Object.entries(models).map(async ([code, model]) => {
      const image = await loadPackImage(model.source);
      const pack = makePack(renderer, model, image);
      try {
        pivot.add(pack);
        framePackage(camera, model, 1, true);
        renderer.render(scene, camera);
        const canvas = document.createElement("canvas");
        canvas.width = canvas.height = size;
        canvas.getContext("2d").drawImage(source, 0, 0);
        accept({ key: "pack-" + code, canvas });
      } finally {
        pivot.remove(pack);
        releasePack(pack);
      }
    }));
  } finally {
    stage?.light.dispose();
    stage?.renderer.dispose();
    stage?.renderer.forceContextLoss();
  }
}

export function mountPackageView(host,model,{reduceMotion=false,reveal=false,springBack=false}={}) {
  if(!host?.isConnected||!model)return;
  const canvas=document.createElement("canvas");
  canvas.className="live-item-canvas";
  canvas.setAttribute("aria-hidden","true");host.append(canvas);
  let stage;
  try {
    stage=packageStage(canvas);
  } catch (error) {
    console.warn("3D-упаковка недоступна",error);
    canvas.remove();
    return;
  }
  const { renderer,light,scene,pivot,camera }=stage;
  const motion=!reduceMotion&&!matchMedia("(prefers-reduced-motion: reduce)").matches;
  const budget=new RenderBudget(matchMedia("(pointer: coarse)").matches);
  const controls=new AbortController(),{signal}=controls;
  let frame=0,stamp=0,lastWidth=0,lastHeight=0,pack,drag,previousLost=false,revealTime;
  const rotation={...POSE}, velocity={yaw:0,pitch:0};
  const target={...POSE};
  let settling=false;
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
      framePackage(camera,model,width/height,springBack);
      renderer.setPixelRatio(budget.ratio(width,height,devicePixelRatio,2,660000));
      renderer.setSize(width,height,false);
    }
    if(settling) {
      settling=springStep(rotation,target,velocity,dt,AXES);
    } else {
      const ease=motion?1-Math.exp(-dt*18):1;
      rotation.yaw+=angle(target.yaw-rotation.yaw)*ease;
      rotation.pitch=mix(rotation.pitch,target.pitch,ease);
    }
    if (revealTime === undefined) revealTime = now;
    const progress = motion && reveal ? Math.min(1, (now - revealTime) / 760) : 1;
    const turn = 1 - (1 - progress) ** 3;
    const bounce = Math.sin(progress * Math.PI);
    pivot.position.y = -model.height * .48 * (1 - turn) + model.height * .15 * bounce;
    pivot.scale.setScalar(.54 + .46 * turn);
    pivot.rotation.set(rotation.pitch - .55 * (1 - turn),rotation.yaw - 5.2 * (1 - turn),-.20 * bounce,"YXZ");
    renderer.render(scene,camera);
    host.classList.add("is-live");
    if(progress<1||settling||Math.abs(angle(target.yaw-rotation.yaw))>.001||Math.abs(target.pitch-rotation.pitch)>.001)schedule();
  }

  function returnToPose() {
    target.yaw=rotation.yaw+angle(POSE.yaw-rotation.yaw);
    target.pitch=POSE.pitch;
    velocity.yaw=0;
    velocity.pitch=0;
    settling=motion;
    schedule();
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
    settling=false;
    drag={id:event.pointerId,x:event.clientX,y:event.clientY,yaw:rotation.yaw,pitch:rotation.pitch};
    try{host.setPointerCapture(event.pointerId);}catch(_){}
    host.classList.add("is-dragging");
  },{signal});
  host.addEventListener("pointermove",event=>{
    if(drag?.id!==event.pointerId)return;
    const unit=4.2/Math.max(150,Math.min(host.clientWidth,host.clientHeight));
    target.yaw=angle(drag.yaw+(event.clientX-drag.x)*unit);
    target.pitch=T.MathUtils.clamp(drag.pitch+(event.clientY-drag.y)*unit,-1.12,1.12);
    schedule();
  },{signal});
  for(const name of ["pointerup","pointercancel","lostpointercapture"])host.addEventListener(name,event=>{
    if(drag?.id!==event.pointerId)return;
    drag=null;host.classList.remove("is-dragging");
    if(springBack)returnToPose();
  },{signal});
  host.addEventListener("keydown",event=>{
    if(!pack)return;
    const direction={ArrowLeft:[-.29,0],ArrowRight:[.29,0],ArrowUp:[0,-.25],ArrowDown:[0,.25]}[event.key];
    if(event.key==="Home")returnToPose();
    else if(direction){
      settling=false;
      target.yaw=angle(target.yaw+direction[0]);
      target.pitch=T.MathUtils.clamp(target.pitch+direction[1],-1.12,1.12);
    }else return;
    event.preventDefault();schedule();
  },{signal});
  host.addEventListener("keyup",event=>{
    if(springBack&&event.key.startsWith("Arrow"))returnToPose();
  },{signal});
  canvas.addEventListener("webglcontextlost",event=>{
    event.preventDefault();previousLost=true;host.classList.remove("is-live");
  },{signal});
  canvas.addEventListener("webglcontextrestored",()=>{
    previousLost=false;lastWidth=0;schedule();
  },{signal});

  loadPackImage(model.source).then(image=>{
    if(signal.aborted||!host.isConnected){dispose();return;}
    pack=makePack(renderer,model,image);
    pivot.add(pack);
    host.tabIndex=0;
    draw(performance.now());
  }).catch(error=>{
    console.warn("3D-упаковка недоступна",error);
    host.classList.remove("is-live");canvas.remove();dispose();
  });
  return {dispose};
}
