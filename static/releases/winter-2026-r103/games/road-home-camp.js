import * as T from "./kovzone-renderer/three.module.min.js";
import {ArenaScene} from "./arena-scene.js";
import {jackets,hats} from "./ice-scene.js";
import {createCourierRider} from "./runner-character.js";

export function buildSeatedPlayer(stage,kind,pose={}) {
  const player=new T.Group();
  const seated={bob:0,leftLeg:-1.55,rightLeg:-1.58,leftArm:-.54,rightArm:-.63,headPitch:.09,lean:0,aim:0,...pose};
  const skater={hp:1,max_hp:1,id:"guest",x:0,z:0,ax:0,az:1,team:0,skater:true};
  if(kind==="ice")Object.assign(skater,{jacket:jackets[1],hat:hats[1]});
  // Read the same geometric parts the games draw into their WebGL batches.
  const sink={
    animator:{pose:()=>seated},
    camera:{yaw:0},
    dynamic:{box(){}},
    part(_batch,_player,x,y,z,w,h,d,color,_brightness,_emission,rx,rz){
      const shoe=h===.16&&w===.23;
      const shape=stage.guestPart(player,color,x,y-(shoe?.18:0),z,w,h,d);
      shape.rotation.set(shoe?0:rx,0,rz);
    },
  };
  ArenaScene.prototype.actor.call(sink,skater,null,0);
  return player;
}

export function buildCamp(stage,group) {
  const {m}=stage, fire=new T.Group();
  fire.position.set(.13,0,3.04);
  group.add(fire);

  const firewood=stage.guestPart(fire,"#654352",0,.126,0,.81,.19,.19);
  firewood.rotation.y=.62;
  stage.guestPart(fire,"#764a46",0,.164,0,.81,.17,.19).rotation.y=-.83;
  for(let i=0;i<9;i++){
    const a=i/9*Math.PI*2;
    const stone=stage.decor(fire,"rock",Math.cos(a)*.56,.087,Math.sin(a)*.52,.19+(i%3)*.033,.125,.207);
    stone.rotation.y=a;
  }

  const flame=new T.Group();
  flame.position.y=.23;
  fire.add(flame);
  for(let i=0;i<5;i++){
    const x=(i%3-1)*.142,z=(i%2-.5)*.167;
    const shape=stage.decor(flame,i%2?"flameInner":"flame",x,.24+(i%2)*.08,z,.15,.46+(i%2)*.18,.138);
    shape.rotation.z=(i-2)*.145;
  }
  const firelight=new T.PointLight(0xff9a42,13.4,6.2,2);
  firelight.position.y=.51;
  fire.add(firelight);
  const gleam=stage.light(fire,0,.36,0,0xff9838,2.38);
  gleam.material.opacity=.50;
  const sparks=Array.from({length:11},()=>stage.decor(fire,"ember",0,1,0,.018,.034,.018));

  const rider=createCourierRider((parent,w,h,d,mat,x,y,z)=>stage.guestPart(parent,mat,x,y,z,w,h,d),
    {coat:"#173958",red:"#cf3546",white:"#f6faff",skin:"#f1ba97",hair:"#302a31"});
  // The courier normally looks toward the back of the sleigh's camera.
  stage.guestPart(rider.rider,"#353045",-.10,1.42,-.238,.057,.063,.021);
  stage.guestPart(rider.rider,"#353045",.10,1.42,-.238,.057,.063,.021);
  const guests=[
    {figure:buildSeatedPlayer(stage,"arena"),x:-1.30,z:2.47},
    {figure:buildSeatedPlayer(stage,"ice"),x:1.55,z:2.47},
    {figure:rider.rider,x:.65,z:4.29,reverse:true},
  ];
  for(const {figure,x,z,reverse} of guests) {
    const seat=stage.decor(group,"log",x,.26,z,.87,.53,.78);
    seat.rotation.y=Math.atan2(fire.position.x-x,fire.position.z-z);
    stage.decor(group,"rock",x,.11,z,.58,.17,.53);
    figure.position.set(x,reverse?-.014:-.139,z);
    figure.scale.setScalar(.89);
    figure.rotation.y=seat.rotation.y+(reverse?Math.PI:0);
    group.add(figure);
  }
  return {flame,firelight,sparks,gleam};
}

export function animateCamp(camp,t,reduced) {
  const {flame,firelight,sparks,gleam}=camp;
  const a=reduced?1:1+Math.sin(t*13.4)*.10+Math.sin(t*6.37)*.07;
  flame.scale.set(.98+Math.sin(t*4.4)*.07,a,1);
  flame.rotation.y=Math.sin(t*3.4)*.18;
  firelight.intensity=13.4*a;
  gleam.material.opacity=.42*a;
  for (let i=0;i<sparks.length;i++){
    const age=(i/sparks.length+t*(.66+i%3*.13))%1;
    sparks[i].visible=!reduced&&age<.89;
    sparks[i].position.set(Math.sin(i*17+t*.91)*age*.46,.46+age*1.31,Math.cos(i*13+t*.61)*age*.38);
    sparks[i].scale.setScalar(.018*(1-age)+.007);
  }
}
