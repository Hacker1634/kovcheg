import { MusicSceneManager } from "../music-scene.js";
import { musicSource, readAudioBytes } from "../startup-assets.js";
const MUSIC_GAIN = .22;
const UI_GAIN = .45;
const SETTINGS_KEY = "kovcheg.settings";

const escapeHtml = (s = "") =>
  s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

const DEFAULT_SETTINGS = {
  darkMode: true,
  reduceMotion: false,
  glassEnabled: true,
  musicTrack: "new-year",
  musicVolume: 0.5,
  musicPaused: false,
  uiSounds: true,
  uiSoundsVolume: 0.3,
  audioSettingsVersion: 4,
  holidayDecor: true,
};

let audio = window.__kovchegBackgroundAudio || null;
let audioCtx = window.__kovchegAudioContext || null;
let audioUnlockInstalled = false;
let settingsInitialized = false;
let cancelPendingMusicSeek = null;
const managedMedia = new WeakMap();
const activeMedia = new Set();
const contexts = new Set();
const pausedContexts = new WeakSet();
let hostInactive = window.Telegram?.WebApp?.isActive === false;
let pageInactive = false;

export function isAudioActive() {
  return !document.hidden && !hostInactive && !pageInactive;
}

function suspendContext(ctx) {
  if (ctx.state !== "running") return;
  pausedContexts.add(ctx);
  void ctx.suspend().catch(() => {});
}

export function registerAudioContext(ctx) {
  if (!contexts.has(ctx)) {
    contexts.add(ctx);
    const onState = () => {
      if (ctx.state === "closed") {
        contexts.delete(ctx);
        ctx.removeEventListener("statechange", onState);
      } else if (!isAudioActive()) suspendContext(ctx);
    };
    ctx.addEventListener("statechange", onState);
    onState();
  }
  return ctx;
}

function getAudioCtx() {
  if (!audioCtx) {
    audioCtx = window.__kovchegAudioContext || new (window.AudioContext || window.webkitAudioContext)();
    window.__kovchegAudioContext = audioCtx;
  }
  return registerAudioContext(audioCtx);
}

function syncAudioActivity() {
  const active = isAudioActive();
  document.documentElement.classList.toggle("winter-inactive", !active);
  if (!active) {
    audio?.pause();
    for (const media of activeMedia) media.pause();
    for (const media of document.querySelectorAll("audio, video")) {
      if (!media.muted || media.tagName === "AUDIO") media.pause();
    }
    for (const ctx of contexts) suspendContext(ctx);
    return;
  }
  for (const ctx of contexts) {
    if (!pausedContexts.has(ctx)) continue;
    pausedContexts.delete(ctx);
    if (ctx.state !== "closed") void ctx.resume().catch(() => {});
  }
  resumePlay();
}

function bindAudioLifecycle() {
  const telegram = window.Telegram?.WebApp;
  telegram?.onEvent?.("deactivated", () => { hostInactive = true; syncAudioActivity(); });
  telegram?.onEvent?.("activated", () => { hostInactive = false; syncAudioActivity(); });
  document.addEventListener("visibilitychange", syncAudioActivity);
  window.addEventListener("pagehide", () => { pageInactive = true; syncAudioActivity(); });
  window.addEventListener("pageshow", () => {
    pageInactive = false;
    hostInactive = telegram?.isActive === false;
    syncAudioActivity();
  });
  document.addEventListener("freeze", () => { pageInactive = true; syncAudioActivity(); });
  document.addEventListener("resume", () => { pageInactive = false; syncAudioActivity(); });
}

// iOS Safari и Telegram WebView игнорируют HTMLMediaElement.volume.
// Пропускаем музыку и записанные эффекты через Web Audio GainNode.
export function setManagedMediaVolume(media, volume, fade = 0) {
  const value = Math.max(0, Math.min(1, Number(volume) || 0));
  media.dataset.volume = String(value);
  try {
    const ctx = getAudioCtx();
    let managed = managedMedia.get(media) || media.__kovchegManagedMedia;
    if (!managed) {
      const source = ctx.createMediaElementSource(media);
      const gain = ctx.createGain();
      source.connect(gain);
      gain.connect(ctx.destination);
      managed = { gain };
      managedMedia.set(media, managed);
      media.__kovchegManagedMedia = managed;
    }
    if (managed.volume !== value) {
      const parameter = managed.gain.gain;
      parameter.cancelScheduledValues(ctx.currentTime);
      if (fade && managed.volume !== undefined) parameter.setTargetAtTime(value, ctx.currentTime, fade / 4);
      else parameter.setValueAtTime(value, ctx.currentTime);
      managed.volume = value;
    }
    media.volume = 1;
    if (isAudioActive() && ctx.state === "suspended") ctx.resume().catch(() => {});
  } catch (_) {
    try { media.volume = value; } catch (_) {}
  }
}

async function resumeManagedAudio() {
  if (!isAudioActive()) return false;
  try {
    const ctx = getAudioCtx();
    if (ctx.state === "suspended") await ctx.resume();
    return ctx.state === "running";
  } catch (_) {
    return false;
  }
}

function waitUntilMediaReady(media) {
  if (media.readyState >= HTMLMediaElement.HAVE_CURRENT_DATA) return Promise.resolve();
  return new Promise((resolve) => {
    let finished = false;
    const done = () => {
      if (finished) return;
      finished = true;
      media.removeEventListener("loadeddata", done);
      media.removeEventListener("canplay", done);
      media.removeEventListener("error", done);
      resolve();
    };
    media.addEventListener("loadeddata", done, { once: true });
    media.addEventListener("canplay", done, { once: true });
    media.addEventListener("error", done, { once: true });
    try { media.load(); } catch (_) {}
    setTimeout(done, 1500);
  });
}

export async function playManagedMedia(media, volume, restart = true) {
  if (!isAudioActive()) return false;
  setManagedMediaVolume(media, volume);
  await Promise.all([resumeManagedAudio(), waitUntilMediaReady(media)]);
  if (!isAudioActive()) return false;
  if (restart) {
    media.pause();
    try { media.currentTime = 0; } catch (_) {}
  }
  activeMedia.add(media);
  const forget = () => {
    activeMedia.delete(media);
    media.removeEventListener("pause", forget);
    media.removeEventListener("ended", forget);
  };
  media.addEventListener("pause", forget, {once:true});
  media.addEventListener("ended", forget, {once:true});
  try {
    await media.play();
    if (isAudioActive()) return true;
    media.pause();
  } catch (_) {}
  forget();
  return false;
}

function getSettings() {
  try {
    const stored = JSON.parse(localStorage.getItem(SETTINGS_KEY) || "{}");
    const settings = { ...DEFAULT_SETTINGS, ...stored };
    delete settings.winterBackground;
    if (stored.audioSettingsVersion !== 4) {
      settings.audioSettingsVersion = 4;
      settings.musicTrack = "new-year";
      settings.musicPaused = stored.musicTrack ? Boolean(stored.musicPaused) : false;
      settings.uiSoundsVolume = stored.uiSoundsVolume !== undefined && stored.uiSoundsVolume !== 0.5
        ? stored.uiSoundsVolume : 0.3;
      settings.holidayDecor = stored.holidayDecor ?? !stored.reduceMotion;
      delete settings.customTrackUrl;
      delete settings.customTrackName;
      saveSettings(settings);
    }
    return settings;
  } catch (_) {
    return { ...DEFAULT_SETTINGS };
  }
}

function saveSettings(s) {
  try {
    localStorage.setItem(SETTINGS_KEY, JSON.stringify(s));
  } catch (e) {
    // QuotaExceededError: кастомный трек (data-URL до ~10МБ) не влезает в localStorage.
    // Не падаем — пробуем сохранить настройки без тяжёлого трека, чтобы остальное не потерялось.
    try {
      const lite = { ...s, customTrackUrl: null };
      localStorage.setItem(SETTINGS_KEY, JSON.stringify(lite));
      if (window.kov && window.kov.toast) {
        window.kov.toast("Недостаточно места: мелодия не сохранена, остальные настройки сохранены");
      }
    } catch (_) {
      // Даже урезанные настройки не влезли — молча игнорируем, чтобы не ронять UI.
    }
  }
}

const TRACKS = [
  { id: "new-year", name: "Новогодняя музыка", url: new URL("../media/new-year.mp3", import.meta.url).href },
];

function stopMusic() {
  if (audio) {
    audio.pause();
    audio.removeAttribute("src");
    try { audio.load(); } catch (_) {}
  }
  // Clean up old resume listeners to prevent multiple tracks
  document.removeEventListener("pointerdown", resumePlay);
  document.removeEventListener("touchstart", resumePlay);
}

function resumePlay() {
  if (!isAudioActive() || musicScenes.sync()) return;
  const settings = getSettings();
  if (settings.musicPaused || !audio?.src) return;
  resumeManagedAudio();
  audio.play().catch(() => {});
}

function initAudio(src, loop, volume, fade = 0) {
  if (!audio) {
    audio = new Audio();
    window.__kovchegBackgroundAudio = audio;
  }
  if (!audio.isConnected) {
    audio.id = "kovcheg-background-audio"; audio.hidden = true;
    audio.setAttribute("aria-hidden", "true");
    document.body.appendChild(audio);
  }
  if (!audio.__kovMusicHooks) {
    audio.__kovMusicHooks = true;
    for (const event of ["playing","pause","ended","error","waiting"]) {
      audio.addEventListener(event, () => { audio.dataset.state = event; });
    }
  }
  const track = new URL(src, location.href).href;
  const prepared = musicSource(track);
  const changed = audio.src !== prepared;
  audio.dataset.musicTrack = track;
  if (changed) {
    if (cancelPendingMusicSeek) cancelPendingMusicSeek();
    audio.pause(); audio.src = prepared;
  }
  audio.loop = loop;
  audio.preload = "auto";
  setManagedMediaVolume(audio, volume * MUSIC_GAIN, changed ? 0 : fade);
  if (isAudioActive() && audio.paused) audio.play().catch(() => {});
}

function playMusic(trackId, volume) {
  if (musicScenes.sync()) return;
  const track = TRACKS.find((t) => t.id === trackId);
  if (!track) return;
  initAudio(track.url, true, volume);
}

function seekMusic(src, time) {
  if (!audio || audio.src !== musicSource(src)) return;
  const target = audio.src;
  const apply = () => {
    if (!audio || audio.src !== target) return;
    try { audio.currentTime = Math.max(0, Number(time) || 0); } catch (_) {}
    cleanup();
  };
  const cleanup = () => {
    audio?.removeEventListener("loadedmetadata", apply);
    audio?.removeEventListener("error", cleanup);
    if (cancelPendingMusicSeek === cleanup) cancelPendingMusicSeek = null;
  };
  if (cancelPendingMusicSeek) cancelPendingMusicSeek();
  if (audio.readyState >= 1) apply();
  else {
    cancelPendingMusicSeek = cleanup;
    audio.addEventListener("loadedmetadata", apply, { once:true });
    audio.addEventListener("error", cleanup, { once:true });
  }
}

const musicScenes = new MusicSceneManager({
  preferences: getSettings,
  hidden: () => !isAudioActive(),
  capture: () => ({src:audio?.dataset.musicTrack || "",time:audio?.currentTime || 0}),
  play: (src,volume,fade) => initAudio(src,true,volume,fade),
  pause: () => audio?.pause(),
  seek: seekMusic,
  restore: (snapshot) => {
    const preferences=getSettings();
    if(preferences.musicPaused){stopMusic();return;}
    const track=TRACKS.find(track=>track.id==="new-year");
    if(!track)return;
    initAudio(track.url,true,preferences.musicVolume);
    if(snapshot?.src===new URL(track.url,location.href).href)seekMusic(track.url,snapshot.time);
  },
});

export function useGameMusic(src) { return musicScenes.acquire(new URL(src,location.href).href,true); }
export function setMusicEnabled(enabled) {
  const preferences=getSettings();
  preferences.musicPaused=!enabled;preferences.musicTrack="new-year";saveSettings(preferences);
  if(musicScenes.sync())return;
  if(preferences.musicPaused)stopMusic();
  else playMusic("new-year",preferences.musicVolume);
}

const uiBuffers = new Map();
function loadUISounds() {
  for (const name of ["tap", "confirm", "soft"]) {
    if (uiBuffers.has(name)) continue;
    const pending = readAudioBytes(new URL("../media/" + name + ".wav", import.meta.url))
      .then((data) => getAudioCtx().decodeAudioData(data));
    uiBuffers.set(name, pending);
    pending.catch(() => uiBuffers.delete(name));
  }
}

export function prepareInterfaceSounds() {
  loadUISounds();
  return Promise.allSettled(uiBuffers.values());
}

function playUISound(type) {
  const settings = getSettings();
  if (!isAudioActive() || !settings.uiSounds || !settings.uiSoundsVolume) return;
  const name = ["win", "cashout", "toast"].includes(type) ? "confirm"
    : ["lose", "mine", "spin"].includes(type) ? "soft" : "tap";
  loadUISounds();
  resumeManagedAudio();
  uiBuffers.get(name)?.then((buffer) => {
    const current = getSettings();
    if (!isAudioActive() || !current.uiSounds || !current.uiSoundsVolume) return;
    const ctx = getAudioCtx();
    const source = ctx.createBufferSource();
    const gain = ctx.createGain();
    source.buffer = buffer;
    gain.gain.value = current.uiSoundsVolume * UI_GAIN;
    source.connect(gain).connect(ctx.destination);
    source.onended = () => { source.disconnect(); gain.disconnect(); };
    source.start();
  }).catch(() => {});
}

function applyAppearance({ darkMode: dark, glassEnabled }) {
  const root = document.documentElement;
  root.classList.toggle("dark", dark);
  root.classList.toggle("solid-surfaces", !glassEnabled);
  const backgroundColor = dark ? "#03041c" : "#fafafb";
  document.querySelector('meta[name="theme-color"]')?.setAttribute("content", backgroundColor);
  const tg = window.Telegram?.WebApp;
  try {
    const headerColor = glassEnabled ? (dark ? "#101f40" : "#f2f9ff") : (dark ? "#1e2737" : "#ffffff");
    tg?.setHeaderColor?.(headerColor);
    tg?.setBackgroundColor?.(backgroundColor);
  } catch (_) { /* Older Telegram versions only accept named colors. */ }
}

export function startConfiguredMusic() {
  const settings = getSettings();
  if (!settings.musicPaused) playMusic("new-year", settings.musicVolume);
}

export function initSettings({startMusic = true} = {}) {
  const s = getSettings();
  applyAppearance(s);
  document.documentElement.classList.toggle("motion-lite", s.reduceMotion);
  document.documentElement.classList.toggle("holiday-off", !s.holidayDecor);
  if (settingsInitialized) {
    if (!musicScenes.sync() && audio) setManagedMediaVolume(audio, s.musicVolume * MUSIC_GAIN);
    return;
  }
  settingsInitialized = true;
  if (!audioUnlockInstalled) {
    audioUnlockInstalled = true;
    const unlock = () => { resumeManagedAudio(); resumePlay(); };
    document.addEventListener("pointerdown", unlock, { capture: true, passive: true });
    document.addEventListener("touchstart", unlock, { capture: true, passive: true });
    document.addEventListener("keydown", unlock, { capture: true });
  }
  bindAudioLifecycle();
  if (startMusic) startConfiguredMusic();
}

export function openAudio(options = {}) {
  const settings = getSettings();
  const audioCard = (key, name, enabled, volume) => `
    <section class="audio-preference">
      <div class="audio-preference-head">
        <h3>${name}</h3>
        <button class="toggle-switch ${enabled ? "active" : ""}" type="button" role="switch"
          aria-label="${name}" aria-checked="${enabled}" data-audio-toggle="${key}">
          <span class="toggle-knob"></span>
        </button>
      </div>
      <label class="audio-preference-volume">
        <input type="range" aria-label="Громкость — ${name}" min="0" max="100" value="${Math.round(volume * 100)}" data-audio-volume="${key}">
        <output>${Math.round(volume * 100)}%</output>
      </label>
    </section>`;
  const modal = window.kov.showModal(`
    <button type="button" class="close" aria-label="Назад" onclick="closeModal()">×</button>
    <h2>Аудио</h2>
    <div class="audio-preferences">
      ${audioCard("music", "Фоновая музыка", !settings.musicPaused, settings.musicVolume)}
      ${audioCard("sounds", "Звуки интерфейса", settings.uiSounds, settings.uiSoundsVolume)}
    </div>
  `, {...options, sheet:true, label:"Аудио"});

  for (const button of modal.querySelectorAll("[data-audio-toggle]")) {
    button.addEventListener("click", () => {
      const enabled = button.getAttribute("aria-checked") !== "true";
      button.setAttribute("aria-checked", String(enabled));
      button.classList.toggle("active", enabled);
      if (button.dataset.audioToggle === "music") return setMusicEnabled(enabled);
      const current = getSettings();
      current.uiSounds = enabled;
      saveSettings(current);
      if (enabled) playUISound("click");
    });
  }

  for (const slider of modal.querySelectorAll("[data-audio-volume]")) {
    const output = slider.parentElement.querySelector("output");
    const music = slider.dataset.audioVolume === "music";
    const key = music ? "musicVolume" : "uiSoundsVolume";
    const update = () => {
      const volume = Number(slider.value) / 100;
      output.textContent = slider.value + "%";
      const current = getSettings();
      if (current[key] === volume) return;
      current[key] = volume;
      saveSettings(current);
      if (music && !musicScenes.sync() && audio) setManagedMediaVolume(audio, volume * MUSIC_GAIN);
    };
    slider.addEventListener("input", update);
    slider.addEventListener("change", update);
  }
}

export { playUISound, getSettings, saveSettings, getAudioCtx, resumeManagedAudio, UI_GAIN };
