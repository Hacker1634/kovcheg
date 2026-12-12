import {api,get} from "../api.js";
import {getSettings,useGameMusic,setMusicEnabled} from "../pages/settings.js";
import {GameAudio} from "./game-audio.js";
import {step} from "./runner-engine.js";
import {rewardFeedback} from "./arcade-reward-feedback.js";

const API = "/api/arcade/courier";
const track = new URL("../media/courier/christmas-rally.mp3",import.meta.url);
const preview = {tick:0,distance:0,x:0,lane:1,jump:0,lives:3,boost:0,immune:0,gifts:0,last:1,activity:0};

class CourierGame {
  constructor(modal, registerCleanup) {
    this.root = modal.querySelector(".runner-screen");
    this.layer = this.root.querySelector(".courier-layer");
    this.panel = this.root.querySelector(".courier-panel");
    this.hud = this.root.querySelector(".runner-stats");
    this.message = this.root.querySelector(".courier-message");
    this.audio = new GameAudio();
    this.music = useGameMusic(track);
    this.listeners = new AbortController();
    const opts = {signal:this.listeners.signal};
    this.root.addEventListener("click",event=>this.action(event.target.closest("button")?.dataset.action),opts);
    document.addEventListener("keydown",event=>this.key(event),opts);
    document.addEventListener("visibilitychange",()=>{if(document.hidden)this.pause();},opts);
    window.addEventListener("pagehide",()=>this.pause(),opts);
    const canvas = this.root.querySelector("canvas");
    canvas.addEventListener("pointerdown",event=>{
      canvas.setPointerCapture(event.pointerId);
      this.touch = [event.pointerId,event.clientX,event.clientY];
    },opts);
    canvas.addEventListener("pointerup",event=>{
      if(this.touch?.[0]!==event.pointerId) return;
      const dx=event.clientX-this.touch[1],dy=event.clientY-this.touch[2];
      if (dy < -22 && Math.abs(dy)>Math.abs(dx)) this.jump = true;
      else if (Math.abs(dx)>20) this.steer(Math.sign(dx));
      this.touch = null;
    },opts);
    canvas.addEventListener("pointercancel",()=>{this.touch=null;},opts);
    canvas.addEventListener("webglcontextlost",event=>{
      event.preventDefault();
      this.pause();
      this.show("Графика недоступна","Открой игру заново, чтобы продолжить сохранённый заезд.","Выйти","quit");
    },opts);
    registerCleanup(()=>this.destroy(),hidden=>{if(hidden)this.pause();});
    this.pending = [];
    this.phase = "menu";
    this.state = {...preview};
    this.snow = 0;
    this.seed = 19821;
    this.syncMusic();
    this.show("Чудесник","Зимняя трасса, три жизни. Свайп вбок — сменить полосу, вверх — прыгнуть. На клавиатуре — стрелки и пробел.","На трассу","start");
    this.panel.querySelector(".courier-primary").disabled=true;
    Promise.all([import("./runner-scene.js"),get(API+"/status",{force:true}).catch(()=>null)]).then(([module,daily])=>{
      if(this.disposed)return;
      this.scene = new module.RunnerScene(canvas);
      this.panel.querySelector(".courier-primary").disabled=false;
      if(daily)this.snow = daily.snowflakes;
    }).catch(()=>{
      if(!this.disposed)this.show("Графика недоступна","Для заезда нужна поддержка WebGL 2.","Выйти","quit");
    });
    this.raf = requestAnimationFrame(now=>this.frame(now));
  }

  show(title,description,label,action) {
    this.panel.querySelector("h2").textContent=title;
    this.panel.querySelector("p").textContent=description;
    const button=this.panel.querySelector(".courier-primary");
    button.disabled=false;
    button.textContent=label;
    button.dataset.action=action;
    this.layer.hidden=false;
  }

  syncMusic() {
    this.root.querySelector('[data-action="music"]').setAttribute("aria-pressed",String(!getSettings().musicPaused));
  }

  action(action) {
    if(!action)return;
    this.audio.unlock();
    if(action==="quit")window.closeModal();
    else if(action==="music"){
      setMusicEnabled(getSettings().musicPaused);
      this.syncMusic();
    } else if(action==="start" || action==="restart") this.start(action==="restart");
    else if(action==="pause") {
      if(this.phase==="paused")this.resume();
      else this.pause();
    } else if(action==="resume")this.resume();
  }

  async start(reset) {
    if(this.phase==="loading" || !this.scene)return;
    if(this.pending.length){
      await this.flush(true);
      if(this.pending.length)return;
    }
    this.phase="loading";
    try {
      const result = await api(API+"/start"+(reset?"?reset=true":""),{method:"POST"});
      if(this.disposed)return;
      this.token = result.token;
      this.seed = result.seed;
      this.state = result.state;
      this.ack = this.state.tick;
      this.target = this.state.lane;
      this.snow = result.snowflakes;
      this.lastSync=performance.now();
      this.previous={...this.state};
      this.restore();
      this.hud.hidden=false;
      this.root.querySelector('[data-action="pause"]').hidden=false;
      if (!this.state.lives) this.finish();
      else this.resume();
      this.flush();
    } catch(error) {
      if(this.disposed)return;
      this.phase="menu";
      this.show("Не удалось начать заезд",error.message,"Повторить","start");
    }
  }

  restore() {
    try {
      const saved=JSON.parse(localStorage.getItem("sled-v3:"+this.token));
      if(!saved || saved.tick>this.ack || saved.tick+saved.controls.length<=this.ack)return;
      this.pending=saved.controls.slice(this.ack-saved.tick);
      for(const control of this.pending)step(this.state,this.seed,control);
      this.target=this.state.lane;
      this.previous={...this.state};
    } catch {}
  }

  persist() {
    if(!this.token)return;
    try {
      if(this.pending.length)localStorage.setItem("sled-v3:"+this.token,JSON.stringify({tick:this.ack,controls:this.pending}));
      else localStorage.removeItem("sled-v3:"+this.token);
    } catch {}
  }

  pause() {
    if(this.phase!=="running")return;
    this.phase="paused";
    this.music.setLevel?.(.45);
    this.audio.silence();
    this.persist();
    this.flush(true);
    this.show("Пауза","Заезд продолжится с этого места.","Продолжить","resume");
  }

  resume() {
    this.phase="running";
    this.audio.unlock();
    this.music.setLevel?.(.72);
    this.layer.hidden=true;
    this.acc=0;
    this.lastFrame=performance.now();
    this.jump=false;
  }

  steer(dir) {
    if(this.phase==="running")this.target=Math.max(0,Math.min(2,this.target+dir));
  }

  key(event) {
    if(this.phase!=="running" || event.repeat)return;
    if (event.key==="Escape"){event.preventDefault();this.pause();return;}
    if(["ArrowLeft","ArrowRight","ArrowUp"," ","a","d","w"].includes(event.key))event.preventDefault();
    if(event.key==="ArrowLeft" || event.key==="a")this.steer(-1);
    if(event.key==="ArrowRight" || event.key==="d")this.steer(1);
    if(["ArrowUp"," ","w"].includes(event.key))this.jump=true;
  }

  notify(text,kind="success") {
    this.message.textContent=text;
    this.message.dataset.kind=kind;
    this.message.classList.add("is-visible");
    clearTimeout(this.messageTimer);
    this.messageTimer=setTimeout(()=>this.message.classList.remove("is-visible"),1400);
  }

  async flush(keepalive=false) {
    if(this.sending){
      if(keepalive) await this.sending.catch(()=>{});
      if(this.sending || !this.pending.length)return;
    }
    if(!this.pending.length)return;
    const controls=this.pending.slice(0,200), from=this.ack;
    this.lastSync=performance.now();
    this.persist();
    const request=api(API+"/progress",{method:"POST",body:JSON.stringify({token:this.token,from_tick:from,controls}),keepalive});
    this.sending=request;
    try {
      const result=await request;
      const consumed=result.state.tick-from;
      this.pending.splice(0,Math.max(0,consumed));
      if(consumed !== controls.length || !result.state.lives && this.state.lives) {
        this.state=result.state;
        for(const control of this.pending)step(this.state,this.seed,control);
        this.previous={...this.state};
        if(!this.state.lives && this.phase==="running") this.finish();
      }
      this.ack=result.state.tick;
      this.snow=result.snowflakes;
      this.persist();
      if(result.coins || result.added) {
        rewardFeedback(this.root,this.audio,result.coins
          ? {kind:"daily_reward",amount:result.coins}
          : {kind:"snowflake",amount:result.added,silent:true});
      }
    } catch(error) {
      if(!this.disposed && error.status!==425)this.notify("Синхронизация заезда…","warn");
    } finally {
      this.sending=null;
    }
  }

  finish() {
    this.phase="finished";
    this.show("Заезд завершён",Math.floor(this.state.distance/100)+" м · "+this.state.gifts+" подарков","Новый заезд","restart");
    this.flush(true);
  }

  frame(now) {
    if(this.disposed)return;
    const dt=Math.max(0,Math.min(.070,(now-(this.lastFrame??now))/1000));
    this.lastFrame=now;
    if(this.phase==="running"){
      this.acc+=dt;
      while(this.acc>=.05 && this.phase==="running"){
        if(this.pending.length>=235){this.pause();break;}
        this.acc-=.05;
        const control=this.target+(this.jump?4:0);
        this.jump=false;
        this.previous={...this.state};
        const events=step(this.state,this.seed,control);
        this.pending.push(control);
        for(const kind of events){
          if (kind==="flake" && (window.kov?.beta || this.snow>=25)) continue;
          this.scene.animatePickup(kind,this.state);
          this.audio.play({flake:"snowflake",gift:"gift",jump:"jump",rocket:"dash",hit:"down"}[kind]);
          if(kind==="hit"){
            this.root.classList.remove("runner-hit");
            void this.root.offsetWidth;
            this.root.classList.add("runner-hit");
          }
        }
        if(!this.state.lives){this.finish();break;}
        if(events.includes("flake") || now-this.lastSync>1750)this.flush();
      }
    } else if(this.pending.length && (this.phase==="paused" || this.phase==="finished") && now-this.lastSync>2500){
      this.flush(true);
    }
    if(this.scene && !document.hidden){
      const f=this.phase==="running"?Math.min(1,this.acc/.05):1;
      const prev=this.previous||this.state;
      this.scene.draw(this.state,this.seed,dt,prev.distance+(this.state.distance-prev.distance)*f,
        prev.x+(this.state.x-prev.x)*f,this.snow);
    }
    const hud = this.state.lives+"|"+this.state.gifts+"|"+this.snow;
    if(hud!==this.lastHud){
      this.lastHud=hud;
      this.hud.querySelector(".runner-hearts").textContent="♥".repeat(this.state.lives)+"♡".repeat(3-this.state.lives);
      this.hud.querySelector(".runner-gifts").textContent=this.state.gifts;
      this.hud.querySelector(".runner-snow").textContent=this.snow+"/25";
    }
    this.raf=requestAnimationFrame(t=>this.frame(t));
  }

  destroy() {
    this.disposed=true;
    this.persist();
    this.flush(true);
    cancelAnimationFrame(this.raf);
    clearTimeout(this.messageTimer);
    this.listeners.abort();
    this.audio.dispose();
    this.music.release();
    this.scene?.dispose();
  }
}

export function openSnowCourier({registerCleanup}) {
  const section = '<div class="courier-screen runner-screen">'+
    '<canvas class="courier-canvas" aria-label="Трасса Чудесника"></canvas>'+
    '<header class="courier-top runner-top"><button class="courier-icon-button" data-action="quit" aria-label="К играм">‹</button>'+
    '<div class="runner-stats" hidden><span class="runner-hearts" aria-label="Жизни"></span>'+
    '<span aria-label="Подарки">🎁 <strong class="runner-gifts"></strong></span><span aria-label="Снежинки">❄ <strong class="runner-snow"></strong></span></div>'+
    '<button class="courier-icon-button" data-action="music" aria-label="Музыка">♫</button>'+
    '<button class="courier-icon-button" data-action="pause" aria-label="Пауза" hidden>Ⅱ</button></header>'+
    '<div class="courier-message" role="status"></div><div class="courier-layer"><div class="courier-panel"><h2></h2><p></p>'+
    '<button class="courier-primary"></button></div></div></div>';
  const modal=window.kov.showModal(section,{label:"Чудесник"});
  modal.classList.add("courier-modal","runner-modal");
  modal.parentElement.classList.add("courier-modal-overlay");
  return new CourierGame(modal,registerCleanup);
}
