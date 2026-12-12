import { isAudioActive, getAudioCtx, getSettings } from "../pages/settings.js";

const PAPER = new WeakMap();
const profiles = {
  classic: [532, 795, 670],
  chocolate: [453, 685, 568],
  snacks: [588, 910, 763],
  large: [492, 738, 980],
};

function settingForSound() {
  const {uiSounds,uiSoundsVolume} = getSettings();
  if (!uiSounds || !uiSoundsVolume || !isAudioActive()) return null;
  try {
    const ctx = getAudioCtx();
    if (ctx.state !== "running") void ctx.resume().catch(() => {});
    return {ctx, volume: Math.min(1, uiSoundsVolume)};
  } catch (_) {
    return null;
  }
}

function tone(ctx, at, frequency, duration, level, target) {
  const source = ctx.createOscillator(), envelope = ctx.createGain();
  source.frequency.setValueAtTime(frequency, at);
  source.frequency.exponentialRampToValueAtTime(target, at + duration);
  envelope.gain.setValueAtTime(.0001, at);
  envelope.gain.exponentialRampToValueAtTime(Math.max(.001,level), at + .015);
  envelope.gain.exponentialRampToValueAtTime(.0001, at + duration);
  source.connect(envelope).connect(ctx.destination);
  source.start(at);
  source.stop(at + duration);
  source.onended = () => { source.disconnect(); envelope.disconnect(); };
}

function rustle(ctx, at, pitch, duration, level) {
  let noise = PAPER.get(ctx);
  if (!noise) {
    noise = ctx.createBuffer(1, Math.floor(ctx.sampleRate * .5), ctx.sampleRate);
    const samples = noise.getChannelData(0);
    for (let i=0;i<samples.length;i++) samples[i]=(Math.random()*2-1)*(.68+.32*Math.sin(i*.071));
    PAPER.set(ctx,noise);
  }
  const source = ctx.createBufferSource(), envelope = ctx.createGain(), filter = ctx.createBiquadFilter();
  source.buffer = noise;
  filter.type = "bandpass";
  filter.frequency.setValueAtTime(pitch, at);
  filter.frequency.exponentialRampToValueAtTime(pitch*.56, at + duration);
  filter.Q.value = .74;
  envelope.gain.setValueAtTime(.0001, at);
  envelope.gain.exponentialRampToValueAtTime(level, at + .025);
  envelope.gain.exponentialRampToValueAtTime(.0001, at + duration);
  source.connect(filter).connect(envelope).connect(ctx.destination);
  source.start(at);
  source.stop(at + duration);
  source.onended = () => { source.disconnect(); filter.disconnect(); envelope.disconnect(); };
}

export function playGiftCue(variant, cue, index = 0, category = "") {
  const audio = settingForSound();
  if (!audio) return;
  const {ctx,volume} = audio;
  const at = ctx.currentTime + .016;
  const [base,high,second] = profiles[variant] || profiles.classic;
  if (cue === "open") {
    rustle(ctx, at, 970, .41, .47 * volume);
    rustle(ctx, at + .105, variant === "chocolate" ? 3230 : 1870, .27, .32 * volume);
    tone(ctx,at+.08,110,.27,.25*volume,76);
    tone(ctx,at+.29,base,.25,.18*volume,high);
  } else if (cue === "prize") {
    const top = category === "Снеки" ? 2860 : category === "Шоколад" ? 1720 : 2260;
    const pitch = [base, second, high, base * 2, second * 2][index % 5];
    rustle(ctx,at,top,.17,.27 * volume);
    tone(ctx,at+.025,pitch*.77,.27,.24*volume,pitch);
    tone(ctx,at+.085,pitch*1.49,.21,.08*volume,pitch*1.44);
  } else {
    tone(ctx, at, base, .33, .19 * volume, base);
    tone(ctx, at+.06, second, .37, .16 * volume, second);
    tone(ctx, at+.13, high, .47, .12 * volume, high);
  }
}

export function playGiftAssemblyCue(variant, cue, index = 0) {
  const audio = settingForSound();
  if (!audio || audio.ctx.state !== "running") return;
  const { ctx, volume } = audio;
  const at = ctx.currentTime + .012;
  const [base] = profiles[variant] || profiles.classic;
  if (cue === "attach") {
    const pitch = base * 2 ** ((index - 4) / 8);
    rustle(ctx, at, 1250 + index * 142, .115, .19 * volume);
    tone(ctx, at, 132 + index * 8, .13, .14 * volume, 81 + index * 6);
    tone(ctx, at + .012, pitch, .23, .23 * volume, pitch * .96);
    tone(ctx, at + .022, pitch * 2.01, .16, .075 * volume, pitch * 1.99);
  } else if (cue === "charge") {
    rustle(ctx, at, 3400, .39, .23 * volume);
    tone(ctx, at, base * .63, .42, .17 * volume, base * 2.12);
    tone(ctx, at + .03, base * 1.02, .38, .08 * volume, base * 2.75);
  } else {
    rustle(ctx, at, 2500, .45, .26 * volume);
    tone(ctx, at, 166, .45, .23 * volume, 53);
    for (const [delay, interval] of [[0, 0], [.05, 7], [.12, 12], [.19, 16], [.27, 24]]) {
      const pitch = base * 2 ** (interval / 12);
      tone(ctx, at + delay, pitch, .56, .123 * volume, pitch * .994);
    }
  }
}
