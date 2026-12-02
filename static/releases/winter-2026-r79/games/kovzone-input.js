export function stickAxes(x,z,dead=.15) {
  const length=Math.hypot(x,z);
  if(length<=dead)return [0,0];
  const scale=Math.min(1,(length-dead)/(1-dead))/length;
  return [x*scale,z*scale];
}

export function readPad(pad,previous=[]) {
  const button=i=>Boolean(pad.buttons[i]?.pressed||pad.buttons[i]?.value>.52);
  const held=Array.from({length:17},(_,i)=>button(i));
  const [x,z]=stickAxes(pad.axes[0]||0,-(pad.axes[1]||0));
  const [dx,dy]=stickAxes(pad.axes[2]||0,pad.axes[3]||0,.19);
  const actions=[];
  for(const [i,a] of [[0,"space"],[1,"heal"],[2,"pad-context"],[3,"switch"],[4,"reload"],[9,"map"]]) {
    if(held[i]&&!previous[i])actions.push(a);
  }
  return {x,z,dx,dy,aim:held[6],fire:held[7]||held[5],run:held[10],actions,held};
}

export function transportPose(battle,time) {
  const [sx,sz,ex,ez]=battle.route;
  const t=Math.max(0,Math.min(1,time/battle.flightDuration));
  return [sx+(ex-sx)*t,sz+(ez-sz)*t,battle.plane[2],Math.atan2(ex-sx,sz-ez)];
}

export function blendAngle(a,b,weight) {
  const delta=Math.atan2(Math.sin(b-a),Math.cos(b-a));
  return a+delta*weight;
}
