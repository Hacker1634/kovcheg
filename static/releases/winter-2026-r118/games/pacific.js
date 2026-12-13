import { isAudioActive, useGameMusic } from "../pages/settings.js";

const title = "Battle Royale";

// Keep the game viewport independent of the station's sheet padding and glass effects.
const screen = `
  <style>
    html.pacific-open #app { visibility: hidden; pointer-events: none; }
    #modal-root .pacific-screen,
    #modal-root .pacific-screen > .modal {
      display: block;
      width: 100%; max-width: none; max-height: none;
      margin: 0; padding: 0; border: 0; border-radius: 0;
      overflow: hidden; overscroll-behavior: none;
      background: #0c202a; box-shadow: none; outline: none;
      backdrop-filter: none; -webkit-backdrop-filter: none;
      animation: none; transform: none;
    }
    #modal-root .pacific-screen {
      position: fixed; inset: var(--kov-window-top, 0px) 0 auto;
      height: var(--kov-height, 100vh);
    }
    #modal-root .pacific-screen > .modal {
      position: absolute; inset: 0; height: 100%;
    }
    #modal-root .pacific-screen > .modal::before,
    #modal-root .pacific-screen > .modal::after { content: none; }
    .pacific-screen iframe {
      position: absolute; top: 0; left: 0;
      display: block; width: 100%; height: 100%; border: 0;
      touch-action: none; transform-origin: top left;
    }
    .pacific-screen.portrait iframe {
      left: 100%; width: var(--kov-height, 100vh); height: 100vw;
      transform: rotate(90deg);
    }
  </style>
  <iframe title="${title}" tabindex="0" allow="fullscreen; autoplay"
          src="/static/pacific/index.html"></iframe>`;

export function openPacific({ registerCleanup }) {
  // A regular shell modal keeps Telegram Back and the arcade scroll position.
  const dialog = window.kov.showModal(screen, { label: title, preserveScroll: true });
  const overlay = dialog.parentElement;
  const frame = dialog.querySelector("iframe");
  const telegram = window.Telegram?.WebApp;
  const music = useGameMusic("about:blank"); // Reserve the station's paused music slot.
  overlay.classList.add("pacific-screen");
  document.documentElement.classList.add("pacific-open");

  // The actual Telegram sheet can be shorter than the browser viewport.
  // Only a handheld screen can be turned sideways. Desktop panels also
  // become taller than wide when docked next to another window.
  const touch = matchMedia("(pointer:coarse)").matches || navigator.maxTouchPoints > 0;
  const orient = () => overlay.classList.toggle("portrait", touch && overlay.clientHeight > overlay.clientWidth);
  const resize = new ResizeObserver(orient);
  resize.observe(overlay);
  orient();

  const listeners = new AbortController();
  const { signal } = listeners;
  let lastPause;
  function syncPause() {
    const paused = !isAudioActive();
    if (paused === lastPause || !frame.contentWindow) return;
    lastPause = paused;
    frame.contentWindow.postMessage({ type: "pacific:pause", paused }, location.origin);
  }
  frame.addEventListener("load", () => {
    lastPause = undefined;
    syncPause();
    if (isAudioActive()) frame.focus({ preventScroll: true });
  }, { signal });
  window.addEventListener("message", (event) => {
    if (event.origin !== location.origin || !frame.contentWindow || event.source !== frame.contentWindow) return;
    if (event.data?.type === "pacific:exit" && overlay.parentElement?.firstElementChild === overlay) {
      window.closeModal();
    }
  }, { signal });
  for (const name of ["pagehide", "pageshow"]) window.addEventListener(name, syncPause, { signal });
  for (const name of ["freeze", "resume"]) document.addEventListener(name, syncPause, { signal });
  for (const name of ["activated", "deactivated"]) telegram?.onEvent?.(name, syncPause);

  // A different shell dialog may replace this one without an explicit close.
  const replacement = new MutationObserver(() => {
    if (!overlay.isConnected) dispose();
  });
  replacement.observe(overlay.parentElement, { childList: true });
  function dispose() {
    if (signal.aborted) return;
    listeners.abort();
    replacement.disconnect();
    resize.disconnect();
    for (const name of ["activated", "deactivated"]) telegram?.offEvent?.(name, syncPause);
    document.documentElement.classList.remove("pacific-open");
    overlay.remove();
    music.release();
  }
  registerCleanup(dispose, syncPause);
}
