import {get,invalidateCache} from "../api.js";

export function rewardFeedback(root,audio,event) {
  const isSnow=event.kind==="snowflake";
  if(!event.silent)audio.play(isSnow?"snowflake":"clear",{level:.9});
  let badge=root.querySelector(".game-reward-pop");
  if(!badge){
    badge=document.createElement("div");
    badge.className="game-reward-pop";
    badge.setAttribute("role","status");
    root.append(badge);
  }
  badge.textContent=isSnow ? "+"+(event.amount||1)+" ❄" : "+"+event.amount+" К";
  badge.getAnimations().forEach(animation=>animation.cancel());
  badge.animate([{opacity:0,translate:"0 8px"},{opacity:1,translate:"0 0",offset:.18},
    {opacity:1,translate:"0 -6px",offset:.73},{opacity:0,translate:"0 -16px"}],
    {duration:1050,easing:"ease-out"});
  invalidateCache(path=>path.startsWith("/api/profile/me") || path.startsWith("/api/inventory") || path.startsWith("/api/arcade/winter-daily"));
  window.kov?.emit("arcade:reward",event);
  let profile = window.kov?.me;
  if (profile) {
    get("/api/profile/me",{force:true}).then(({user:data})=>{
      if(!data || !Number.isFinite(data.balance))return;
      if(window.kov.me!==profile)return;
      window.dispatchEvent(new CustomEvent("kov:data-mutated",{
        detail:{path:"/api/arcade/winter-daily",result:{user:data}}
      }));
    }).catch(()=>{});
  }
}
