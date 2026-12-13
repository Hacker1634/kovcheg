import { isAudioActive, registerAudioContext } from "../pages/settings.js";

import { readAudioBytes } from "../startup-assets.js";


const PISTON_ONSET = .374;
const PISTON_GAIN = .60;

const MIDI=n=>440*2**((n-69)/12);
const CUES={
  dive:[["air",.66,.24,9800,2200],["sine",.38,.07,208,103]],
  canopy:[["noise",.38,.31,820,190],["noise",.16,.20,4000,940]],
  land:[["noise",.16,.23,610,240],["sine",.14,.17,116,41]],
  hop:[["noise",.12,.20,1100,450]],
  spark:[["sawtooth",.14,.23,161,48],["noise",.11,.31,2580,960],["sine",.13,.17,92,37]],
  vector:[["sawtooth",.095,.19,187,68],["noise",.065,.31,3240,1310],["sine",.10,.18,144,54]],
  surge:[["noise",.23,.38,1800,500],["triangle",.21,.31,83,33],["noise",.14,.17,5130,1020]],
  horizon:[["noise",.23,.37,2400,760],["triangle",.32,.34,126,32],["sine",.23,.20,253,78]],
  hit:[["sine",.09,.17,721,445],["triangle",.078,.12,997,540]],
  hurt:[["triangle",.16,.21,116,54],["noise",.14,.20,780,245]],
  reload:[["noise",.093,.16,4980,1810],["triangle",.072,.125,310,155]],
  reloaded:[["noise",.075,.20,4190,1200],["sine",.120,.055,670,440]],
  switch:[["noise",.11,.15,3100,1200],["sine",.075,.09,288,180]],
  ammo:[["noise",.11,.25,4300,1290],["triangle",.145,.13,405,760]],
  armor:[["sine",.22,.14,370,668],["triangle",.14,.10,523,740]],
  pickup:[["sine",.18,.13,440,730],["sine",.17,.09,622,914]],
  med:[["noise",.21,.085,3100,830],["sine",.25,.11,440,523]],
  healed:[["sine",.25,.16,532,807],["sine",.30,.095,669,990]],
  revive_begin:[["sine",.40,.085,280,415],["triangle",.21,.055,329,462]],
  revived:[["sine",.34,.17,486,741],["triangle",.25,.11,654,995]],
  knock:[["triangle",.37,.20,169,49],["noise",.19,.19,893,258]],
  out:[["sine",.42,.18,196,72],["triangle",.24,.085,374,144]],
  mount:[["noise",.20,.25,420,210],["triangle",.24,.17,73,117]],
  dismount:[["noise",.16,.2,840,416],["sine",.12,.12,121,46]],
  bump:[["noise",.13,.31,490,180],["triangle",.18,.20,88,41]],
  stone:[["noise",.10,.17,1560,520],["sine",.055,.061,98,54]],
  grass:[["noise",.093,.17,1030,340]],
  water:[["noise",.17,.21,1950,340]],
  zone:[["triangle",.40,.13,189,258],["sine",.48,.09,236,319]],
  finish:[["sine",.8,.16,493.88,493.88],["triangle",.64,.085,659.25,659.25],["sine",.64,.08,739.99,739.99]],
};

export class ZoneAudio {
  constructor(readSettings) {
    this.readSettings=readSettings;
    this.context=null;
    this.closed=false;
    this.muted=false;
    this.ambience={};
    this.beat=0;
    this.lounge=false;
    this.nextChord=0;
    this.sources=new Set();
    this.clips={};this.motors=[];
    this.preload=this.loadSounds().catch(e=>{this.loadError=e;});
  }

  async loadSounds(){
    const Offline=window.OfflineAudioContext||window.webkitOfflineAudioContext;
    if(!Offline)return;
    const decoder=new Offline(1,1,44100);
    const names=["spark","vector","surge","horizon","engine0","engine2_0","engine5_0","piston-original"];
    await Promise.all(names.map(async name=>{
      const bytes=await readAudioBytes(new URL("../media/kovzone/"+name+".wav",import.meta.url));
      const buffer=await decoder.decodeAudioData(bytes);
      if(!this.closed)this.clips[name]=buffer;
    }));
    this.pistonClip=this.clips["piston-original"];
  }

  async open() {
    if(this.closed||!isAudioActive())return;
    if(!this.context) {
      const Audio=window.AudioContext||window.webkitAudioContext;
      if(!Audio)return;
      const ctx=registerAudioContext(new Audio());
      this.context=ctx;
      this.master=ctx.createGain();
      this.master.gain.value=0;
      const comp=ctx.createDynamicsCompressor();
      comp.threshold.value=-22;comp.ratio.value=3;comp.knee.value=22;comp.release.value=.22;
      this.master.connect(comp);comp.connect(ctx.destination);
      this.effects=ctx.createGain();this.music=ctx.createGain();this.env=ctx.createGain();
      for(const channel of [this.effects,this.music,this.env])channel.connect(this.master);
      this.effects.gain.value=.3;this.music.gain.value=.19;this.env.gain.value=.3;
      const sample=ctx.createBuffer(1,ctx.sampleRate*3,ctx.sampleRate);
      const real=sample.getChannelData(0);let low=0;
      for(let j=0;j<real.length;j++){
        const n=Math.random()*2-1;low=Math.max(-1,Math.min(1,low*.92+n*.33));real[j]=n*.69+low*.29;
      }
      this.noise=sample;
      this.createEnvironment();
      for(const key of ["engine0","engine2_0","engine5_0"]){
        if(!this.clips[key])continue;
        const src=ctx.createBufferSource(),gain=ctx.createGain();
        src.buffer=this.clips[key];src.loop=true;gain.gain.value=0;
        src.connect(gain);gain.connect(this.env);src.start();
        this.motors.push({src,gain});this.sources.add(src);
      }
    }
    if(this.context.state==="suspended")try{await this.context.resume();}catch(_){}
    this.mix();
  }

  createEnvironment() {
    const ctx=this.context;
    for(const [key,cutoff,type] of [["wind",460,"lowpass"],["plane",780,"lowpass"],["engine",295,"lowpass"],["storm",185,"bandpass"]]) {
      const src=ctx.createBufferSource(),filter=ctx.createBiquadFilter(),volume=ctx.createGain();
      src.buffer=this.noise;src.loop=true;
      filter.type=type;filter.frequency.value=cutoff;
      volume.gain.value=.0001;
      src.connect(filter);filter.connect(volume);volume.connect(this.env);
      src.start(0,Math.random()*2.5);
      const oscillator=ctx.createOscillator(),bass=ctx.createGain();
      oscillator.type=key==="engine"?"sawtooth":"sine";
      oscillator.frequency.value=key==="plane"?47:key==="engine"?37:63;
      bass.gain.value=key==="wind"?0:.27;
      oscillator.connect(bass);bass.connect(volume);oscillator.start();
      this.ambience[key]={volume,src,filter,oscillator};
    }
  }

  mix() {
    if(!this.context)return;
    const {musicPaused,musicVolume=50,sfxVolume,soundVolume}=this.readSettings()||{};
    const range=n=>Math.max(0,Math.min(1,n>1?n/100:n));
    const effects=range(sfxVolume??soundVolume??.30);
    const at=this.context.currentTime;
    this.master.gain.setTargetAtTime(this.muted?0:.81,at,.087);
    this.music.gain.setTargetAtTime(musicPaused?0:range(musicVolume)*.38,at,.12);
    this.env.gain.setTargetAtTime(effects*.52,at,.10);
    this.effects.gain.setTargetAtTime(effects*.86,at,.10);
  }

  playPiston(phase) {
    const ctx=this.context,clip=this.pistonClip;
    if(this.closed||!isAudioActive()||ctx?.state!=="running"||!clip)return false;
    const offset=PISTON_ONSET+phase;
    if(offset>=clip.duration)return false;
    const source=ctx.createBufferSource(),gain=ctx.createGain();
    source.buffer=clip;
    gain.gain.value=PISTON_GAIN;
    source.connect(gain);gain.connect(this.effects);
    this.sources.add(source);
    source.onended=()=>{
      this.sources.delete(source);
      source.disconnect();gain.disconnect();
    };
    source.start(0,offset);
    return true;
  }

  token(key,level=1,pan=0) {
    if(this.closed || !isAudioActive() || !this.context || this.context.state!=="running")return;
    const ctx=this.context;
    const note=CUES[key];
    if(!note)return;
    const node=ctx.createStereoPanner?ctx.createStereoPanner():ctx.createGain();
    if(node.pan)node.pan.value=Number.isFinite(pan)?Math.max(-.85,Math.min(.85,pan)):0;
    node.connect(this.effects);
    if(this.clips[key]){
      const src=ctx.createBufferSource(),gain=ctx.createGain();
      src.buffer=this.clips[key];src.playbackRate.value=.976+Math.random()*.048;
      gain.gain.value=Math.min(.94,level*({spark:.47,vector:.59,surge:.77,horizon:.9}[key]||.6));
      src.connect(gain);gain.connect(node);this.sources.add(src);
      src.onended=()=>{this.sources.delete(src);src.disconnect();gain.disconnect();node.disconnect();};
      src.start();return;
    }
    for(const [wave,length,volume,from,to] of note)this.voice(wave,length,volume*level,from,to,node,ctx.currentTime,.006);
    setTimeout(()=>node.disconnect(),1200);
  }

  voice(kind,length,volume,from,to,destination,now,inTime) {
    if(volume<.001)return;
    const ctx=this.context,g=ctx.createGain();
    const noise=kind==="noise"||kind==="air";
    let src,filter;
    if(noise) {
      src=ctx.createBufferSource();src.buffer=this.noise;
      filter=ctx.createBiquadFilter();filter.type=kind==="air"?"highpass":"lowpass";
      filter.frequency.setValueAtTime(from,now);filter.frequency.exponentialRampToValueAtTime(to,now+length);
      src.connect(filter);filter.connect(g);
    } else {
      src=ctx.createOscillator();src.type=kind;
      src.frequency.setValueAtTime(from,now);src.frequency.exponentialRampToValueAtTime(to,now+length);
      src.connect(g);
    }
    g.connect(destination);
    g.gain.setValueAtTime(.0001,now);
    g.gain.exponentialRampToValueAtTime(Math.max(.001,volume),now+inTime);
    g.gain.exponentialRampToValueAtTime(.0001,now+length);
    this.sources.add(src);
    src.onended=()=>{
      this.sources.delete(src);src.disconnect();filter?.disconnect();g.disconnect();
    };
    src.start(now,noise?Math.random()*.9:0);
    src.stop(now+length+.015);
  }

  spatial(key,event,listener,boost=1) {
    if(!listener||event.x==null){this.token(key,boost);return;}
    const dx=event.x-listener.x,dz=event.z-listener.z;
    const dist=Math.hypot(dx,dz,(event.y??listener.y)-listener.y);
    if(dist>69)return;
    const yaw=listener.yaw||0;
    const right=(Math.cos(yaw)*dx+Math.sin(yaw)*dz)/Math.max(dist,.1);
    this.token(key,boost/(1+(dist/12)**1.65),right*.81);
  }

  update(stage,{driving=false,carSpeed=0,danger=false,background=false}={}) {
    const ctx=this.context;
    if(!ctx||ctx.state!=="running")return;
    const at=ctx.currentTime;
    const rpm=Math.min(2,carSpeed/8.5);
    this.motors.forEach(({src,gain},i)=>{
      const weight=Math.sqrt(Math.max(0,1-Math.abs(rpm-i)));
      gain.gain.setTargetAtTime(driving?weight*(.11+rpm*.047):0,at,.09);
      src.playbackRate.setTargetAtTime(1+(rpm-i)*.18,at,.12);
    });
    const values={wind:stage==="fall"?.47:stage==="chute"?.27:stage==="plane"?.12:.045,plane:stage==="plane"?.046:0,
                  engine:!this.motors.length&&carSpeed>0?.175+Math.min(carSpeed/100,.12):0,storm:danger?.28:0};
    for(const [name,value] of Object.entries(values))this.ambience[name].volume.gain.setTargetAtTime(Math.max(.0001,value),at,.19);
    this.ambience.engine.oscillator.frequency.setTargetAtTime(42+carSpeed*2.8,at,.1);
    this.ambience.engine.filter.frequency.setTargetAtTime(245+carSpeed*11,at,.1);
    this.mix();
    if(!background||this.muted)return;
    if(this.nextChord<at)this.nextChord=at+.08;
    if(this.nextChord-at>1.3)return;
    const score=[[45,57,64,69],[41,53,60,65],[48,55,62,67],[43,55,62,66]];
    const chord=score[this.beat++%score.length];
    const when=this.nextChord;
    this.voice("sine",3.2,.085,MIDI(chord[0]),MIDI(chord[0]),this.music,when,.37);
    for(let i=1;i<chord.length;i++) {
      this.voice(i===2?"triangle":"sine",2.8,.046,MIDI(chord[i]),MIDI(chord[i]),this.music,when+i*.19,.32);
    }
    this.nextChord+=3.16;
  }

  dispose(){
    this.closed=true;
    if(!this.context)return;
    for(const node of this.sources)try{node.stop();}catch(_){}
    for(const result of Object.values(this.ambience)) {
      try{result.src.stop();result.oscillator.stop();}catch(_){}
    }
    this.context.close().catch(()=>{});
  }
}
