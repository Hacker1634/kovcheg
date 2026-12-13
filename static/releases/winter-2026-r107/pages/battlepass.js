import {get, post, versionedAssetUrl} from "../api.js";
import {GameAudio} from "../games/game-audio.js";
import {itemArtMarkup} from "../games/item-art.js";

const API="/api/battlepass";
const banner=new URL("../media/road-home/wordmark-season-2.png",import.meta.url).href;
const mounted=new WeakMap();

function element(tag,className,text) {
  const node=document.createElement(tag);
  node.className=className;
  if(text)node.textContent=text;
  return node;
}

class RoadHome {
  constructor(root,data,sceneLoader) {
    this.root=root;
    this.view=document.getElementById("view");
    this.data=data;
    this.total=data.season.total_levels;
    this.road=data.season.theme==="road-home";
    this.rewards=new Map(data.season.rewards.map(r=>[r.level,r]));
    this.stops=[];
    this.audio=new GameAudio();
    this.abort=new AbortController();
    this.last=0;
    try {
      this.firstVisit = sessionStorage.getItem("royal-pass-season") !== String(data.season.id);
    } catch { this.firstVisit = true; }

    const header=element("header","rh-header");
    const title=element("h1",this.road?"rh-sr-only":"rh-other-title",data.season.name);
    header.append(title);
    if(this.road){
      header.append(element("p","rh-season","Сезон 2"));
      const cover=element("img","rh-cover");
      cover.src=banner;
      cover.alt="";
      cover.width=1050;cover.height=221;
      header.append(cover);
    }
    const progress=element("div","rh-progress");
    this.levelText=element("span","rh-progress-level");
    this.xpText=element("span","rh-progress-xp");
    const meter=element("div","rh-meter");
    this.fill=element("span","rh-meter-fill");
    this.currentButton=element("button","rh-jump","↓");
    this.currentButton.setAttribute("aria-label","К текущему уровню");
    this.currentButton.type="button";
    meter.append(this.fill);
    progress.append(this.levelText,this.xpText,meter,this.currentButton);
    header.append(progress);

    this.route=element("section","rh-route");
    this.route.setAttribute("aria-label","Уровни пропуска");
    this.route.style.setProperty("--rh-count",String(this.total));
    this.surface=element("div","rh-surface");
    this.canvas=element("canvas","rh-canvas");
    this.canvas.setAttribute("aria-hidden","true");
    this.surface.append(this.canvas);
    this.view.parentElement.prepend(this.surface);
    const stops=element("ol","rh-stops");
    this.route.append(stops);
    this.live=element("div","rh-sr-only");
    this.live.setAttribute("role","status");
    this.live.setAttribute("aria-live","polite");

    for(let n=1;n<=this.total;n++) {
      const row=element("li","rh-row");
      row.style.setProperty("--row",String(n-1));
      row.id="rh-level-"+n;
      const btn=element("button","rh-stop");
      btn.type="button";
      const r=this.rewards.get(n);
      const render=itemArtMarkup({code:r?.item_code, icon:r?.icon});
      const icon=element(render ? "span" : "img","rh-fallback-icon");
      if(render) {
        icon.innerHTML=render;
      } else {
        icon.alt="";
        icon.loading="lazy";
        icon.src=versionedAssetUrl(r?.icon)||(r?.kind?.startsWith("coins")?"/static/img/ui/kovbaks.png":"/static/img/ui/box.svg");
      }
      const details=element("span","rh-details");
      const state=element("span","rh-state");
      const amount=r && !r.item_code?.startsWith("lootbox_") ? Number(r.value).toLocaleString("ru-RU") : "";
      details.setAttribute("aria-hidden","true");
      if(amount) details.append(element("span","rh-reward",amount));
      details.append(state);
      btn.append(icon,details);
      row.append(btn);
      stops.append(row);
      this.stops.push({row,btn,state,n,r});
    }
    root.classList.add("royal-page");
    root.replaceChildren(header,this.route,this.live);
    this.sync(data);
    this.fallbackPositions();

    const listener={signal:this.abort.signal};
    this.currentButton.addEventListener("click",()=>this.goToCurrent(true),listener);
    this.route.addEventListener("click",event=>{
      const btn=event.target.closest(".rh-stop");
      if(!btn)return;
      const stop=this.stops[Number(btn.dataset.level)-1];
      if(stop)this.action(stop);
    },listener);
    this.canvas.addEventListener("webglcontextlost",event=>{
      if(this.abort.signal.aborted)return;
      event.preventDefault();
      this.root.classList.remove("rh-painted");
      this.surface.classList.remove("rh-painted");
      this.painted=false;
      this.lost=true;
      this.pause();
    },listener);
    this.canvas.addEventListener("webglcontextrestored",()=>{
      this.lost=false;
      this.resume();
    },listener);
    document.addEventListener("visibilitychange",()=>{
      if(document.hidden)this.pause();else this.resume();
    },listener);
    this.tabHooks=[
      window.kov.onTabChange("battlepass",()=>this.pause()),
      window.kov.onTabShow("battlepass",()=>this.resume()),
    ];

    this.ready=Promise.all([sceneLoader(),import("../games/road-home-art.js").then(module=>module.loadRoadPrizes())])
      .then(([module,prizes])=>{
      if(this.abort.signal.aborted)return;
      this.xFor=module.roadX;
      this.worldStride=module.SLOPE*module.STEP;
      this.shoreTrim=this.road ? module.SHORE_TRIM/module.STEP : 0;
      this.width=0;
      this.fallbackPositions();
      this.scene=new module.RoadHomeScene(this.canvas,this.total,this.rewards,prizes);
      this.scene.setClaimed(this.data.claimed_rewards);
      this.resume();
    }).catch(()=>{});
    this.resume();
  }

  fallbackPositions() {
    for(const stop of this.stops) {
      const x=stop.n===this.total?.12:this.xFor?this.xFor(stop.n-1):Math.sin((stop.n-1)*.79-.32)*1.02;
      stop.row.style.setProperty("--rh-x",(x/(this.worldStride||5.852)).toFixed(4));
      stop.row.classList.toggle("rh-final",stop.n===this.total);
    }
  }

  sync(data) {
    this.data=data;
    this.active=Math.min(this.total,(data.current_level||0)+1);
    const reached=this.active===this.total, xp=reached?data.xp_for_level:data.current_xp;
    const percent=Math.max(0,Math.min(100,xp/Math.max(1,data.xp_for_level)*100));
    this.levelText.textContent="Уровень "+this.active+" / "+this.total;
    this.xpText.textContent=xp+" / "+data.xp_for_level+" XP";
    this.fill.style.width=percent+"%";
    const claimed=new Set(data.claimed_rewards);
    this.scene?.setClaimed(data.claimed_rewards);
    for(const stop of this.stops){
      const n=stop.n;
      const mode=stop.r && window.kov.beta?"preview":claimed.has(n)?"claimed":n>this.active?"locked":stop.r?"ready":"empty";
      stop.btn.dataset.level=n;
      stop.btn.dataset.mode=mode;
      stop.btn.setAttribute("aria-label","Уровень "+n+", "+(stop.r?.label||"")+": "+
        (mode==="preview"?"посмотреть награду":mode==="claimed"?"награда получена":mode==="ready"?"забрать награду":mode==="locked"?"закрыт":"без награды"));
      stop.btn.disabled=false;
      stop.state.textContent=mode==="claimed"?"✓":"";
      stop.btn.title=mode==="ready"?"Забрать "+(stop.r?.label||"награду"):"";

    }
  }

  async action(stop) {
    if (window.kov.beta) {
      if (stop.r) this.scene?.preview(stop.n);
      return;
    }
    if(this.pending)return;
    const mode=stop.btn.dataset.mode;
    if(mode!=="ready"){
      if(mode==="locked")window.kov.toast("Награда откроется на уровне "+stop.n);
      return;
    }
    this.audio.unlock();
    this.pending=true;
    stop.btn.disabled=true;
    stop.btn.setAttribute("aria-busy","true");
    try {
      await post(API+"/claim",{level:stop.n,season_id:this.data.season.id});
      if(this.abort.signal.aborted)return;
      this.scene?.claim(stop.n);
      this.audio.play(stop.n===this.total?"clear":"gift");
      this.live.textContent="Награда получена";
      window.kov.toast((stop.r?.label||"Награда")+" ×"+stop.r.value+" получено");
      this.sync({...this.data,claimed_rewards:[...new Set([...this.data.claimed_rewards,stop.n])]});
    } catch(error) {
      if(!this.abort.signal.aborted){
        window.kov.toast(error.message);
        this.sync(this.data);
      }
    } finally {
      stop.btn.removeAttribute("aria-busy");
      this.pending=false;
    }
  }

  goToCurrent(smooth=false) {
    const row=this.stops[this.active-1]?.row;
    if(!row || !this.view)return;
    const delta=row.getBoundingClientRect().top-this.view.getBoundingClientRect().top;
    const top=this.view.scrollTop+delta-this.view.clientHeight*.49;
    this.view.scrollTo({top:Math.max(0,top),
      behavior:smooth && Math.abs(delta)<this.view.clientHeight*3 && !matchMedia("(prefers-reduced-motion: reduce)").matches?"smooth":"instant"});
  }

  resume() {
    if(this.raf||this.lost||this.abort.signal.aborted||document.hidden||!this.root.offsetWidth)return;
    this.last=0;
    this.raf=requestAnimationFrame(now=>this.draw(now));
  }

  pause() {
    cancelAnimationFrame(this.raf);
    this.raf=0;
    this.audio.silence();
  }

  draw(now) {
    this.raf=0;
    if(!this.route.isConnected){
      this.destroy();
      if(mounted.get(this.root)===this)mounted.delete(this.root);
      return;
    }
    if(this.abort.signal.aborted || this.lost || document.hidden || !this.root.offsetWidth)return;
    const viewHeight=this.view.clientHeight, width=this.surface.clientWidth;
    if(viewHeight!==this.viewHeight || width!==this.width){
      this.viewHeight=viewHeight;this.width=width;
      this.stride=Math.round(Math.max(282,Math.min(418,width*.79)));
      this.shoreInset=this.road ? Math.round(Math.min(42,Math.max(28,viewHeight*.05))) : 0;
      this.lead=Math.round(Math.max(240,viewHeight*.55)-(this.shoreTrim||0)*this.stride)+this.shoreInset;
      this.route.style.setProperty("--rh-stride",this.stride+"px");
      this.route.style.setProperty("--rh-lead",this.lead+"px");
      this.route.style.setProperty("--rh-outro",Math.round(Math.max(245,viewHeight*.53))+"px");
    }
    if(this.firstVisit) {
      this.firstVisit=false;
      this.view.scrollTop=0;
      try { sessionStorage.setItem("royal-pass-season",String(this.data.season.id)); } catch {}
    }
    const dt=this.last?Math.min(.056,(now-this.last)/1000):0;
    this.last=now;
    if(this.scene){
      const sr=this.surface.getBoundingClientRect(), rr=this.route.getBoundingClientRect();
      if(sr.width>0 && sr.height>0){
        this.scene.render({width,height:sr.height,stride:this.stride,lead:this.lead,scroll:sr.top-rr.top,
          shoreInset:this.shoreInset,selected:this.active,dt});
        if(!this.painted){
          this.painted=true;
          this.root.classList.add("rh-painted");
          this.surface.classList.add("rh-painted");
        }
      }
    }
    this.resumeNext();
  }

  resumeNext() {
    if(this.scene)this.raf=requestAnimationFrame(now=>this.draw(now));
  }

  destroy() {
    this.pause();
    this.abort.abort();
    this.tabHooks.forEach(off=>off());
    this.scene?.dispose();
    this.surface.remove();
    this.audio.dispose();
  }
}

export async function renderBattlePass(root) {
  mounted.get(root)?.destroy();
  mounted.delete(root);
  root.classList.remove("bp-page");
  root.replaceChildren(element("div","rh-loading","Загрузка…"));
  try {
    const data=await get(API,{force:true});
    root.classList.add("royal-page");
    if(!data?.season){
      root.replaceChildren(element("div","rh-loading","Пропуск пока не активен"));
      return;
    }
    const pass=new RoadHome(root,data,()=>import("../games/road-home-scene.js"));
    mounted.set(root,pass);
    await pass.ready;
  } catch(error) {
    root.replaceChildren(element("div","rh-loading",error.message));
  }
}
