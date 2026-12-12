import * as T from "./kovzone-renderer/three.module.min.js";
import {GLTFLoader} from "./kovzone-renderer/loaders/GLTFLoader.js";
import {RGBELoader} from "./kovzone-renderer/loaders/RGBELoader.js";
import {groundHeight} from "./kovzone-landscape.js";

const ART=new URL("../media/kovzone/world/",import.meta.url);
const FILES={
  factory:"modular_factory_facade",
  urban:"modular_urban_apartments_facade",
  lights:"street_lamp_02",
  benches:"painted_wooden_bench",
  barriers:"concrete_road_barrier_02",
};

function instance(scene,model,locations,{fitDepth=false}={}) {
  if(!model||!locations.length)return;
  model.updateMatrixWorld(true);
  const bounds=new T.Box3().setFromObject(model),size=bounds.getSize(new T.Vector3()),center=bounds.getCenter(new T.Vector3());
  if(bounds.isEmpty()||size.x<=0||size.y<=0)return;
  const transform=new T.Object3D();
  const normalize=new T.Matrix4().makeTranslation(-center.x,-bounds.min.y,-center.z);
  model.traverse(mesh=>{
    if(!mesh.isMesh)return;
    const batch=new T.InstancedMesh(mesh.geometry,mesh.material,locations.length);
    batch.castShadow=mesh.material.transparent!==true;
    batch.receiveShadow=true;
    for(const [i,[x,y,z,yaw,width,height,depth]] of locations.entries()){
      transform.position.set(x,y,z);transform.rotation.set(0,yaw,0);
      transform.scale.set(width/size.x,height/size.y,fitDepth&&size.z>.001?depth/size.z:depth);
      transform.updateMatrix();
      batch.setMatrixAt(i,new T.Matrix4().multiplyMatrices(transform.matrix,normalize).multiply(mesh.matrixWorld));
    }
    batch.computeBoundingSphere();
    batch.instanceMatrix.needsUpdate=true;
    scene.add(batch);
  });
}

function estate(scene,world,art) {
  for(const [types,data,cornice] of [
    [["metal"],art.factory,"cornice02_standard_standard_01"],
    [["stucco"],art.urban,"cornice_standard_standard_01"],
  ]) {
    if(!data)continue;
    const trims=[],panels=[],small=[];
    for(const [x,z,w,d,y,h,,palette] of world.houses) {
      const type=world.palette[palette][2];
      if(!types.includes(type))continue;
      for(const sign of [-1,1]){
        const yaw=sign===1?0:Math.PI;
        trims.push([x,y+h-.32,z+sign*(d/2+.13),yaw,w-.18,.32,.42]);
        for(const side of [-1,1]) {
          const target=side>0?small:panels;
          // Mount the clerestory above the playable doors and windows.
          if(h>2.86)target.push([x+side*w*.27,y+2.64,z+sign*(d/2+.085),yaw,w*.22,Math.min(.91,h-2.84),.32]);
        }
      }
    }
    instance(scene,data.getObjectByName(cornice),trims,{fitDepth:true});
    instance(scene,data.getObjectByName(data===art.factory?"window_centered_double_01":"window_centered_large_01"),panels,{fitDepth:true});
    instance(scene,data.getObjectByName(data===art.factory?"window_centered_medium_01":"window_centered_small_01"),small,{fitDepth:true});
  }
}

export function cityStreets(scene,world,art) {
  estate(scene,world,art);
  const lights=[],posts=[],benches=[],barriers=[];
  const safe=(x,z)=>groundHeight(world,x,z)>.15&&!world.houses.some(([a,b,w,d])=>Math.abs(x-a)<w/2+1.45&&Math.abs(z-b)<d/2+1.45);
  for(const [road,[x,z,xx,zz,width]] of world.roads.entries()) {
    const length=Math.hypot(xx-x,zz-z);
    const count=Math.floor(length/19);
    for(let i=1;i<count;i++) {
      const side=(i+road)%2?1:-1,along=i/count,edge=width/2+1.24;
      const ox=(zz-z)/length*side,oz=-(xx-x)/length*side;
      const px=x+(xx-x)*along+ox*edge,pz=z+(zz-z)*along+oz*edge;
      if(!safe(px,pz))continue;
      const yaw=Math.atan2(ox,oz);
      const ground=groundHeight(world,px,pz);
      lights.push([px,ground+3.11,pz,yaw+Math.PI,.42,1.45,.64]);
      posts.push([px+ox*.09,ground,pz+oz*.09]);
      if(i%3!==1)continue;
      const bx=px+ox*1.03+(xx-x)/length*3.3,bz=pz+oz*1.03+(zz-z)/length*3.3;
      if(safe(bx,bz))benches.push([bx,groundHeight(world,bx,bz),bz,yaw+Math.PI,1.9,.89,.71]);
    }
  }
  for(const [x,z,y,w,d,h,palette] of world.crates) {
    if(palette<4)continue;
    barriers.push([x,y,z,0,w,h,d]);
  }
  if(art.lights&&posts.length){
    const pole=new T.InstancedMesh(new T.CylinderGeometry(.055,.094,3.44,8),
      new T.MeshStandardMaterial({color:"#465356",roughness:.63,metalness:.51}),posts.length);
    const transform=new T.Matrix4();
    for(const [i,[x,y,z]] of posts.entries())pole.setMatrixAt(i,transform.makeTranslation(x,y+1.72,z));
    pole.computeBoundingSphere();pole.castShadow=pole.receiveShadow=true;scene.add(pole);
    instance(scene,art.lights,lights,{fitDepth:true});
  }
  instance(scene,art.benches,benches,{fitDepth:true});
  instance(scene,art.barriers,barriers,{fitDepth:true});
}

export async function loadWorldArt() {
  const loader=new GLTFLoader();
  const models=Object.entries(FILES).map(async ([key,file])=>{
    const result=await loader.loadAsync(new URL(file+".glb",ART).href);
    return [key,result.scene];
  });
  const hdri=new RGBELoader().loadAsync(new URL("daylight.hdr",ART).href);
  const results=await Promise.allSettled([...models,hdri]);
  const art=Object.fromEntries(results.slice(0,-1).filter(r=>r.status==="fulfilled").map(r=>r.value));
  const environment=results[results.length-1].value;
  return {art,environment,loaded:results.filter(r=>r.status==="fulfilled").length};
}

export function disposeWorldArt(art) {
  const resources=new Set();
  for(const model of Object.values(art))model.traverse(object=>{
    if(!object.isMesh)return;
    resources.add(object.geometry);
    for(const material of [object.material].flat()){
      resources.add(material);
      for(const value of Object.values(material))if(value?.isTexture)resources.add(value);
    }
  });
  for(const resource of resources)resource.dispose();
}
