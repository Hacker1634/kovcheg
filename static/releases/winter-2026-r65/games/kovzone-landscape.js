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

function texture(renderer,name,kind) {
  const map=new T.TextureLoader().load(new URL(name+"-"+kind+".webp",ASSETS).href);
  map.wrapS=map.wrapT=T.RepeatWrapping;
  map.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy());
  if(kind==="color")map.colorSpace=T.SRGBColorSpace;
  return map;
}

export function landscapeMaterials(renderer) {
  const result={};
  for(const key of ["land","road","wall","wood","roof","sand","rock"]) {
    result[key]=new T.MeshStandardMaterial({
      map:texture(renderer,key,"color"),normalMap:texture(renderer,key,"normal"),
      normalScale:new T.Vector2(key==="wall"?.65:.86,key==="wall"?.65:.86),
      roughness:key==="roof"?.82:.94,vertexColors:true,
    });
  }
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
    const shade=.89+.135*Math.sin(px*.091+pz*.080)+.075*Math.cos(px*.075-pz*.148);
    paint.setRGB(shade*(.79+wet*.44),shade*(1.13-wet*.12),shade*(.73-wet*.12));
    colors.push(paint.r,paint.g,paint.b);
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

function roadNetwork(batch,world) {
  for(const [layer,[x,z,xx,zz,w]] of world.roads.entries()) {
    const d=Math.hypot(xx-x,zz-z),n=Math.ceil(d/2.5);
    const ux=(xx-x)/d,uz=(zz-z)/d,h=w/2;
    function point(t,side,raise) {
      const a=x+ux*d*t-uz*side,b=z+uz*d*t+ux*side;
      return [a,groundHeight(world,a,b)+raise+layer*.005,b];
    }
    for(let j=0;j<n;j++) {
      const a=j/n,b=(j+1)/n;
      batch.quad("sand",point(a,-h-.32,.029),point(a,h+.32,.029),point(b,h+.32,.029),point(b,-h-.32,.029),"#8e7b63",2.4);
      batch.quad("road",point(a,-h,.052),point(a,h,.052),point(b,h,.052),point(b,-h,.052),"#adb8bc",3.2);
      for(const side of [-h+.28,h-.28]) {
        batch.quad("paint",point(a,side-.028,.067),point(a,side+.028,.067),point(b,side+.028,.067),point(b,side-.028,.067),"#a8a79a");
      }
      if(j%3===0&&w>=4.7)batch.quad("paint",point(a,-.035,.068),point(a,.035,.068),point(b,.035,.068),point(b,-.035,.068),"#d6bd79");
    }
  }
}

function roof(batch,x,z,w,d,top,rise,tint,wallTone) {
  const left=x-w/2-.21,right=x+w/2+.21,north=z-d/2-.26,south=z+d/2+.26;
  const apex=top+rise;
  const a=[left,top,north],b=[x,apex,north],c=[right,top,north];
  const d0=[left,top,south],e=[x,apex,south],f=[right,top,south];
  batch.quad("roof",a,d0,e,b,tint,2.5);
  batch.quad("roof",b,e,f,c,tint,2.5);
  batch.polygon("wall",[a,b,c],wallTone);batch.polygon("wall",[d0,f,e],wallTone);
  for(const side of [-1,1]) {
    batch.primitive("paint",x,top-.063,z+side*(d/2+.165),w+.26,.175,.42,"#989e94");
    batch.primitive("trim",x+side*(w/2+.10),top-.075,z,.128,.13,d+.6,"#838982");
  }
  batch.primitive("trim",x,apex+.024,z,.15,.095,d+.67,"#545b5c");
}

function districts(batch,world,streetStock,crateStock) {
  for(const [x,z,w,d,lo,hi,palette] of world.walls) {
    const [wall,,type]=world.palette[palette];
    batch.primitive(type==="timber"?"wood":"wall",x,(lo+hi)/2,z,w,hi-lo,d,wall,
                    0,type==="timber"?2.2:3.6);
  }
  world.houses.forEach(([x,z,w,d,y,h,rise,palette,door],i)=>{
    const [wall,tiles,type]=world.palette[palette];
    const main=type==="metal"?"wall":"wood";
    batch.primitive(main,x,y-.09,z,w-.06,.17,d-.04,type==="metal"?"#c3c2b6":"#bd9d7a");
    roof(batch,x,z,w,d,y+h,rise,tiles,wall);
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
        if(i%3!==0) {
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
    if(i%3===1) {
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
      batch.primitive("paint",x,y+h*.61,z,w+.03,.58,d+.03,"#b5483d");
      batch.primitive("trim",x,y+h*.76,z,w+.56,.19,d+.56,"#525d5e");
      batch.primitive("glow",x,y+h*.84,z,w*.8,h*.148,d*.80,"#f4daa2");
      batch.primitive("trim",x,y+h*.94,z,w+.31,.24,d+.31,"#3e5567");
      batch.primitive("trim",x,y+h,z,.11,.65,.11,"#455355");
    } else if(id===1) {
      batch.primitive("wall",x,y+h*.44,z,w,h*.88,d,"#9faa9f");
      batch.primitive("trim",x,y+h+.2,z,.24,1.4,.24,"#344b52");
      batch.primitive("paint",x,y+h+.8,z,7,.19,.61,"#bac9c4",.48);
      for(let q=-3;q<=3;q++)batch.primitive("trim",x+q*.78,y+h+.86,z+q*.42,.085,.9,.13,"#51656b");
    } else if(id===2) {
      batch.primitive("trim",x,y+3.8,z,1.04,7.6,1.2,"#b69556");
      batch.primitive("trim",x-4.1,y+7.8,z,9.2,.42,.54,"#be9d61");
      batch.primitive("trim",x-7.9,y+5.87,z,.057,3.7,.055,"#4f514a");
      batch.primitive("trim",x-7.9,y+4.01,z,.82,.11,.36,"#4d5d53");
    } else {
      batch.primitive("wall",x,y+1.22,z,w,2.44,d,"#c1af98");
      batch.primitive("paint",x,y+2.57,z,w+.31,.22,d+.31,"#6f7d70");
      batch.primitive("trim",x,y+3.15,z,.11,1.03,.11,"#778376");
    }
  }
  const rnd=random(201);
  for(const [x,z,xx,zz,w] of world.roads) {
    const d=Math.hypot(xx-x,zz-z),n=Math.floor(d/17);
    for(let i=1;i<n;i++) {
      const t=i/n,side=i%2?1:-1;
      const px=lerp(x,xx,t)+(zz-z)/d*(w/2+.63)*side;
      const pz=lerp(z,zz,t)-(xx-x)/d*(w/2+.63)*side;
      if(world.houses.some(([a,b,ww,dd])=>Math.abs(px-a)<ww/2+.6&&Math.abs(pz-b)<dd/2+.6))continue;
      const y=groundHeight(world,px,pz);
      streetStock.primitive("trim",px,y+1.96,pz,.084,3.92,.085,"#526160");
      const yaw=Math.atan2(zz-z,xx-x)+side*Math.PI/2;
      streetStock.primitive("trim",px+Math.cos(yaw)*.27,y+3.93,pz+Math.sin(yaw)*.27,.63,.075,.11,"#526160",-yaw);
      if(rnd()<.84)streetStock.primitive("glow",px+Math.cos(yaw)*.53,y+3.9,pz+Math.sin(yaw)*.53,.23,.047,.17,"#d4bea0",-yaw);
    }
  }
}

function nearRoad(world,x,z) {
  return world.roads.some(([a,b,c,d,w])=>{
    const vx=c-a,vz=d-b,t=clamp(((x-a)*vx+(z-b)*vz)/(vx*vx+vz*vz),0,1);
    return Math.hypot(x-a-vx*t,z-b-vz*t)<w*.5+1.55;
  });
}

function vegetation(scene,world,mats) {
  const rnd=random(74201),pines=[],stones=[],tufts=[];
  for(let j=0;j<1080;j++) {
    const px=(rnd()-.5)*184,pz=(rnd()-.5)*184,y=groundHeight(world,px,pz);
    if(y<.03||nearRoad(world,px,pz)||world.houses.some(([x,z,w,d])=>Math.abs(px-x)<w/2+1.7&&Math.abs(pz-z)<d/2+1.7))continue;
    if(rnd()<.37 && pines.length<175)pines.push([px,pz,y,2.3+rnd()*5.4,rnd()*6.28]);
    else if(rnd()<.26&&stones.length<95)stones.push([px,pz,y,.37+rnd()*.72,rnd()*6.28]);
    else tufts.push([px,pz,y,.15+rnd()*.39,rnd()*6.28]);
  }
  const matrix=new T.Object3D();
  const trunk=new T.InstancedMesh(new T.CylinderGeometry(.13,.22,1,9,1),new T.MeshStandardMaterial({
    color:"#7b6251",map:mats.wood.map,roughness:.92,
  }),pines.length);
  const crownMaterial=new T.MeshStandardMaterial({color:"#9daf89",roughness:1,flatShading:false,vertexColors:false});
  // Tapered elliptical branch bundles form the edge silhouette.
  const cone=new T.SphereGeometry(1,16,10);
  const ps=cone.attributes.position;
  for(let i=0;i<ps.count;i++) {
    const x=ps.getX(i),y=ps.getY(i),z=ps.getZ(i);
    const bend=Math.atan2(z,x),reach=(1.15-y*.69)*(1+.14*Math.sin(bend*7)+.075*Math.sin(bend*12+y*13));
    ps.setXYZ(i,x*reach,y-.08*Math.abs(Math.sin(6*bend)),z*reach);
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
      const idx=i*5+level;
      crowns.setMatrixAt(idx,matrix.matrix);
      crowns.setColorAt(idx,new T.Color().setHSL(.247+.045*rnd(),.23+.12*rnd(),.228+level*.035+rnd()*.069));
    }
  });
  for(const group of [trunk,crowns]){group.castShadow=true;group.receiveShadow=true;scene.add(group);}
  const rockGeo=new T.IcosahedronGeometry(1,2);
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
 vec3 sky=mix(vec3(.57,.688,.74),vec3(.092,.284,.493),height);
 vec3 sun=normalize(vec3(-.62,.45,.37));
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
  batch.finish();lamps.finish();crates.finish();
  vegetation(scene,world,mats);
  const ocean=new T.Mesh(new T.PlaneGeometry(2000,2000),new T.ShaderMaterial({
    vertexShader:oceanVertex,fragmentShader:oceanFragment,uniforms:{instant:{value:0}},
  }));
  ocean.rotation.x=-Math.PI/2;ocean.position.y=-.19;scene.add(ocean);
  const sky=new T.Mesh(new T.SphereGeometry(420,30,18),new T.ShaderMaterial({
    vertexShader:skyVertex,fragmentShader:skyFragment,side:T.BackSide,depthWrite:false,
  }));
  sky.renderOrder=-20;scene.add(sky);
  return {ocean,sky,streetFallback,crateFallback};
}
