import * as T from "./kovzone-renderer/three.module.min.js";

export const clamp=(v,a,b)=>Math.min(b,Math.max(a,v));
export const lerp=(a,b,t)=>a+(b-a)*t;
export const radians=(degrees)=>Math.PI*degrees/180;
const ASSETS=new URL("../media/kovzone/materials/",import.meta.url);

function random(seed) {
  return () => {
    seed=(Math.imul(seed,1664525)+1013904223)>>>0;
    return seed/4294967296;
  };
}

export function groundHeight(world,x,z) {
  const {step,grid,heights,boundary}=world;
  const tx=clamp((x+boundary)/step,0,grid-1.00001),tz=clamp((z+boundary)/step,0,grid-1.00001);
  const ix=Math.floor(tx),iz=Math.floor(tz),k=iz*grid+ix,u=tx-ix,v=tz-iz;
  const a=heights[k],b=heights[k+1],c=heights[k+grid],d=heights[k+grid+1];
  return u+v<=1?a+(b-a)*u+(c-a)*v:d+(c-d)*(1-u)+(b-d)*(1-v);
}

function texture(renderer,name,kind,pending) {
  let map;
  const url=new URL(name+"-"+kind+".webp",ASSETS).href;
  pending.push(new Promise((resolve,reject)=>{
    map=new T.TextureLoader().load(url,resolve,undefined,()=>reject(new Error("Не загрузилась текстура "+name)));
  }));
  map.wrapS=map.wrapT=T.RepeatWrapping;
  map.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy());
  if(kind==="color")map.colorSpace=T.SRGBColorSpace;
  return map;
}

export function landscapeMaterials(renderer,pending) {
  const result={};
  for(const key of ["brick","seam","land","road","wall","wood","roof","sand","rock"]) {
    result[key]=new T.MeshStandardMaterial({
      map:texture(renderer,key,"color",pending),normalMap:texture(renderer,key,"normal",pending),
      normalScale:new T.Vector2(key==="wall"?.65:.86,key==="wall"?.65:.86),
      roughness:key==="roof"?.82:.94,vertexColors:true,
    });
  }
  result.seam.metalness=.38;result.seam.roughness=.53;
  result.pane=new T.MeshStandardMaterial({vertexColors:true,metalness:.37,roughness:.22,side:T.DoubleSide});
  result.paint=new T.MeshStandardMaterial({vertexColors:true,roughness:.72,metalness:.11});
  result.trim=new T.MeshStandardMaterial({vertexColors:true,roughness:.67,metalness:.33});
  result.glow=new T.MeshStandardMaterial({vertexColors:true,emissive:"#f6c795",emissiveIntensity:.82,roughness:.5});
  result.leaf=new T.MeshStandardMaterial({color:"#789362",roughness:1,vertexColors:true});
  return result;
}

class StaticBatch {
  constructor(scene,mats) {
    this.scene=scene;
    this.mats=mats;
    this.buckets=new Map();
    this.box=new T.BoxGeometry(1,1,1);
    this.axes=new T.Matrix3();
    this.rotation=new T.Matrix4();
    this.p=new T.Vector3();
    this.n=new T.Vector3();
  }

  append(key,vertices,normal,uv,tint) {
    if(!this.buckets.has(key))this.buckets.set(key,{vertices:[],normal:[],uv:[],tint:[]});
    const bucket=this.buckets.get(key);
    bucket.vertices.push(...vertices);
    bucket.normal.push(...normal);
    bucket.uv.push(...uv);
    bucket.tint.push(...tint);
  }

  primitive(key,x,y,z,w,h,d,color,rot=0,tiling=2.9) {
    const paint=new T.Color(color),m=this.rotation.makeRotationY(rot),normal=this.axes.setFromMatrix4(m);
    const {position,normal:normals,uv}=this.box.attributes;
    const p=this.p,n=this.n;
    const vertices=[],nn=[],uvs=[],tints=[];
    for(const i of this.box.index.array) {
      p.fromBufferAttribute(position,i);
      p.x*=w;p.y*=h;p.z*=d;
      p.applyMatrix4(m);
      const nx=normals.getX(i),ny=normals.getY(i),nz=normals.getZ(i);
      n.set(nx,ny,nz).applyMatrix3(normal);
      vertices.push(p.x+x,p.y+y,p.z+z);nn.push(n.x,n.y,n.z);
      const uu=uv.getX(i),vv=uv.getY(i);
      uvs.push((Math.abs(nx)>.5?d:w)*uu/tiling,(Math.abs(ny)>.5?d:h)*vv/tiling);
      tints.push(paint.r,paint.g,paint.b);
    }
    this.append(key,vertices,nn,uvs,tints);
  }

  polygon(key,points,tint,tiling=2.9) {
    const [p,q,r]=points.map(v=>new T.Vector3(...v));
    const n=q.sub(p).cross(r.sub(p)).normalize();
    const color=new T.Color(tint);
    const an=[Math.abs(n.x),Math.abs(n.y),Math.abs(n.z)];
    const major=an.indexOf(Math.max(...an));
    const nn=[],uv=[],rgb=[],vertices=[];
    for(const v of points) {
      vertices.push(...v);nn.push(n.x,n.y,n.z);rgb.push(color.r,color.g,color.b);
      uv.push(v[major===0?2:0]/tiling,v[major===1?2:1]/tiling);
    }
    this.append(key,vertices,nn,uv,rgb);
  }

  quad(key,a,b,c,d,tint,tiling) {
    this.polygon(key,[a,b,c],tint,tiling);
    this.polygon(key,[a,c,d],tint,tiling);
  }

  finish() {
    for(const [key,group] of this.buckets) {
      const geo=new T.BufferGeometry();
      geo.setAttribute("position",new T.Float32BufferAttribute(group.vertices,3));
      geo.setAttribute("normal",new T.Float32BufferAttribute(group.normal,3));
      geo.setAttribute("uv",new T.Float32BufferAttribute(group.uv,2));
      geo.setAttribute("color",new T.Float32BufferAttribute(group.tint,3));
      const mesh=new T.Mesh(geo,this.mats[key]);
      mesh.receiveShadow=true;
      mesh.castShadow=!["road","sand","land","glow"].includes(key);
      this.scene.add(mesh);
    }
    this.box.dispose();
    this.buckets.clear();
  }
}

function terrainMesh(scene,world,material) {
  const {grid,heights,step,boundary}=world;
  const points=[],uv=[],indices=[],colors=[];
  const paint=new T.Color();
  for(let z=0;z<grid;z++)for(let x=0;x<grid;x++) {
    const id=z*grid+x,y=heights[id],px=x*step-boundary,pz=z*step-boundary;
    points.push(px,y,pz);uv.push(px*.43,pz*.43);
    const wet=clamp((.23-y)*.67,0,.29);
    const shade=.74+.135*Math.sin(px*.091+pz*.080)+.075*Math.cos(px*.075-pz*.148);
    paint.setRGB(shade*(.79+wet*.44),shade*(1.13-wet*.12),shade*(.73-wet*.12));
    const sand=clamp((.36-y)*2.65,0,1);
    const stone=clamp((y-3)*.17,0,.92);
    paint.lerp(new T.Color(1.34,1.02,.64),sand).lerp(new T.Color(.81,.8,.82),stone);
    if(Math.hypot(px,pz+103)<32)paint.lerp(new T.Color(1.03,.79,.53),.87);
    if(px>67&&pz>0&&pz<59)paint.lerp(new T.Color(.71,.74,.77),.9);
    let ao=1;
    for(const [cx,cz,w,d] of world.houses){
      const gap=Math.max(Math.abs(px-cx)-w/2,Math.abs(pz-cz)-d/2);
      if(gap<3)ao=Math.min(ao,.48+.52*clamp(gap/3,0,1));
    }
    for(const [cx,cz,,h] of world.scenery.trees){
      const q=((px-cx)**2+(pz-cz)**2)/(h*h*.22);
      if(q<1)ao=Math.min(ao,.33+.67*q);
    }
    colors.push(paint.r*ao,paint.g*ao,paint.b*ao);
    if(x<grid-1 && z<grid-1)indices.push(id,id+grid,id+1,id+1,id+grid,id+grid+1);
  }
  const geo=new T.BufferGeometry();
  geo.setAttribute("position",new T.Float32BufferAttribute(points,3));
  geo.setAttribute("uv",new T.Float32BufferAttribute(uv,2));
  geo.setAttribute("color",new T.Float32BufferAttribute(colors,3));
  geo.setIndex(indices);geo.computeVertexNormals();
  const terrain=new T.Mesh(geo,material);
  terrain.receiveShadow=true;
  scene.add(terrain);
}

// Clip each strip to the actual terrain triangles. Even the quarry ramps
// follow the server heightfield, with no floating or buried asphalt.
function roadNetwork(batch,world) {
  function strip(key,x,z,xx,zz,lift,tint,tile) {
    const step=world.step;
    for(let i=Math.floor(x/step)*step;i<xx;i+=step)
    for(let j=Math.floor(z/step)*step;j<zz;j+=step){
      const a=Math.max(i,x),b=Math.min(i+step,xx),c=Math.max(j,z),d=Math.min(j+step,zz);
      const points=[[a,c],[a,d],[b,d],[b,c]];
      for(const sign of [-1,1]){
        const face=[];
        for(let k=0;k<4;k++){
          const [u,v]=points[k],[r,t]=points[(k+1)%4];
          const da=(u+v-i-j-step)*sign,db=(r+t-i-j-step)*sign;
          if(da>=0)face.push([u,v]);
          if(da*db<0)face.push([lerp(u,r,da/(da-db)),lerp(v,t,da/(da-db))]);
        }
        const vs=face.map(([px,pz])=>[px,groundHeight(world,px,pz)+lift,pz]);
        for(let k=2;k<vs.length;k++)batch.polygon(key,[vs[0],vs[k-1],vs[k]],tint,tile);
      }
    }
  }
  for(const [ax,az,bx,bz,w] of world.roads){
    const x=Math.min(ax,bx),z=Math.min(az,bz),xx=Math.max(ax,bx),zz=Math.max(az,bz);
    const along=x!==xx,h=w/2,len=Math.hypot(xx-x,zz-z);
    const lane=(key,l,r,y,color,a=0,b=len)=>strip(key,
      x+(along?a:l),z+(along?l:a),x+(along?b:r),z+(along?r:b),y+(along?.009:0),color,3.8);
    lane("sand",-h-.33,h+.33,.012,"#94826c");
    lane("road",-h,h,.034,"#91aec4");
    for(const offset of [-h+.23,h-.23])lane("paint",offset-.034,offset+.034,.052,"#e1ddc6");
    if(w>4.5)for(let t=1;t<len-2;t+=6)lane("paint",-.045,.045,.054,"#e9b86a",t,t+2);
  }
}

function roof(batch,x,z,w,d,top,rise,tint,wallTone,type) {
  const left=x-w/2-.21,right=x+w/2+.21,north=z-d/2-.26,south=z+d/2+.26;
  const apex=top+rise;
  const a=[left,top,north],b=[x,apex,north],c=[right,top,north];
  const d0=[left,top,south],e=[x,apex,south],f=[right,top,south];
  const finish=type==="glass"?"pane":type==="metal"?"seam":"roof";
  batch.quad(finish,a,d0,e,b,tint,2.5);
  batch.quad(finish,b,e,f,c,tint,2.5);
  if(type!=="glass")batch.quad("wood",a,b,e,d0,"#79614e");
  if(type!=="glass")batch.quad("wood",b,c,f,e,"#79614e");
  batch.polygon("wall",[a,b,c],wallTone);batch.polygon("wall",[d0,f,e],wallTone);
  for(const side of [-1,1]) {
    batch.primitive("paint",x,top-.063,z+side*(d/2+.165),w+.26,.175,.42,"#989e94");
    batch.primitive("trim",x+side*(w/2+.10),top-.075,z,.128,.13,d+.6,"#838982");
  }
  batch.primitive("trim",x,apex+.024,z,.15,.095,d+.67,"#545b5c");
}

// Fixed props use the same extents as the simulation. Fine details share materials.
function waterfront(batch,world) {
  const box=batch.primitive.bind(batch);
  const steel="#465561",cream="#eadac2";
  for(const [kind,x,z,w,d,h,y,n] of world.fixtures||[]){
    const top=y+h;
    if(kind==="freight"){
      const paint=["#a94e37","#326476","#daa14d","#68866c"][n];
      box("seam",x,y+h/2,z,w,h,d,paint,0,2.4);
      for(const side of [-1,1]){
        for(const a of [-1,1])box("trim",x+a*w*.27,y+h/2,z+side*d*.5,.05,h,.09,"#c0c6c3");
        for(let i=0;i<=Math.round(h/2.45);i++)
          box("paint",x,y+i*2.45,z+side*d*.5,w,.11,.08,steel);
        box("paint",x+side*w/2,y+h-.54,z+1.9,.05,.38,.84,cream);
      }
    }else if(kind==="logs"){
      for(let j=0;j<3;j++)for(let k=0;k<4-j;k++){
        const cz=z+(k-(3-j)/2)*.46,cy=y+.26+j*.53;
        box("wood",x,cy,cz,w,.52,.45,"#82563c");
        for(const a of [-1,1])box("wood",x+a*w*.5,cy,cz,.035,.43,.38,"#e7b877");
      }
      for(const a of [-1,1])box("trim",x+a*w*.32,y+.82,z,.09,h,d,steel);
    }else if(kind==="stone"){
      for(let l=0;l<h;l++)box("rock",x,y+l+.48,z,w-.08*l,.97,d-.06*l,"#bcab91",l*.014,1.9);
    }else if(kind==="coach"){
      box("trim",x,y+.37,z,w-.3,.78,d-.28,"#343c44");
      box("seam",x,y+1.88,z,w,2.62,d,"#8c412e");
      box("roof",x,top-.10,z,w+.04,.2,d+.08,"#485865");
      for(const a of [-1,1]){
        box("paint",x,y+1.53,z+a*d/2,w,.15,.06,cream);
        for(let j=-2;j<=2;j++)box("pane",x+j*1.39,y+2.25,z+a*d/2,1.08,.93,.06,"#406079");
      }
    }else if(kind==="stall"){
      box("wood",x,y+.52,z,w,1.04,d,"#a2724e");
      for(const a of [-1,1])for(const b of [-1,1])box("trim",x+a*(w/2-.08),y+1.8,z+b*(d/2-.09),.08,1.6,.08,steel);
      for(let j=-4;j<=4;j++)box("paint",x+j*.37,top-.08,z,.371,.21,d+.32,j%2?cream:["#ba5638","#4b9d91","#dd982e"][n]);
      for(let j=-2;j<=2;j++)box("wood",x+j*.56,y+1.18,z,.54,.32,1,["#db9937","#88a452","#c95536"][(j+3)%3]);
    }else{
      box("seam",x,y+h/2,z,w,h,d,"#bbc5c7");
      for(const dy of [.3,h-.8,h-.48])box("trim",x,y+dy,z,w+.08,.16,d+.08,dy<1?steel:"#c15d31");
    }
  }
  for(const [start,end,z] of [[53,82,66],[91,121,114]]){
    for(const a of [-1,1])box("trim",(start+end)/2,.72,z+a*.78,end-start,.09,.095,steel);
    for(let i=start;i<=end;i+=.8)box("wood",i,.681,z,.21,.08,2.3,"#774f34");
  }
}

function facade(batch,b,i,type){
  const [x,z,w,d,y,h,rise,p,door]=b,top=y+h,dx=x+door*.24;
  const box=batch.primitive.bind(batch);
  const dark="#364b53",light="#eee5cd",accent=["#b34032","#338582","#c08b3f"][i%3];
  const warehouse=type==="metal"||type==="brick";
  for(const a of [-1,1]){
    const zz=z+a*(d/2+.143),xx=x+a*(w/2+.143);
    box("wall",xx,y+.28,z,.065,.58,d,"#857d72");
    if(type==="glass"){
      for(let t=-d/2+.22;t<d/2;t+=1.55)
        box("trim",xx,y+h/2,z+t,.1,h,.078,light);
      for(let j=0;j<4;j++)box("trim",x+a*(w/2+.21)*(1-j/4),y+h+j*rise/4,z,.09,.09,d+.38,light);
    }else if(type==="ceramic"||type==="stucco"){
      for(let j=-3;j<=3;j++)box("paint",dx+j*.47,y+2.61,zz+a*.47,.471,.15,1,j%2?accent:light);
      for(const side of [-1,1])box("paint",dx+side*1.58,y+1.22,zz,.19,2.43,.09,accent);
      box("paint",xx,top-.52,z,.079,.13,d,accent);
    }else if(warehouse){
      for(const t of [-.47,-.12,.12,.47])box("trim",xx,y+h*.5,z+t*d,.17,h,.22,dark);
      box("trim",dx,y+2.75,zz+a*.44,3.8,.12,1.13,dark);
      for(const side of [-1,1])for(let n=0;n<6;n++)
        box("paint",dx+side*(w>8?1.58:1.43),y+.16+n*.31,zz,.17,.308,.09,n%2?dark:"#f0b52e");
      for(let j=-2;j<=2;j++)box("pane",xx,top-.69,z+j*d*.17,.052,.57,d*.14,"#67909c");
    }else if(type==="timber"){
      for(const b of [-1,1])box("wood",xx,y+h*.5,z+b*d*.48,.18,h,.22,"#563d31");
      for(let j=0;j<5;j++)box("wood",x,top+.23+j*.155,zz,.93,.092,.26,"#644531");
      box("wood",dx,y+2.66,zz+a*.24,3.3,.19,.8,"#734835");
    }else{
      box("seam",xx,top-.4,z,.08,.6,d,"#b56b38");
      box("trim",dx,y+2.64,zz,3.47,.29,.43,dark);
    }
    // Inner skirting, lintels and light fittings, kept clear of entrances.
    box("wood",x+a*(w/2-.14),y+.13,z,.057,.25,d-.18,dark);
    box("trim",x,top-.12,z+a*d*.29,w-.18,.23,.17,dark);
    box("glow",x,top-.25,z+a*d*.29,1.3,.055,.118,"#ffe7ba");
  }
  if(!rise){
    box("roof",x,top-.05,z,w+.3,.1,d+.33,"#606975");
    for(const a of [-1,1]){
      box("paint",x+a*w/2,top+.046,z,.21,.12,d+.19,light);
      box("paint",x,top+.046,z+a*d/2,w,.12,.21,light);
    }
  }
}

function districts(batch,world,streetStock,crateStock) {
  for(const [x,z,w,d,lo,hi,palette] of world.walls) {
    const [wall,,type]=world.palette[palette];
    batch.primitive(({timber:"wood",metal:"seam",brick:"brick",glass:"pane"})[type]||"wall",x,(lo+hi)/2,z,w,hi-lo,d,wall,
                    0,type==="timber"?2.2:3.6);
  }
  world.houses.forEach(([x,z,w,d,y,h,rise,palette,door],i)=>{
    const [wall,tiles,type]=world.palette[palette];
    const main=type==="metal"?"wall":"wood";
    batch.primitive(main,x,y-.09,z,w-.06,.17,d-.04,type==="metal"?"#c3c2b6":"#bd9d7a");
    facade(batch,world.houses[i],i,type);
    if(rise)roof(batch,x,z,w,d,y+h,rise,tiles,wall,type);
    const tint = type==="timber"?"#8d8979":type==="metal"?"#8c9695":"#b6aa97";
    for(const a of [-1,1])for(const b of [-1,1]) {
      batch.primitive("wall",x+a*w/2,y+.41,z+b*d/2,.235,.83,.235,tint,0,1.3);
      batch.primitive("trim",x+a*w/2,y+h-.14,z+b*d/2,.095,.23,.095,"#b4b3a3");
    }
    for(const side of [-1,1]) {
      const xx=x+side*w/2;
      for(const wz of [z-d*.23,z+d*.23]) {
        const span=Math.min(1.56,d*.18);
        for(const oz of [-span/2,span/2])batch.primitive("paint",xx,y+1.58,wz+oz,.36,1.16,.073,"#d4d8d0");
        for(const wy of [1.02,1.56,2.14])batch.primitive("paint",xx,y+wy,wz,.37,.076,span+.13,"#d4d8d0");
      }
      const zz=z+side*d/2;
      const dx=x+door*.24,width=w>8?2.9:2.6;
      for(const [a,b] of [[x-w/2,dx-width/2],[dx+width/2,x+w/2]]) {
        const wx=(a+b)/2,span=Math.min(.94,(b-a)*.43);
        for(const ox of [-span/2,span/2])batch.primitive("paint",wx+ox,y+1.58,zz,.064,.98,.37,"#d2d3c7");
        for(const wy of [1.105,1.58,2.064])batch.primitive("paint",wx,y+wy,zz,span+.14,.064,.37,"#d2d3c7");
        if(type==="stucco"||type==="timber") {
          batch.primitive("wood",wx,y+.97,zz+side*.20,span+.21,.18,.28,"#8c826a",0,.79);
          batch.primitive("sand",wx,y+1.079,zz+side*.20,span+.10,.038,.21,"#786352",0,.5);
        }
      }
      if(i%4===0&&side===1)batch.primitive("trim",x+w*.43,y+h*.46,zz+side*.16,.064,h*.90,.075,"#5e665c");
      for(const dir of [-1,1])batch.primitive("trim",dx+dir*width/2,y+1.17,zz,.11,2.34,.36,"#445251");
      batch.primitive("paint",dx,y+2.45,zz,width+.22,.115,.44,"#b7bcb8");
      batch.primitive("wall",dx,y-.04,zz,width+.22,.11,1.03,"#b4b3a9");
      for(let j=0;j<3;j++) {
        const px=dx+.16*Math.sin(i*1.9+j),pz=zz+side*(.77+j*.64);
        batch.primitive("wall",px,groundHeight(world,px,pz)+.026,pz,.97-j*.05,.046,.59,"#aba89a",.013*j,1.9);
      }
      if(i%3===0) {
        batch.primitive("trim",dx,y+2.81,zz+side*.25,.44,.28,.34,"#57625e");
        batch.primitive("glow",dx,y+2.73,zz+side*.38,.34,.12,.19,"#f6dcb4");
      }
    }
    if(type==="timber"&&rise>1.3) {
      batch.primitive("wall",x+w*.22,y+h+.68,z+d*.25,.38,1.4,.43,"#b3ab9e");
      batch.primitive("trim",x+w*.22,y+h+1.42,z+d*.25,.50,.11,.53,"#666560");
    }
    if(type==="metal") {
      for(let k=-2;k<=2;k++)batch.primitive("trim",x+k*w*.18,y+h*.57,z+d/2+.164,.09,h*.84,.065,"#69787b");
    }
  });
  for(const [x,z,y,w,d,h,palette] of world.crates) {
    const stock=palette>=4?crateStock:batch;
    stock.primitive("wood",x,y+h/2,z,w,h,d,palette>=4?"#b8a081":"#887060",0,1.2);
    for(const side of [-1,1])stock.primitive("trim",x+side*w*.37,y+h/2,z,w*.085,h+.026,d+.024,"#7c7664");
  }
  for(const [x,z,w,d,h,id] of world.landmarks) {
    const y=groundHeight(world,x,z);
    if(id===0) {
      batch.primitive("wall",x,y+h*.37,z,w,h*.74,d,"#e5d7be");
      batch.primitive("paint",x,y+h*.61,z,w+.03,1.38,d+.03,"#b5483d");
      batch.primitive("trim",x,y+h*.76,z,w+.56,.19,d+.56,"#525d5e");
      batch.primitive("glow",x,y+h*.84,z,w*.8,h*.148,d*.80,"#f4daa2");
      batch.primitive("trim",x,y+h*.94,z,w+.31,.24,d+.31,"#3e5567");
      batch.primitive("trim",x,y+h,z,.11,.65,.11,"#455355");
    } else if(id===1) {
      batch.primitive("wall",x,y+h*.44,z,w,h*.88,d,"#9faa9f");
      batch.primitive("trim",x,y+h+.2,z,.24,1.4,.24,"#344b52");
      for(let j=0;j<4;j++)batch.primitive("trim",x,y+h*(.12+j*.23),z,w+.08,.14,d+.08,"#5b6d79");
    } else if(id===2) {
      batch.primitive("trim",x,y+3.8,z,1.04,7.6,1.2,"#b69556");
      batch.primitive("trim",x-4.1,y+7.8,z,9.2,.42,.54,"#be9d61");
      batch.primitive("trim",x-7.9,y+5.87,z,.057,3.7,.055,"#4f514a");
      batch.primitive("trim",x-7.9,y+4.01,z,.82,.11,.36,"#4d5d53");
    } else {
      batch.primitive("wall",x,y+1.22,z,w,2.44,d,"#c1af98");
      batch.primitive("paint",x,y+2.57,z,w+.31,.22,d+.31,"#6f7d70");
      batch.primitive("brick",x,y+3.83,z,w,2.4,d,"#c28b61");
      for(const a of [-1,1]){
        batch.primitive("glow",x,y+4.1,z+a*d*.5,1.17,1.17,.06,"#fbd08a");
        batch.primitive("trim",x,y+4.27,z+a*(d*.5+.05),.09,.56,.05,"#35271a");
        batch.primitive("trim",x+.18,y+4.04,z+a*(d*.5+.05),.42,.09,.05,"#35271a");
      }
      batch.primitive("trim",x,y+5.33,z,w+.36,.66,d+.36,"#415869");
    }
  }
  for(const [x,y,z] of world.scenery.poles) {
    streetStock.primitive("trim",x,y+1.92,z,.15,3.84,.15,"#526160");
    streetStock.primitive("glow",x,y+3.99,z,.29,.35,.29,"#d4bea0");
  }
  for(const [x,y,z,yaw] of world.scenery.benches) {
    batch.primitive("wood",x,y+.4,z,1.88,.12,.64,"#846649",yaw);
    for(const sign of [-1,1]) {
      batch.primitive("trim",x+sign*.7*Math.cos(yaw),y+.18,z-sign*.7*Math.sin(yaw),.08,.36,.53,"#535759",yaw);
    }
    batch.primitive("wood",x-.29*Math.sin(yaw),y+.66,z-.29*Math.cos(yaw),1.88,.44,.09,"#846649",yaw);
  }
}

function nearRoad(world,x,z) {
  return world.roads.some(([a,b,c,d,w])=>{
    const vx=c-a,vz=d-b,t=clamp(((x-a)*vx+(z-b)*vz)/(vx*vx+vz*vz),0,1);
    return Math.hypot(x-a-vx*t,z-b-vz*t)<w*.5+1.55;
  });
}

function vegetation(scene,world,mats) {
  const rnd=random(74201),pines=world.scenery.trees,stones=world.scenery.stones,tufts=[];
  for(let j=0;j<2950;j++) {
    const px=(rnd()-.5)*264,pz=(rnd()-.5)*264,y=groundHeight(world,px,pz);
    if(y<.03||nearRoad(world,px,pz)||world.houses.some(([x,z,w,d])=>Math.abs(px-x)<w/2+1.7&&Math.abs(pz-z)<d/2+1.7))continue;
    tufts.push([px,pz,y,.15+rnd()*.39,rnd()*6.28]);
  }
  const matrix=new T.Object3D();
  const trunk=new T.InstancedMesh(new T.CylinderGeometry(.13,.22,1,9,1),new T.MeshStandardMaterial({
    color:"#7b6251",map:mats.wood.map,roughness:.92,
  }),pines.length);
  const crownMaterial=new T.MeshStandardMaterial({color:"#9daf89",roughness:1,flatShading:true,vertexColors:false});
  // Tapered elliptical branch bundles form the edge silhouette.
  const cone=new T.SphereGeometry(1,10,6);
  const ps=cone.attributes.position;
  for(let i=0;i<ps.count;i++) {
    const x=ps.getX(i),y=ps.getY(i),z=ps.getZ(i);
    const bend=Math.atan2(z,x),reach=(1.15-y*.69)*(1+.22*Math.sin(bend*7)+.12*Math.sin(bend*12+y*13));
    ps.setXYZ(i,x*reach,y-.22*Math.abs(Math.sin(6*bend)),z*reach);
  }
  cone.computeVertexNormals();
  const crowns=new T.InstancedMesh(cone,crownMaterial,pines.length*5);
  pines.forEach(([x,z,y,h,a],i)=>{
    matrix.position.set(x,y+h*.37,z);matrix.scale.set(h*.34,h*.74,h*.34);matrix.rotation.set(0,a,0);
    matrix.updateMatrix();trunk.setMatrixAt(i,matrix.matrix);
    for(let level=0;level<5;level++) {
      matrix.position.set(x+.12*Math.cos(a+level),y+h*(.43+level*.111),z+.14*Math.sin(a+level));
      matrix.rotation.set(.036*Math.sin(a),a+level*.79,.041*Math.cos(a));
      matrix.scale.set(h*(.224-level*.034),h*(.176-level*.012),h*(.235-level*.036));matrix.updateMatrix();
      if(x>15&&z>42){
        matrix.position.y=y+h*(.68+level*.047);
        matrix.position.x=x+Math.sin(level*2.4)*h*.15;
        matrix.position.z=z+Math.cos(level*2.4)*h*.15;
        matrix.scale.setScalar(h*.212);matrix.updateMatrix();
      }
      const idx=i*5+level;
      crowns.setMatrixAt(idx,matrix.matrix);
      crowns.setColorAt(idx,new T.Color().setHSL((x>15&&z>42?.091:.279)+.045*rnd(),.23+.12*rnd(),.228+level*.035+rnd()*.069));
    }
  });
  for(const group of [trunk,crowns]){group.castShadow=true;group.receiveShadow=true;scene.add(group);}
  const rockGeo=new T.IcosahedronGeometry(1,1);
  const rockMat=new T.MeshStandardMaterial({color:"#a1a69b",map:mats.rock.map,normalMap:mats.rock.normalMap,roughness:.93});
  const rocks=new T.InstancedMesh(rockGeo,rockMat,stones.length);
  stones.forEach(([x,z,y,h,a],i)=>{
    matrix.position.set(x,y+h*.19,z);matrix.scale.set(h*1.17,h*.58,h*.88);matrix.rotation.set(.21,a,.17);
    matrix.updateMatrix();rocks.setMatrixAt(i,matrix.matrix);
  });
  rocks.castShadow=true;rocks.receiveShadow=true;scene.add(rocks);
  const grassMaterial=new T.MeshStandardMaterial({roughness:1,side:T.DoubleSide,color:"#728153"});
  const blades=new T.BufferGeometry();
  blades.setAttribute("position",new T.Float32BufferAttribute([-.1,0,0, .10,0,0, -.038,.58,0, .04,.07,.10,.04,.07,-.09,.03,.47,-.03],3));
  blades.computeVertexNormals();
  const grasses=new T.InstancedMesh(blades,grassMaterial,tufts.length);
  tufts.forEach(([x,z,y,h,a],i)=>{
    matrix.position.set(x,y,z);matrix.scale.set(h,h,h);matrix.rotation.set(0,a,0);matrix.updateMatrix();
    grasses.setMatrixAt(i,matrix.matrix);
    grasses.setColorAt(i,new T.Color().setHSL(.22+.06*rnd(),.24,.62+.21*rnd()));
  });
  grasses.receiveShadow=true;scene.add(grasses);
}

const oceanVertex=`
varying vec3 seaPoint;
void main(){
 vec4 x=modelMatrix*vec4(position,1.0);seaPoint=x.xyz;
 gl_Position=projectionMatrix*viewMatrix*x;
}`;
const oceanFragment=`
precision highp float;
uniform float instant;
varying vec3 seaPoint;
void main(){
 vec2 w=seaPoint.xz;
 vec3 eye=normalize(cameraPosition-seaPoint);
 float a=w.x*.62+w.y*.31+instant*.9;
 float b=w.y*1.26-w.x*.56+instant*1.43;
 float c=w.x*.38-w.y*.72+instant*.83;
 float reach=distance(cameraPosition,seaPoint);
 float surf=1.-smoothstep(26.,124.,reach);
 vec3 n=normalize(vec3((cos(a)*.085+cos(b)*.037)*surf,1.,(cos(c)*.078+cos(b)*.043)*surf));
 vec3 sun=normalize(vec3(-.55,.37,.49));
 float sparkle=pow(max(0.0,dot(reflect(-sun,n),eye)),70.0);
 float horizon=pow(1.-clamp(dot(eye,n),0.,1.),3.1);
 float distant=smoothstep(60.,310.,reach);
 vec3 water=mix(vec3(.073,.23,.262),vec3(.47,.62,.65),horizon*.72+distant*.19);
 water+=sparkle*vec3(.73,.58,.35)*.34*surf;
 water=mix(water,vec3(.61,.71,.725),distant*.97);
 gl_FragColor=vec4(water,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}`;

const skyVertex=`
varying vec3 skyPoint;
void main(){
 skyPoint=normalize(position);
 gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
}`;
const skyFragment=`
precision highp float;
varying vec3 skyPoint;
float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453123);}
float nz(vec2 x){
 vec2 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);
 return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);
}
void main(){
 vec3 v=normalize(skyPoint);
 float height=pow(clamp(v.y+.065,0.,1.),.44);
 vec3 sky=mix(vec3(.81,.72,.62),vec3(.066,.248,.466),height);
 vec3 sun=normalize(vec3(-.62,.52,.37));
 float d=max(dot(v,sun),0.);
 sky+=vec3(.99,.71,.45)*pow(d,30.)*.33+pow(d,800.)*.8;
 vec2 p=v.xz/max(.12,v.y+.17)*vec2(2.25,3.0)+3.1;
 float fog=nz(p)*.60+nz(p*2.02)*.24+nz(p*4.09)*.105+nz(p*8.11)*.055;
 float cloud=smoothstep(.45,.69,fog)*smoothstep(.03,.15,v.y)*.59;
 gl_FragColor=vec4(mix(sky,vec3(.82,.85,.82),cloud),1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}`;

export function makeLandscape(scene,world,mats) {
  terrainMesh(scene,world,mats.land);
  const batch=new StaticBatch(scene,mats);
  roadNetwork(batch,world);
  const streetFallback=new T.Group(),crateFallback=new T.Group();
  scene.add(streetFallback,crateFallback);
  const lamps=new StaticBatch(streetFallback,mats),crates=new StaticBatch(crateFallback,mats);
  districts(batch,world,lamps,crates);
  waterfront(batch,world);
  batch.finish();lamps.finish();crates.finish();
  vegetation(scene,world,mats);
  const radar=world.landmarks.find(row=>row[5]===1);
  if(radar){
    const [x,z,,,h]=radar;
    const dish=new T.Group();
    dish.position.set(x,groundHeight(world,x,z)+h+.7,z);
    dish.rotation.set(.84,0,.32);
    const profile=Array.from({length:18},(_,i)=>new T.Vector2(i*.189,i*i*.004));
    const bowl=new T.Mesh(new T.LatheGeometry(profile,44),new T.MeshStandardMaterial({
      color:"#e7e9dd",side:T.DoubleSide,roughness:.43,metalness:.25}));
    bowl.castShadow=bowl.receiveShadow=true;dish.add(bowl);
    const mast=new T.Mesh(new T.CylinderGeometry(.095,.16,2.1,10),new T.MeshStandardMaterial({color:"#355069"}));
    mast.position.y=1.05;dish.add(mast);scene.add(dish);
  }
  const ocean=new T.Mesh(new T.PlaneGeometry(2000,2000),new T.ShaderMaterial({
    vertexShader:oceanVertex,fragmentShader:oceanFragment,uniforms:{instant:{value:0}},
  }));
  ocean.rotation.x=-Math.PI/2;ocean.position.y=-.19;scene.add(ocean);
  const sky=new T.Mesh(new T.SphereGeometry(420,30,18),new T.ShaderMaterial({
    vertexShader:skyVertex,fragmentShader:skyFragment,side:T.BackSide,depthWrite:false,
  }));
  sky.onBeforeRender=(_,__,camera)=>{sky.position.copy(camera.position);sky.updateMatrixWorld();};sky.renderOrder=-20;scene.add(sky);
  return {ocean,sky,streetFallback,crateFallback};
}
