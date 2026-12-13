(() => {
  // Pacific's Godot 4.8 scene uses DirectionalLight3D and OmniLight3D only.
  // Keep WebGL pixel shading, but skip compiling two unused generic light paths.
  // Install on the game's canvas only, before Engine.startGame().
  function pacificLights(canvas) {
      if (!canvas || typeof canvas.getContext !== 'function') return;
      const getContext = canvas.getContext;
      canvas.getContext = function(kind, ...args) {
          // Ask hybrid laptops and desktops for their faster adapter. Browsers
          // can ignore the hint, so never require a particular GPU.
          if (kind === 'webgl2') args[0] = {...args[0], powerPreference:'high-performance'};
          const gl = getContext.call(this, kind, ...args);
          if (kind !== 'webgl2' || !gl) return gl;
          this.getContext = getContext;
          const shaderSource = gl.shaderSource;
          gl.shaderSource = function(shader, code) {
              if (typeof code === 'string' && code.startsWith('#version 300 es\n')
                      && code.includes('#define BASE_PASS\n')
                      && code.includes('#define MAX_FORWARD_LIGHTS ')
                      && code.includes('DISABLE_LIGHT_AREA')
                      && code.includes('DISABLE_LIGHT_SPOT')
                      && !code.includes('#define DISABLE_LIGHT_AREA')
                      && !code.includes('#define DISABLE_LIGHT_SPOT')
                      && !code.includes('#define USE_ADDITIVE_LIGHTING')) {
                  code = code.replace('#define BASE_PASS\n',
                      '#define BASE_PASS\n#define DISABLE_LIGHT_AREA\n#define DISABLE_LIGHT_SPOT\n');
              }
              return shaderSource.call(this, shader, code);
          };
          return gl;
      };
  }
  const ui = id => document.getElementById(id);
  const canvas = ui("canvas");
  const track = ui("track");
  const label = ui("label");
  const embedded = window.parent !== window;
  const touch = matchMedia("(pointer:coarse)").matches || navigator.maxTouchPoints > 0;
  let ready = false;
  let failed = false;
  let suspended = false;
  function leave() {
    if (embedded) window.parent.postMessage({type: "pacific:exit"}, location.origin);
    else location.assign("/");
  }
  ui("leave").onclick = leave;
  ui("retry").onclick = () => location.reload();
  function pause() {
    if (ready) window.pacificPause?.(suspended || document.hidden);
  }
  addEventListener("message", event => {
    if (!embedded || event.source !== parent || event.origin !== location.origin) return;
    if (event.data?.type !== "pacific:pause") return;
    suspended = !!event.data.paused;
    pause();
  });
  document.addEventListener("visibilitychange", pause);
  addEventListener("pacific-ready", () => {
    if (failed) return;
    ready = true;
    ui("loading").hidden = true;
    canvas.focus({preventScroll: true});
    pause();
  }, {once: true});
  function fail(text, error) {
    if (failed) return;
    failed = true;
    console.error(text, error);
    ui("loading").hidden = false;
    ui("retry").hidden = false;
    track.hidden = true;
    ui("percent").textContent = "";
    label.textContent = text;
  }
  function progress(received, total) {
    if (ready || failed || !total) return;
    const percent = Math.min(100, Math.round(100 * received / total));
    track.setAttribute("aria-valuenow", percent);
    track.firstElementChild.style.transform = "scaleX(" + (percent / 100) + ")";
    ui("percent").textContent = percent + "%";
    if (received >= total) {
      track.classList.add("busy");
      label.textContent = "Готовим город и персонажей…";
    }
  }
  function resize() {
    const w = innerWidth, h = innerHeight;
    if (!w || !h) return;
    const ratio = Math.min(window.devicePixelRatio || 1, 2400 / w, 1440 / h);
    const x = Math.round(w * ratio), y = Math.round(h * ratio);
    if (x !== canvas.width || y !== canvas.height) {
      canvas.width = x;
      canvas.height = y;
    }
  }
  resize();
  addEventListener("resize", resize);
  canvas.addEventListener("contextmenu", event => event.preventDefault());
  canvas.addEventListener("webglcontextlost", () => fail("Браузер остановил графику. Запустите ещё раз."));
  async function boot() {
    if (!window.Engine) throw new Error("Godot runtime unavailable");
    if (Engine.getMissingFeatures({threads:false}).length) {
      return fail("Нужен WebGL 2. Обновите браузер или Telegram.");
    }
    const response = await fetch("build.json", {cache: "no-cache"});
    if (!response.ok) throw new Error("Build data unavailable");
    const sizes = await response.json();
    pacificLights(canvas);
    const engine = new Engine({
      executable:"bayview", canvas, canvasResizePolicy:0, focusCanvas:true,
      args: touch ? ["--", "--mobile-test"] : [],
      fileSizes:sizes, onProgress:progress, onExit:code => {
        if (code) fail("Игра остановилась. Попробуйте ещё раз.",code);
        else leave();
      }
    });
    await engine.startGame();
  }
  boot().catch(err => fail("Не удалось запустить игру. Проверьте соединение и повторите.", err));
})();
