import { get, post } from "../api.js";
import { escapeText } from "../ui.js";
import { getSettings, useGameMusic } from "../pages/settings.js";
import { ZoneScene } from "./kovzone-scene.js";
import {pistonCycle} from "./kovzone-launch.js";
import { clamp, groundHeight } from "./kovzone-landscape.js";
import { ZoneAudio } from "./kovzone-audio.js";
import { stickAxes, readPad, transportPose, blendAngle } from "./kovzone-input.js";

const API="/api/arcade/kovzone";
const svg={
  back:"<path d='M19 12H5m7 7-7-7 7-7'/>",
  help:"<circle cx='12' cy='12' r='9'/><path d='M9 9a3 3 0 0 1 6 0c0 2.3-3 2.5-3 4m0 4h.01'/>",
  volume:"<path d='M4 9v6h4l5 4V5L8 9ZM16 9a4 4 0 0 1 0 6m2-8a7 7 0 0 1 0 10'/>",
  mute:"<path d='M4 9v6h4l5 4V5L8 9Zm12 1 5 5m-5 0 5-5'/>",
  close:"<path d='m6 6 12 12M18 6 6 18'/>",
  person:"<circle cx='12' cy='8' r='3'/><path d='M5 20v-2a4 4 0 0 1 4-4h6a4 4 0 0 1 4 4v2'/>",
  duo:"<path d='M4 21v-2a4 4 0 0 1 4-4h4a4 4 0 0 1 4 4v2m1-6a4 4 0 0 1 3 4v2'/><circle cx='10' cy='8' r='3.5'/><path d='M16 4.6a3.6 3.6 0 0 1 0 7'/>",
  ring:"<circle cx='12' cy='12' r='9'/><path d='M12 7v5l3 2'/>",
  armor:"<path d='M12 3 4.5 6v6c0 4.4 2.8 7.6 7.5 9 4.7-1.4 7.5-4.6 7.5-9V6Z'/>",
  med:"<path d='M8 7V5a1 1 0 0 1 1-1h6a1 1 0 0 1 1 1v2'/><rect x='2' y='7' width='20' height='14' rx='4'/><path fill='currentColor' stroke='none' d='M10.5 9.5h3v3h3v3h-3v3h-3v-3h-3v-3h3z'/>",
  hp:"<path d='M12 20c-1.4-1-8-5.5-8-10a4.3 4.3 0 0 1 8-2.3A4.3 4.3 0 0 1 20 10c0 4.5-6.6 9-8 10Z'/>",
  aim:"<path d='M3 9V5a2 2 0 0 1 2-2h4m6 0h4a2 2 0 0 1 2 2v4m0 6v4a2 2 0 0 1-2 2h-4M9 21H5a2 2 0 0 1-2-2v-4'/><circle cx='12' cy='12' r='4.4'/><circle cx='12' cy='12' r='.8' fill='currentColor'/>",
  shot:"<path fill='currentColor' stroke='none' fill-rule='evenodd' d='M12 2a10 10 0 1 1 0 20 10 10 0 1 1 0-20m0 2a8 8 0 1 0 0 16 8 8 0 1 0 0-16'/><path d='M12 1v6m0 10v6M1 12h6m10 0h6'/><circle cx='12' cy='12' r='2' fill='currentColor' stroke='none'/>",
  hop:"<circle cx='14' cy='4' r='2' fill='currentColor'/><path stroke-width='2.2' d='m4 10 4-4 5 3 4-1 3-5m-8 6-2 5 5-1 3 5m-8-4-3 5H3'/><path d='M3 22h7'/>",
  run:"<circle cx='16' cy='4' r='2' fill='currentColor'/><path d='M5 8h4l4-1 3 5h4m-7-5-3 6 5 3-1 5m-4-8-3 5H3' stroke-width='2.2'/><path d='M2 11h5m-6 3h4'/>",
  hand:"<path d='M8 13V6a1.2 1.2 0 0 1 2.4 0v5-6a1.2 1.2 0 0 1 2.4 0v6-5a1.2 1.2 0 0 1 2.4 0v5-2a1.2 1.2 0 0 1 2.4 0v6c0 3.5-2 5.8-4.8 5.8-2 0-3.6-.9-4.8-2.6l-3.4-4.4a1.2 1.2 0 0 1 2-1.4Z'/>",
  reload:"<path d='M3 11a9 9 0 0 1 15-6l2 3m0-5v5h-5M21 13a9 9 0 0 1-15 6l-2-3m0 5v-5h5' stroke-width='2'/>",
  map:"<path d='m4 6 5-2 6 2 5-2v14l-5 2-6-2-5 2V6Zm5-2v14m6-12v14'/>",
  car:"<path d='m5 11 2-5h10l2 5M4 11h16v7H4Zm2 7v2m12-2v2M7 14h2m6 0h2'/>",
  canopy:"<path d='M3 12a9 9 0 0 1 18 0c-1.8-1.7-4.2-1.7-6-.3-1.7-1.4-4.3-1.4-6 0-1.8-1.4-4.4-1.4-6 .3Zm1 1 7 8h2l7-8m-8 8v-9'/>",
  ammo:"<path d='m8 4-2 4v12h4V8L8 4Zm8 0-2 4v12h4V8l-2-4Z'/>",
  switch:"<path d='M4 8h16m-4-4 4 4-4 4M20 16H4m4-4-4 4 4 4'/>",
  cross:"<path d='m13 5-6 7h5l-1 7 6-9h-5z'/>",
  link:"<path d='M10 9H7a3 3 0 0 0 0 6h3m4-6h3a3 3 0 0 1 0 6h-3m-5-3h6'/>",
  signal:"<path d='M5 20v-3m5 3v-6m5 6V9m5 11V4'/>",
};
const icon=name=>`<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round">${svg[name]}</svg>`;
const control=(act,name,label,extra="")=>`<button type="button" class="kz-icon ${extra}" data-zone="${act}" title="${label}" aria-label="${label}">${icon(name)}</button>`;
const modalMarkup=`
<article class="kz-screen" data-scene="loading">
  <canvas class="kz-world" aria-label="Остров KOVZONE. Проведите по экрану для обзора."></canvas>
  <div class="kz-vignette" aria-hidden="true"></div>
  <header class="kz-top">
    ${control("back","back","Назад")}
    <span class="kz-mini-brand" aria-hidden="true">KOV<span>ZONE</span></span>
    <span class="kz-top-space"></span>
    ${control("volume","volume","Звук")}
    ${control("rules","help","Правила и управление")}
  </header>
  <div class="kz-hud" aria-live="off" hidden>
    <div class="kz-match">
      <span>${icon("person")} <b data-hud="alive">12</b></span>
      <span>${icon("ring")} <b data-hud="ring">0:00</b></span>
    </div>
    <button class="kz-minimap" type="button" data-zone="map" aria-label="Открыть карту"><canvas width="192" height="192"></canvas></button>
    <div class="kz-compass" aria-hidden="true"></div>
    <i class="kz-reticle" aria-hidden="true"></i>
    <div class="kz-life">
      <div class="kz-hitpoints"><i></i><b>100</b></div>
      <div class="kz-armor"><i></i></div>
    </div>
    <div class="kz-loadout">
      <button type="button" data-zone="switch" aria-label="Сменить оружие"><span data-hud="weapon"></span>${icon("switch")}</button>
      <span class="kz-clip"><strong data-hud="clip">—</strong><small data-hud="ammo"></small></span>
    </div>
    <p class="kz-message" role="status" aria-live="polite"></p>
    <button type="button" class="kz-context" data-zone="context" hidden></button>
    <button type="button" class="kz-flight" data-zone="flight" hidden></button>
    <div class="kz-hit" aria-hidden="true"></div>
  </div>
  <div class="kz-touch" hidden>
    <button type="button" class="kz-stick" aria-label="Движение"><i></i></button>
    <div class="kz-actions">
      ${control("aim","aim","Прицел")}
      ${control("run","run","Бег")}
      ${control("shoot","shot","Огонь","kz-fire")}
      ${control("hop","hop","Прыжок")}
      ${control("reload","reload","Перезарядка")}
      ${control("heal","med","Аптечка")}
    </div>
  </div>
  <div class="kz-pane"></div>
</article>`;

const phaseLabels={plane:"На борту",fall:"Свободное падение",chute:"Парашют",ground:"На земле",out:"Наблюдение"};
const hintLabels={revive:"Поднять напарника",leave_car:"Выйти",car:"Сесть в багги"};
const cueNames={heavy:"armor",med:"pickup",vector:"pickup",spark:"pickup",surge:"pickup",horizon:"pickup"};
const sprintKeys=["ShiftLeft","ShiftRight"];
const mobile=()=>matchMedia("(pointer: coarse)").matches || navigator.maxTouchPoints>1;
const setText=(el,value)=>{if(el.textContent!==String(value))el.textContent=String(value);};

function roomMarkup(lobby) {
  const team=lobby.mode==="duo";
  const groups=team?[0,1]:[null];
  const members=groups.map(group=>`<div class="kz-people">${team?`<h3>Команда ${group+1}</h3>`:""}${
    lobby.members.filter(m=>group===null||m.team===group).map(m=>
      `<span><i class="${m.ready?"ready":""}"></i>${escapeText(m.name)}${m.id===lobby.me?" · Вы":""}</span>`).join("")}
  </div>`).join("");
  return `<section class="kz-sheet kz-room">
    <h2>${team?"Дуэты":"Соло"}</h2>
    <button type="button" class="kz-room-code" data-zone="copy" aria-label="Скопировать код комнаты">${icon("link")} ${lobby.code}</button>
    <div class="kz-roster ${team?"kz-two":""}">${members}</div>
    ${team?'<button type="button" class="kz-quiet" data-zone="team">Сменить команду</button>':""}
    ${lobby.owner?`<label class="kz-bots"><span>Добавить ботов</span><input type="checkbox" role="switch" data-zone-bots ${lobby.bots?"checked":""}></label>
    <button class="kz-primary" type="button" data-zone="start">Начать матч</button>`:
      '<p class="kz-status">Ждём старта</p>'}
    <button type="button" class="kz-quiet" data-zone="leave">Покинуть комнату</button>
    <p class="kz-error" role="status"></p>
  </section>`;
}

function helpMarkup(current) {
  const rows=[
    ["canopy","Высадка","Выберите точку на карте и спрыгните с лодки. Управляйте падением. Парашют можно раскрыть раньше, чтобы пролететь дальше."],
    ["hand","Подобрать","Ищите припасы в домах. Вмещаются два вида оружия и четыре аптечки."],
    ["armor","Броня","Броня принимает часть урона. Усиленный жилет выдерживает больше."],
    ["med","Аптечка","Восстанавливает здоровье. Попадание прерывает лечение."],
    ["car","Багги","Сядьте в багги, чтобы быстрее пересечь остров. Напарник может занять второе место."],
    ["ring","Зона","Синий круг сужается. За его пределами постепенно теряется здоровье."],
    ["duo","Дуэты","Две команды по два игрока. Останьтесь последними. Упавшего напарника можно поднять, если оставаться рядом."],
    ["person","Соло","Побеждает последний выживший. После выбывания можно наблюдать за матчем."],
  ];
  return `<section class="kz-sheet kz-guide">
    <header><h2>Как играть</h2>${control("resume","close","Закрыть правила")}</header>
    <ul>${rows.map(([i,a,b])=>`<li>${icon(i)}<div><strong>${a}</strong><p>${b}</p></div></li>`).join("")}</ul>
    <details><summary>Управление</summary><p>На телефоне: стик слева, обзор свайпом справа. Кнопки прицела, огня и действий расположены рядом с большим пальцем.</p>
    <p>За компьютером: WASD — движение, мышь — обзор и огонь, правая кнопка — прицел. E — подобрать или сесть, R — перезарядить, F — аптечка, Q — сменить оружие, M — карта, Shift — бег, пробел — прыжок или высадка.</p><p>Геймпад: левый стик — движение, правый — обзор, A / × — прыжок, X / □ — действие, правый курок — огонь, левый — прицел.</p></details>
    <ul class="kz-symbols" aria-label="Иконки управления">¤{[
      ["shot","Огонь"],["aim","Прицел"],["run","Бег"],["hop","Прыжок"],["reload","Перезарядка"],
      ["switch","Смена оружия"],["ammo","Боезапас"],["map","Карта"]
    ].map(([label,text])=>§<li>¤{icon(label)} ¤{text}</li>§).join("")}</ul>
    <label class="kz-quality"><span>Графика</span><select data-quality aria-label="Качество графики">
      <option value="auto" ${current==="auto"?"selected":""}>Авто</option>
      <option value="high" ${current==="high"?"selected":""}>Высокая</option>
      <option value="low" ${current==="low"?"selected":""}>Экономная</option></select></label>
  </section>`;
}

class ZoneUI {
  constructor(modal,registerCleanup) {
    this.root=modal.querySelector(".kz-screen");
    this.canvas=this.root.querySelector(".kz-world");
    this.pane=this.root.querySelector(".kz-pane");
    this.hud=this.root.querySelector(".kz-hud");
    this.touch=this.root.querySelector(".kz-touch");
    this.minimap=this.root.querySelector(".kz-minimap canvas");
    this.mapContext=this.minimap.getContext("2d");
    this.message=this.root.querySelector(".kz-message");
    this.flight=this.root.querySelector(".kz-flight");
    this.context=this.root.querySelector(".kz-context");
    this.stick=this.root.querySelector(".kz-stick");
    this.knob=this.stick.querySelector("i");
    this.hp=this.root.querySelector(".kz-hitpoints");
    this.armor=this.root.querySelector(".kz-armor");
    this.hit=this.root.querySelector(".kz-hit");
    this.compass=this.root.querySelector(".kz-compass");
    this.fields=Object.fromEntries([...this.root.querySelectorAll("[data-hud]")].map(f=>[f.dataset.hud,f]));
    this.abort=new AbortController();
    this.mode="solo";this.yaw=0;this.pitch=-.12;
    this.moving={x:0,z:0};this.keys=new Set();this.pending=new Set();
    this.pad=null;this.padIndex=null;this.padHeld=[];this.flightRequest=null;
    
    this.clock=null;this.snapshots=[];
    this.socket=null;this.reconnect=null;this.attempt=0;this.pendingKey=0;
    this.lobby=null;this.frame=0;
    this.overlay="";this.drawn="";this.lastSent=0;this.lastEvent=0;this.lastPacketAt=0;this.seq=0;
    this.lastTime=0;this.lastPaint=0;this.lastAudio=0;this.idleFrame=0;this.foot=new Map();
    this.systemAudio=new ZoneAudio(getSettings);
    const previous=useGameMusic(new URL("../media/kovzone/quiet.ogg",import.meta.url).href);
    previous.setPaused(true);
    this.releaseMusic=()=>previous?.release?.();
    this.touchMode=mobile();
    this.root.classList.toggle("kz-touch-mode",this.touchMode);
    this.openedAt=performance.now();
    const meta=document.querySelector('meta[name="viewport"]');
    const value=meta?.content;
    if(meta)meta.content="width=device-width, initial-scale=1, viewport-fit=cover, maximum-scale=1, user-scalable=no";
    this.restoreViewport=()=>{if(meta&&value!=null)meta.content=value;};
    registerCleanup(()=>this.dispose(),hidden=>{
      this.stop();
      this.systemAudio.muted=hidden||this.silent;
      this.systemAudio.mix();
      if(!hidden)this.lastTime=0;
    },()=>this.beforeClose());
    document.documentElement.classList.add("kovzone-open");
    this.bind();
    this.ready=false;
    this.boot();
  }

  get battle(){return this.lobby?.battle;}
  get ended(){return this.battle?.phase==="finished";}
  get me(){return this.battle?.players.find(p=>p.id===this.lobby.me);}
  get playing(){return Boolean(this.ready&&this.battle&&!this.ended&&!this.overlay&&!this.exiting);}
  get lay(){return this.root.dataset.scene;}

  async boot() {
    this.pane.innerHTML='<div class="kz-loading"><i></i><span>Загрузка острова</span></div>';
    try {
      const data=await get(API+"/status",{cache:false});
      if(this.abort.signal.aborted)return;
      this.data=data;
      this.scene=new ZoneScene(this.canvas,data.map,event=>{
        event.preventDefault();
        if(!this.abort.signal.aborted){this.ready=false;this.error("Графика приостановлена");}
      });
      this.staticMap=this.renderPaperMap();
      await Promise.all([this.scene.prepare(this.abort.signal),this.systemAudio.preload]);
      if(this.systemAudio.loadError)throw Error("Не удалось загрузить звуки. Повторите вход.");
      if(this.abort.signal.aborted||this.scene.disposed)return;
      this.openedAt=performance.now();
      this.ready=true;
      this.drawn="";
      this.frame=requestAnimationFrame(now=>this.paint(now));
      this.syncTimer=setInterval(()=>this.sendControls(),48);
      this.receive(data.current||null);
      if(data.current)this.connect();

    } catch(error) {
      if(this.abort.signal.aborted)return;
      this.error(error.message==="Error creating WebGL context."?"Острову нужен WebGL 2":error.message||"Остров временно недоступен");
    }
  }

  listen(target,type,fn,options={}) {
    target.addEventListener(type,fn,{...options,signal:this.abort.signal});
  }

  bind() {
    this.listen(this.root,"click",e=>{
      const b=e.target.closest("[data-zone]");
      if(!b||b.disabled)return;
      this.systemAudio.open();
      if((e.pointerType==="touch"||e.detail!==0)&&performance.now()-(this.touchStamp?.get(b)??-Infinity)<700)return;
      this.act(b.dataset.zone,b);
    });
    this.listen(this.root,"change",e=>{
      if(e.target.matches("[data-zone-bots]"))this.command("/bots",{bots:e.target.checked});
      if(e.target.matches("[data-quality]"))this.scene?.setQuality(e.target.value);
    });
    this.listen(this.root,"submit",e=>{
      if(!e.target.matches(".kz-join"))return;
      e.preventDefault();
      this.systemAudio.open();this.command("/join",{code:String(new FormData(e.target).get("code")||"").trim().toUpperCase()},true);
    });
    const capture=(node,id)=>{try{node.setPointerCapture(id);}catch(_){}};
    this.listen(this.canvas,"pointerdown",e=>this.beginLook(e),{passive:false});
    this.listen(this.stick,"pointerdown",e=>{
      if(!this.playing||this.stickId!=null)return;
      e.preventDefault();
      this.systemAudio.open();
      this.stickId=e.pointerId;
      capture(this.stick,e.pointerId);
      this.direction(e);
      this.sendControls(true);
    },{passive:false});
    const trigger=this.root.querySelector(".kz-fire");
    this.listen(trigger,"pointerdown",e=>{
      if(!this.playing||this.fireId!=null)return;
      e.preventDefault();this.systemAudio.open();
      this.fireId=e.pointerId;
      capture(trigger,e.pointerId);
      this.fire=true;this.sendControls(true);
    },{passive:false});
    this.listen(document,"pointermove",e=>{
      if(e.pointerId===this.stickId)this.direction(e);
      if(this.look?.id!==e.pointerId)return;
      this.turn(e.clientX-this.look.x,e.clientY-this.look.y,true);
      this.look={id:e.pointerId,x:e.clientX,y:e.clientY};
    },{capture:true});
    for(const event of ["pointerup","pointercancel"])this.listen(document,event,e=>{
      if(this.look?.id===e.pointerId)this.look=null;
      if(this.stickId===e.pointerId){this.zeroStick();this.sendControls(true);}
      if(this.fireId===e.pointerId){this.fireId=null;this.fire=false;this.sendControls(true);}
    },{capture:true});
    this.touchStamp=new WeakMap();
    for(const button of this.root.querySelectorAll(".kz-actions [data-zone]:not(.kz-fire),[data-zone=switch]")){
      this.listen(button,"pointerdown",e=>{
        if(e.pointerType==="mouse"||!this.playing||button.disabled)return;
        e.preventDefault();e.stopPropagation();
        this.touchStamp.set(button,performance.now());
        capture(button,e.pointerId);
        this.act(button.dataset.zone,button);
      },{passive:false});
    }
    for(const button of [this.flight,this.context]) {
      this.listen(button,"pointerup",e=>{
        if(e.pointerType!=="touch"||button.hidden||button.disabled)return;
        this.touchStamp.set(button,performance.now());
        this.systemAudio.open();
        this.act(button.dataset.zone,button);
      });
    }
    this.listen(this.root,"pointerdown",e=>{
      if(this.ready&&e.pointerType==="touch"&&!this.touchMode){
        this.touchMode=true;
        this.root.classList.add("kz-touch-mode");
        this.renderPane();
      }
    },{capture:true});
    this.listen(document,"pointerlockchange",()=>{
      if(document.pointerLockElement!==this.canvas){this.fire=this.desktopAim=false;}
    });
    this.listen(document,"mousemove",e=>{
      if(this.playing&&document.pointerLockElement===this.canvas)this.turn(e.movementX,e.movementY,false);
    });
    this.listen(window,"mouseup",e=>{
      if(e.button===0)this.fire=false;
      if(e.button===2)this.desktopAim=false;
    });
    this.listen(this.canvas,"contextmenu",e=>e.preventDefault());
    this.listen(document,"keydown",e=>this.key(e,true),{capture:true});
    this.listen(document,"keyup",e=>this.key(e,false),{capture:true});
    this.listen(window,"blur",()=>this.stop());
    this.listen(window,"orientationchange",()=>this.stop());
    this.listen(document,"visibilitychange",()=>{if(document.hidden)this.stop();});
    this.listen(this.stick,"lostpointercapture",e=>{
      if(this.stickId===e.pointerId){this.zeroStick();this.sendControls(true);}
    });
    this.listen(trigger,"lostpointercapture",e=>{
      if(this.fireId===e.pointerId){this.fireId=null;this.fire=false;this.sendControls(true);}
    });
    this.listen(this.root,"dblclick",e=>e.preventDefault(),{passive:false});
    this.listen(this.root,"gesturestart",e=>e.preventDefault(),{passive:false});
  }

  beginLook(e) {
    if(!this.playing)return;
    if(e.pointerType==="mouse") {
      if(e.button===2){this.desktopAim=true;return;}
      if(e.button!==0)return;
      this.systemAudio.open();
      if(document.pointerLockElement===this.canvas)this.fire=true;
      else {
        try { this.canvas.requestPointerLock()?.catch?.(()=>{}); } catch(_){}
        this.look={id:e.pointerId,x:e.clientX,y:e.clientY};
      }
      return;
    }
    e.preventDefault();
    this.systemAudio.open();
    if(this.look&&this.look.id!==e.pointerId)return;
    this.look={id:e.pointerId,x:e.clientX,y:e.clientY};
    try { this.canvas.setPointerCapture(e.pointerId); } catch(_) {}
  }

  turn(dx,dy,touch) {
    if(!this.playing)return;
    const rel=touch?.0068:.0026;
    const factor=(this.desktopAim||this.touchAim)?.65:1;
    this.yaw=(this.yaw+dx*rel*factor+Math.PI*3)%(Math.PI*2)-Math.PI;
    this.pitch=clamp(this.pitch-dy*rel*factor,-1.36,1.07);
  }

  direction(e) {
    const box=this.stick.getBoundingClientRect(),radius=box.width*.37;
    const x=(e.clientX-box.left-box.width*.5)/radius,z=(e.clientY-box.top-box.height*.5)/radius;
    const strength=Math.max(1,Math.hypot(x,z));
    const [mx,mz]=stickAxes(x,-z,.09);
    this.moving={x:mx,z:mz};
    this.knob.style.transform="translate("+x/strength*radius+"px,"+z/strength*radius+"px)";
  }

  zeroStick() {
    this.stickId=null;this.moving={x:0,z:0};this.knob.style.transform="";
  }

  key(e,down) {
    if(this.abort.signal.aborted||/^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName))return;
    if(e.code==="Escape"&&down&&this.overlay) {
      e.preventDefault();e.stopImmediatePropagation();this.setOverlay("");return;
    }
    if(!this.playing)return;
    const special={KeyE:"context",KeyQ:"switch",KeyR:"reload",KeyF:"heal",KeyM:"map",Space:"space"};
    const movement=["KeyW","KeyA","KeyS","KeyD","ArrowUp","ArrowDown","ArrowLeft","ArrowRight",...sprintKeys];
    if(!movement.includes(e.code)&&!special[e.code])return;
    e.preventDefault();e.stopImmediatePropagation();
    if(down){this.keys.add(e.code);if(!e.repeat&&special[e.code])this.act(special[e.code]);}
    else this.keys.delete(e.code);
  }

  stop() {
    this.fire=this.desktopAim=this.touchAim=this.touchRun=false;
    this.zeroStick();this.keys.clear();this.pending.clear();this.look=null;this.fireId=null;this.pad=null;
    if(document.pointerLockElement===this.canvas)document.exitPointerLock?.();
    this.sendControls(true);
  }

  controls() {
    const any=(...keys)=>keys.some(x=>this.keys.has(x));
    const x=clamp(this.moving.x+(this.pad?.x||0)+Number(any("KeyD","ArrowRight"))-Number(any("KeyA","ArrowLeft")),-1,1);
    const z=clamp(this.moving.z+(this.pad?.z||0)+Number(any("KeyW","ArrowUp"))-Number(any("KeyS","ArrowDown")),-1,1);
    return {x,z,yaw:this.yaw,pitch:this.pitch,run:Boolean(this.touchRun||this.pad?.run||any(...sprintKeys)),
      fire:Boolean(this.fire||this.pad?.fire),aim:Boolean(this.desktopAim||this.touchAim||this.pad?.aim)};
  }

  pollGamepad(dt) {
    let pads;
    try{pads=Array.from(navigator.getGamepads?.()||[]).filter(p=>p?.connected&&p.mapping==="standard");}
    catch(_){return;}
    const pad=pads.find(p=>p.index===this.padIndex)||pads.find(p=>p.axes.some(a=>Math.abs(a)>.2)||p.buttons.some(b=>b.pressed));
    if(!pad){this.pad=null;this.padIndex=null;this.padHeld=[];return;}
    if(pad.index!==this.padIndex){this.padIndex=pad.index;this.padHeld=[];}
    const state=readPad(pad,this.padHeld);
    this.padHeld=state.held;
    if(!this.playing){
      this.pad=null;
      if(this.overlay==="map"&&state.actions.includes("map"))this.setOverlay("");
      return;
    }
    this.pad=state;
    this.turn(state.dx*430*dt,state.dy*360*dt,true);
    for(const action of state.actions) {
      this.systemAudio.open();
      this.act(action==="pad-context"?(this.context.hidden?"reload":"context"):action);
    }
  }

  async requestFlight(action) {
    if(this.flightRequest)return;
    const request={action,code:this.lobby.code};
    this.flightRequest=request;
    this.flight.disabled=true;
    try {
      await post(API+"/flight",{action});
    } catch(error) {
      if(this.abort.signal.aborted||this.lobby?.code!==request.code)return;
      if(this.socket?.readyState===WebSocket.OPEN){
        this.pending.add(action);this.sendControls(true);
      }else this.say(error.message||"Не удалось выполнить высадку");
    } finally {
      if(this.flightRequest===request){this.flightRequest=null;this.flight.disabled=false;}
    }
  }

  sendControls(force=false) {
    const socket=this.socket;
    if(socket?.readyState!==WebSocket.OPEN)return;
    const now=performance.now();
    if(!this.battle||this.ended||document.hidden) {
      if(now-this.lastSent>4500){socket.send('{"type":"ping"}');this.lastSent=now;}
      return;
    }
    if(!force&&now-this.lastSent<39)return;
    if(socket.bufferedAmount>8000)return;
    const normal=this.playing?this.controls():{x:0,z:0,yaw:this.yaw,pitch:this.pitch,run:false,fire:false,aim:false};
    socket.send(JSON.stringify({type:"input",seq:++this.seq,...normal,actions:[...this.pending]}));
    this.pending.clear();this.lastSent=now;
  }

  async connect() {
    if(!this.lobby||this.socket||this.pendingKey||this.abort.signal.aborted)return;
    const key=++this.seq;
    this.pendingKey=key;
    try {
      const result=await post(API+"/ticket",{});
      if(this.pendingKey!==key||this.abort.signal.aborted||!this.lobby)return;
      const url=new URL(result.path,location.href);
      url.protocol=location.protocol==="https:"?"wss:":"ws:";
      const socket=new WebSocket(url);
      this.socket=socket;
      socket.addEventListener("open",()=>{if(this.socket===socket)socket.send(JSON.stringify({ticket:result.ticket}));});
      socket.addEventListener("message",e=>{
        if(this.socket!==socket)return;
        let packet;try{packet=JSON.parse(e.data);}catch(_){return;}
        if(packet.type==="left"){
          this.socket=null;this.receive(null);return;
        }
        if(packet.type==="state"){
          this.attempt=0;this.receive(packet);
        }
      });
      socket.addEventListener("close",e=>{
        if(this.socket!==socket)return;
        this.socket=null;this.stop();
        if(e.code===4001){
          this.displaced=true;this.error("Игра открыта в другом окне");return;
        }
        this.recover();
      });
    } catch(error) {
      if(error.status===404){this.receive(null);return;}
      this.recover();
    } finally {
      if(this.pendingKey===key)this.pendingKey=0;
    }
  }

  recover() {
    if(this.abort.signal.aborted||!this.lobby)return;
    clearTimeout(this.reconnect);
    this.say("Восстанавливаем связь");
    const delay=Math.min(7200,550*2**this.attempt++);
    this.reconnect=setTimeout(()=>this.connect(),delay);
  }

  async command(path,body={},connection=false) {
    if(this.busy)return;
    this.busy=true;
    try {
      const value=await post(API+path,body);
      if(this.abort.signal.aborted)return;
      if(path==="/leave") {
        this.socket?.close(1000);this.socket=null;
        clearTimeout(this.reconnect);
        this.drawn="";this.setOverlay("");this.receive(null);
      } else {
        this.receive(value);
        if(connection)this.connect();
      }
    } catch(error){
      const message=error.message||"Не удалось выполнить действие";
      const target=this.pane.querySelector(".kz-error");
      if(target)setText(target,message);else this.say(message);
    } finally {this.busy=false;}
  }

  receive(state) {
    const previous=this.battle,prevMe=this.me;
    if(previous&&state?.battle&&this.lobby.code===state.code&&state.battle.tick<previous.tick)return;
    this.lobby=state;this.lastPacketAt=performance.now();
    const battle=this.battle,player=this.me;
    if(battle&&(!previous||previous.tick!==battle.tick)) {
      if(!previous){this.snapshots=[];this.clock=battle.time;}
      this.snapshots.push({time:battle.time,players:battle.players,cars:battle.cars});
      if(this.snapshots.length>4)this.snapshots.shift();
      this.sampledAt=this.lastPacketAt;
    }
    if(!previous&&battle) {
      this.lastEvent=0;this.foot.clear();
      clearTimeout(this.sayAt);this.message.textContent="";
      this.yaw=player?.yaw||0;this.pitch=-.10;
      this.rendered=null;
      this.overlay="";this.drawn="";
    }
    if(battle){
      const listener=player?{...player,...this.rendered,yaw:this.yaw}:null;
      for(const event of battle.events)if(event.id>this.lastEvent){
        this.lastEvent=event.id;this.onEvent(event,listener);
      }

      if(this.ended&&previous?.phase!=="finished")this.systemAudio.token("finish",player?.team===battle.winner?.95:.44);
    } else {
      this.lastEvent=0;this.rendered=null;this.clock=null;this.snapshots=[];
      clearTimeout(this.sayAt);this.message.textContent="";delete this.root.dataset.stage;
    }
    this.renderPane();
  }

  setOverlay(value) {
    this.overlay=value;
    this.drawn="";this.stop();this.renderPane();
  }

  beforeClose() {
    if(this.allowExit||this.displaced||!this.battle||this.ended)return true;
    if(this.overlay&&this.overlay!=="confirm"){this.setOverlay("");return false;}
    this.setOverlay("confirm");return false;
  }

  act(action,button) {
    if(!this.ready&&!["back","retry","exit"].includes(action))return;
    if(action==="back") {
      if(this.overlay)this.setOverlay("");else window.closeModal();
    } else if(action==="volume") {
      this.silent=!this.silent;
      this.systemAudio.muted=this.silent;
      button.innerHTML=icon(this.silent?"mute":"volume");
      button.setAttribute("aria-pressed",String(this.silent));this.systemAudio.mix();
    } else if(action==="rules") this.setOverlay("rules");
    else if(action==="resume") this.setOverlay("");
    else if(action==="map"&&this.battle)this.setOverlay(this.overlay==="map"?"":"map");
    else if(action==="exit"){
      this.allowExit=true;window.closeModal();
    } else if(action==="mode") {
      this.mode=button.dataset.mode;this.drawn="";this.renderPane();
    } else if(action==="create") {
      this.command("/rooms",{mode:this.mode,bots:Boolean(this.pane.querySelector("[data-create-bots]")?.checked)},true);
    } else if(["start","leave","team","lobby"].includes(action))this.command("/"+action);
    else if(action==="copy") {
      navigator.clipboard?.writeText(this.lobby.code).then(()=>this.say("Код скопирован")).catch(()=>this.say(this.lobby.code));
    } else if(action==="retry"){
      window.closeModal();setTimeout(()=>document.querySelector('[data-game="kovzone"]')?.click(),120);
    } else if(this.playing) {
      if(action==="aim") {
        this.touchAim=!this.touchAim;button?.setAttribute("aria-pressed",String(this.touchAim));
      } else if(action==="run"){
        this.touchRun=!this.touchRun;button?.setAttribute("aria-pressed",String(this.touchRun));
      } else if(action==="flight"||action==="space") {
        const stage=this.me?.stage;
        if(stage==="plane")this.requestFlight("jump");
        else if(stage==="fall")this.requestFlight("chute");
        else if(stage==="ground"&&action==="space")this.pending.add("hop");
      } else if(action==="context"){
        if(this.me?.stage==="ground")this.pending.add("interact");
      } else if(["reload","heal","switch","hop"].includes(action))this.pending.add(action);
      this.sendControls(true);
    }
  }

  error(message) {
    this.pane.innerHTML=`<section class="kz-sheet"><h2>KOVZONE</h2><p role="status">${escapeText(message)}</p>
      <button type="button" class="kz-primary" data-zone="retry">Открыть снова</button>
      <button type="button" class="kz-quiet" data-zone="exit">Выйти</button></section>`;
    this.ready=false;this.drawn="error";this.hud.hidden=true;this.touch.hidden=true;
  }

  renderPane() {
    if(!this.ready)return;
    let key,html="";
    const battle=this.battle;
    const menu=this.root.querySelector(".kz-top");
    menu.classList.toggle("kz-in-match",Boolean(battle&&!this.ended));
    this.root.dataset.scene=!battle?"menu":this.ended?"result":"play";
    if(this.overlay==="rules"){
      key="rules";html=helpMarkup(this.scene.userQuality);
    }else if(this.overlay==="map"){
      key="map";html=`<section class="kz-sheet kz-atlas"><header><h2>Остров</h2>${control("resume","close","Закрыть карту")}</header><canvas width="630" height="630" aria-label="Карта острова и границы зоны"></canvas></section>`;
    }else if(this.overlay==="confirm"){
      key="confirm";html='<section class="kz-sheet kz-confirm"><h2>Покинуть матч?</h2><button type="button" class="kz-primary" data-zone="resume">Остаться</button><button type="button" class="kz-quiet" data-zone="exit">Выйти</button></section>';
    }else if(this.ended){
      const p=this.me;
      key="result"+battle.tick;
      html=`<section class="kz-sheet kz-finish"><h2>${p?.team===battle.winner?"Победа":p?.place?"Место "+p.place:"Матч завершён"}</h2>
      <div><span>${p?.kills||0} <small>устранений</small></span><span>${battle.personal?.damage||0} <small>урона</small></span></div>
      ${this.lobby.owner?'<button type="button" class="kz-primary" data-zone="lobby">В комнату</button>':""}
      <button type="button" class="kz-quiet" data-zone="exit">К играм</button></section>`;
    }else if(this.lobby&&!battle){
      key="room"+JSON.stringify([this.lobby.code,this.lobby.mode,this.lobby.bots,this.lobby.owner,this.lobby.members]);
      html=roomMarkup(this.lobby);
    }else if(!battle){
      key="menu"+this.mode;
      html=`<section class="kz-sheet kz-entry">
        <h1>KOV<span>ZONE</span></h1>
        <div class="kz-modes" role="group" aria-label="Режим">
          ${[["solo","person","Соло"],["duo","duo","Дуэты 2 × 2"]].map(([id,i,label])=>
            `<button type="button" data-zone="mode" data-mode="${id}" aria-pressed="${id===this.mode}">${icon(i)}${label}</button>`
          ).join("")}
        </div>
        <label class="kz-bots"><span>Добавить ботов</span><input type="checkbox" role="switch" data-create-bots checked></label>
        <button type="button" data-zone="create" class="kz-primary">Создать комнату</button>
        <form class="kz-join"><input aria-label="Код комнаты" placeholder="Код комнаты" name="code" maxlength="6" minlength="6" autocomplete="off" autocapitalize="characters" required><button type="submit">Войти</button></form>
        <p class="kz-error" role="status"></p>
      </section>`;
    }else key="match";
    if(key!==this.drawn){
      this.drawn=key;this.pane.innerHTML=html;
      this.pane.hidden=!html;
    }
    this.hud.hidden=!battle||this.ended||Boolean(this.overlay);
    this.touch.hidden=this.hud.hidden||!this.touchMode||this.me?.stage==="out"||this.me?.stage==="plane";
  }

  say(text,duration=2350) {
    if(!text)return;
    clearTimeout(this.sayAt);
    this.message.textContent=text;
    this.sayAt=setTimeout(()=>{this.message.textContent="";},duration);
  }

  onEvent(e,listener) {
    const own=e.actor===this.lobby?.me,battle=this.battle;
    if(e.kind==="fire") {
      this.scene?.effect(e);this.systemAudio.spatial(e.item,e,listener,own?1:.82);
      if(own)this.scene.recoil=true;
    } else if(e.kind==="pickup"){
      this.systemAudio.spatial(cueNames[e.item]||e.item,e,listener,own?1:.47);
      if(own)this.say(this.data.items[e.item]);
    } else if(e.kind==="hit") {
      if(own){this.systemAudio.token("hurt");this.pingHurt();}
      else if(e.source===this.lobby.me){
        this.systemAudio.token("hit");this.root.classList.add("kz-hitmark");
        clearTimeout(this.removeMark);this.removeMark=setTimeout(()=>this.root.classList.remove("kz-hitmark"),150);
      }
    } else if(e.kind==="out"){
      if(own)this.say("Вы выбыли");
      else if(e.source===this.lobby.me)this.say("Соперник выбыл");
      this.systemAudio.spatial("out",e,listener,own?1:.58);
    } else {
      this.systemAudio.spatial(e.kind,e,listener,own?1:.49);
    }
    this.lastEvent=Math.max(this.lastEvent,e.id,battle?.events[0]?.id||0);
  }

  pingHurt() {
    this.hit.classList.add("kz-hurt");
    clearTimeout(this.removeHurt);this.removeHurt=setTimeout(()=>this.hit.classList.remove("kz-hurt"),240);
  }

  renderPaperMap() {
    const world=this.data.map,size=440;
    const canvas=document.createElement("canvas");
    canvas.width=canvas.height=size;
    const ctx=canvas.getContext("2d");
    const scale=size/(world.boundary*2);
    const xy=value=>(value+world.boundary)*scale;
    ctx.fillStyle="#4a6d75";ctx.fillRect(0,0,size,size);
    const step=world.step*scale;
    for(let z=0;z<world.grid;z++)for(let x=0;x<world.grid;x++) {
      const height=world.heights[z*world.grid+x],v=Math.round(clamp(height*13,-15,38));
      ctx.fillStyle=height<-.18?"#54777b":"rgb("+(102+v)+","+(119+v)+","+(89+v)+")";
      ctx.fillRect(x*step,z*step,step+.7,step+.7);
    }
    ctx.lineCap="round";
    for(const [x,z,xx,zz,w] of world.roads) {
      ctx.strokeStyle="#a6a79c";ctx.lineWidth=w*scale*.60;
      ctx.beginPath();ctx.moveTo(xy(x),xy(z));ctx.lineTo(xy(xx),xy(zz));ctx.stroke();
    }
    ctx.fillStyle="#3c544d";
    for(const [x,z,,h] of world.scenery.trees){
      ctx.beginPath();ctx.arc(xy(x),xy(z),h*scale*.24,0,Math.PI*2);ctx.fill();
    }
    ctx.fillStyle="#866549";
    for(const [,x,z,w,d] of world.fixtures||[])ctx.fillRect(xy(x-w/2),xy(z-d/2),w*scale,d*scale);
    ctx.fillStyle="#353943";
    for(const [x,z,w,d] of world.houses)ctx.fillRect(xy(x-w/2),xy(z-d/2),w*scale,d*scale);
    return canvas;
  }

  drawMap(canvas,large=false) {
    if(!canvas||!this.battle||!this.staticMap)return;
    const c=canvas.getContext("2d"),s=canvas.width,world=this.data.map,g=this.battle,k=s/(world.boundary*2);
    const px=n=>(n+world.boundary)*k;
    c.clearRect(0,0,s,s);c.drawImage(this.staticMap,0,0,s,s);
    const ring=(z,color,width)=>{c.beginPath();c.arc(px(z[0]),px(z[1]),z[2]*k,0,Math.PI*2);c.strokeStyle=color;c.lineWidth=width;c.stroke();};
    ring(g.zone,"#e0f5ff",large?3:2.25);
    c.setLineDash([s/67,s/72]);ring(g.next,"#82d5f9",large?2.8:1.8);
    if(g.time<g.flightDuration){
      const [x,z,xx,zz]=g.route;
      const angle=Math.atan2(zz-z,xx-x),len=Math.hypot(xx-x,zz-z)*k;
      const progress=clamp(g.time/g.flightDuration,0,1);
      c.save();c.translate(px(x),px(z));c.rotate(angle);
      c.strokeStyle="#ffe19c";c.lineWidth=large?3:1.9;
      c.shadowColor="#102032";c.shadowBlur=3;
      c.beginPath();c.moveTo(0,0);c.lineTo(len,0);c.stroke();
      c.setLineDash([]);c.fillStyle="#ffcc63";
      const r=large?17:7;
      for(const t of [.25,.5,.75,1]){
        c.beginPath();c.moveTo(len*t,0);c.lineTo(len*t-r,-r*.54);
        c.lineTo(len*t-r*.74,0);c.lineTo(len*t-r,r*.54);c.fill();
      }
      c.translate(len*progress,0);c.fillStyle="#fff";c.beginPath();
      c.moveTo(r*1.6,0);c.lineTo(-r*.8,r*.92);c.lineTo(-r*.36,0);c.lineTo(-r*.8,-r*.92);c.fill();c.restore();
    }
    c.setLineDash([]);
    if(large){
      c.textAlign="center";c.font="600 19px system-ui";c.lineWidth=4;c.strokeStyle="#303b3c";
      c.fillStyle="#fff3db";
      for(const [label,x,z] of world.sites){c.strokeText(label,px(x),px(z));c.fillText(label,px(x),px(z));}
    }
    const me=this.me;
    for(const a of g.players) {
      if(a.stage==="plane"||a.stage==="out"||a.id!==this.lobby.me&&(this.lobby.mode!=="duo"||a.team!==me?.team))continue;
      const r=a.id===this.lobby.me?.030:.019;
      c.fillStyle=a.id===this.lobby.me?"#ffffff":"#8ce3c8";
      c.beginPath();c.arc(px(a.x),px(a.z),s*r,0,Math.PI*2);c.fill();
      if(a.id===this.lobby.me){
        c.strokeStyle="#fff5d7";c.lineWidth=3;c.beginPath();c.moveTo(px(a.x),px(a.z));
        c.lineTo(px(a.x)+Math.sin(this.yaw)*s*.07,px(a.z)-Math.cos(this.yaw)*s*.07);c.stroke();
      }
    }
  }

  updateHUD() {
    const g=this.battle,p=this.me;
    if(!g||!p)return;
    const gear=g.personal;
    setText(this.fields.alive,g.alive);
    const left=Math.ceil(g.timer);
    setText(this.fields.ring,Math.floor(left/60)+":"+String(left%60).padStart(2,"0"));
    this.hp.style.setProperty("--value",clamp(p.hp/(p.maxHp||200),0,1));
    setText(this.hp.lastElementChild,p.knock?Math.ceil(p.knock):p.hp);
    this.armor.style.setProperty("--value",p.armor/(gear.armorMax||80));
    const gun=gear.weapons[gear.active];
    setText(this.fields.weapon,gun?this.data.weapons[gun[0]].name:"Без оружия");
    setText(this.fields.clip,gun?gun[1]:"—");
    setText(this.fields.ammo,gun?"/ "+gear.ammo:"");
    const heal=this.root.querySelector('[data-zone="heal"]');
    heal.dataset.count=gear.med||"";
    heal.disabled=!gear.med||p.hp>=(p.maxHp||200)||p.knock>0;
    const direction=((Math.round(this.yaw*180/Math.PI)+360)%360+360)%360;
    const points=["С","СВ","В","ЮВ","Ю","ЮЗ","З","СЗ"];
    setText(this.compass,points[Math.round(direction/45)%8]+" "+direction+"°");
    const action=gear.hint;
    this.context.hidden=!action||p.stage!=="ground"||p.knock>0;
    if(!this.context.hidden) {
      const label=hintLabels[action]||this.data.items[action]||"Подобрать";
      if(this.context.dataset.label!==label) {
        this.context.dataset.label=label;
        this.context.innerHTML=icon(action==="car"||action==="leave_car"?"car":action==="revive"?"med":"hand")+"<span>"+escapeText(label)+"</span>";
      }
    }
    this.flight.hidden=p.stage!=="plane"&&p.stage!=="fall";
    if(!this.flight.hidden&&this.flight.dataset.stage!==p.stage) {
      this.flight.dataset.stage=p.stage;
      this.flight.innerHTML=icon("canopy")+"<span>"+(p.stage==="plane"?"Прыгнуть":"Раскрыть парашют")+"</span>";
    }
    this.root.classList.toggle("kz-danger",Math.hypot(p.x-g.zone[0],p.z-g.zone[1])>g.zone[2]);
    this.root.classList.toggle("kz-can-fire",p.stage==="ground"&&!p.knock&&p.car<0&&Boolean(gun));
    this.root.classList.toggle("kz-airborne",p.stage!=="ground");
    this.root.classList.toggle("kz-knocked",p.knock>0);
    this.root.classList.toggle("kz-spectating",p.stage==="out");
    this.root.dataset.stage=p.stage;
    this.root.classList.toggle("kz-driving",p.car>=0);
    if(!this.overlay)this.drawMap(this.minimap);
    else if(this.overlay==="map")this.drawMap(this.pane.querySelector("canvas"),true);
    if(p.knock&&gear.stand>0)setText(this.message,"Напарник рядом");
    else if(gear.healing>0)setText(this.message,"Лечение · "+gear.healing.toFixed(1));
    else if(gear.reload>0)setText(this.message,"Перезарядка");
    else if(p.stage==="out"&&p.place)setText(this.message,"Наблюдение · Место "+p.place);
    else if(/^(Лечение|Перезарядка|Напарник рядом)/.test(this.message.textContent))setText(this.message,"");
  }

  sampleBattle(battle,now,dt) {
    if(!battle)return null;
    const observed=battle.time+clamp((now-this.sampledAt)/1000,0,.30);
    this.clock=battle.phase==="finished"?battle.time:
      Math.min(observed+.13,Math.max(this.clock,this.clock+dt+clamp(observed-this.clock,-.25,.25)*dt*5));
    const t=this.clock-.115;
    const a=this.snapshots.findLast?.(s=>s.time<=t)||[...this.snapshots].reverse().find(s=>s.time<=t)||this.snapshots[0];
    const b=this.snapshots.find(s=>s.time>t)||a;
    const amount=clamp((t-a.time)/Math.max(.001,b.time-a.time),0,1);
    const players=battle.players.map(p=>{
      if(p.id===this.lobby.me||p.id===battle.view)return p;
      const from=a.players.find(q=>q.id===p.id&&q.stage===p.stage);
      const to=b.players.find(q=>q.id===p.id&&q.stage===p.stage);
      if(!from||!to||from.car!==to.car)return p;
      return {...p,x:from.x+(to.x-from.x)*amount,y:from.y+(to.y-from.y)*amount,
        z:from.z+(to.z-from.z)*amount,yaw:blendAngle(from.yaw,to.yaw,amount)};
    });
    const cars=battle.cars.map(car=>{
      const from=a.cars.find(c=>c[0]===car[0]),to=b.cars.find(c=>c[0]===car[0]);
      if(!from||!to)return car;
      return [car[0],...from.slice(1,4).map((v,i)=>v+(to[i+1]-v)*amount),
        blendAngle(from[4],to[4],amount),...car.slice(5)];
    });
    return {...battle,players,cars,plane:transportPose(battle,this.clock),renderTime:this.clock};
  }

  viewAt(now,dt) {
    const g=this.battle;
    if(!g)return null;
    const p=g.players.find(a=>a.id===g.view)||this.me;
    if(!p)return null;
    const local=p.id===this.lobby.me,seconds=clamp((now-this.lastPacketAt)/1000,0,.10);
    const label=g.phase==="flight"?phaseLabels[p.stage]:"";
    const zero=p.stage==="plane";
    const steer=this.controls();
    if(zero){
      const [x,z,y,yaw]=transportPose(g,this.clock??g.time);
      if(this.rendered?.stage!=="plane"&&local)this.yaw=yaw;
      this.rendered={id:p.id,stage:"plane",x,y,z};
      return {...p,...this.rendered,pitch:-.32,yaw,aim:false,label};
    }
    if(p.car>=0){
      const car=g.cars.find(c=>c[0]===p.car);
      if(car){this.yaw=car[4];this.pitch=-.1;}
    }
    const projectedX=p.x+(zero?0:p.vx*seconds*.76);
    const projectedZ=p.z+(zero?0:p.vz*seconds*.76);
    const air=p.vy||0;
    if(this.rendered?.id!==p.id||this.rendered?.stage==="plane") {
      this.rendered={id:p.id,stage:p.stage,x:p.x,y:p.y,z:p.z};
    } else {
      const factor=1-Math.exp(-dt*(zero?15:20));
      this.rendered.x+=(projectedX-this.rendered.x)*factor;
      this.rendered.z+=(projectedZ-this.rendered.z)*factor;
      this.rendered.y+=(p.y+air*seconds*.64-this.rendered.y)*factor;
    }
    return {...p,...this.rendered,stage:p.stage,pitch:local?(zero?-.32:this.pitch):p.pitch,
      yaw:local?this.yaw:p.yaw,aim:local&&steer.aim,label};
  }

  footsteps(view,now) {
    if(!view||!this.battle)return;
    for(const p of this.battle.players) {
      const speed=Math.hypot(p.vx,p.vz);
      if(p.stage!=="ground"||p.car>=0||p.knock||speed<1||Math.hypot(p.x-view.x,p.z-view.z)>28)continue;
      const clock=this.foot.get(p.id)||0;
      if(now-clock<550/(.65+speed*.13))continue;
      this.foot.set(p.id,now);
      const under=groundHeight(this.data.map,p.x,p.z);
      this.systemAudio.spatial(under<-.11?"water":p.y>under+.32?"stone":"grass",p,view,p.id===view.id?.51:.34);
    }
  }

  paint(now) {
    if(this.abort.signal.aborted||!this.ready)return;
    this.frame=requestAnimationFrame(t=>this.paint(t));
    const dt=clamp((now-(this.lastTime||now-16))/1000,.001,.08);
    this.lastTime=now;
    if(document.hidden)return;
    this.pollGamepad(dt);
    const battle=this.sampleBattle(this.battle,now,dt),view=this.viewAt(now,dt);
    if(now-this.lastPaint>95){this.updateHUD();this.lastPaint=now;}
    if(now-this.lastAudio>120) {
      const speed=Math.abs(battle?.cars.find(car=>car[0]===view?.car)?.[5]||0);
      const danger=view&&battle&&Math.hypot(view.x-battle.zone[0],view.z-battle.zone[1])>battle.zone[2];
      if(danger&&!this.danger)this.systemAudio.token("zone");
      this.danger=danger;
      this.systemAudio.update(view?.stage,{
        driving:view?.car>=0,carSpeed:speed,danger,background:!battle||battle.time<battle.flightDuration||this.ended,
      });
      this.footsteps(view,now);
      this.lastAudio=now;
    }
    const piston=view?.stage==="plane"?pistonCycle(battle.renderTime??battle.time):null;
    if(piston&&piston.cycle!==this.lastPistonCycle&&this.systemAudio.playPiston(piston.phase)) {
      this.lastPistonCycle=piston.cycle;
    }
    if(!piston)this.lastPistonCycle=null;
    if(!battle&&now-this.idleFrame<32)return;
    this.idleFrame=now;
    try{
      const reduced=getSettings().reduceMotion;
      this.scene.draw(battle?{...battle,duo:this.lobby.mode==="duo"}:null,view,dt,
        reduced&&!battle?0:(now-this.openedAt)/1000);
    }catch(error){
      console.warn("KOVZONE scene",error);
      this.error("Не удалось отобразить остров");
    }
  }

  dispose() {
    this.abort.abort();this.stop();
    this.restoreViewport();
    document.documentElement.classList.remove("kovzone-open");
    clearInterval(this.syncTimer);cancelAnimationFrame(this.frame);
    for(const timer of [this.reconnect,this.sayAt,this.removeMark,this.removeHurt])clearTimeout(timer);
    const socket=this.socket;this.socket=null;socket?.close(1000);
    if(this.lobby&&!this.displaced)post(API+"/leave",{}).catch(()=>{});
    this.scene?.dispose();this.systemAudio.dispose();this.releaseMusic();
  }
}

export function openKovzone({registerCleanup}) {
  const modal=window.kov.showModal(modalMarkup,{label:"KOVZONE",preserveScroll:true});
  modal.classList.add("kovzone-modal");modal.parentElement.classList.add("kovzone-overlay");
  return new ZoneUI(modal,registerCleanup);
}
