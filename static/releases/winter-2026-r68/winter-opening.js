const media = new URL("./media/winter-opening/", import.meta.url);

const unitLabels = [
  ["день", "дня", "дней"],
  ["час", "часа", "часов"],
  ["минута", "минуты", "минут"],
  ["секунда", "секунды", "секунд"],
];
const durationUnits = [86400, 3600, 60, 1];
const plurals = new Intl.PluralRules("ru");

export function showWinterOpening(host, state, enter) {
  const root = document.documentElement;
  root.classList.add("winter-gate");
  host.innerHTML = `
    <section class="winter-cover" aria-label="До открытия Ковчега">
      <picture class="winter-cover-art">
        <source media="(orientation: portrait)" srcset="${media}phone.webp">
        <img src="${media}wide.webp" alt="">
      </picture>
      <video class="winter-cover-video" muted loop playsinline aria-hidden="true"></video>
      <div class="winter-countdown">
        <h1>До открытия</h1>
        <div class="winter-clock" role="timer" aria-live="off">
          ${unitLabels.map(() => '<span><strong>00</strong><small></small></span>').join("")}
        </div>
      </div>
    </section>`;
  const cover = host.querySelector(".winter-cover");
  const values = [...cover.querySelectorAll(".winter-clock > span")];
  const video = cover.querySelector("video");
  const portrait = matchMedia("(orientation: portrait)");
  const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)");
  const offset = (state.server_now ?? Date.now()) - Date.now();
  video.muted = true;
  video.addEventListener("playing", () => video.classList.add("is-playing"));
  video.addEventListener("error", () => video.classList.remove("is-playing"));

  function loadClip() {
    video.classList.remove("is-playing");
    if (reduceMotion.matches) {
      video.pause();
      video.removeAttribute("src");
      video.load();
      return;
    }
    video.src = new URL(portrait.matches ? "phone.mp4" : "wide.mp4", media);
    video.play().catch(() => {});
  }

  function tick() {
    let seconds = Math.max(0, Math.ceil((state.opens_at - Date.now() - offset) / 1000));
    values.forEach((value, index) => {
      const unit = durationUnits[index];
      const count = Math.floor(seconds / unit);
      const label = {one: 0, few: 1, many: 2}[plurals.select(count)] ?? 2;
      const number = String(count).padStart(2, "0");
      const word = unitLabels[index][label];
      if (value.firstElementChild.textContent !== number) value.firstElementChild.textContent = number;
      if (value.lastElementChild.textContent !== word) value.lastElementChild.textContent = word;
      seconds %= unit;
    });
    if (Date.now() + offset >= state.opens_at) {
      clearInterval(timer);
      location.reload();
    }
  }

  portrait.addEventListener?.("change", loadClip);
  reduceMotion.addEventListener?.("change", loadClip);
  const timer = setInterval(tick, 250);
  document.addEventListener("visibilitychange", tick);
  tick();
  loadClip();

  if (state.owner === true && enter) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "winter-cover-owner";
    button.textContent = "Вход администратора";
    cover.append(button);
    button.addEventListener("click", () => {
      clearInterval(timer);
      document.removeEventListener("visibilitychange", tick);
      portrait.removeEventListener?.("change", loadClip);
      reduceMotion.removeEventListener?.("change", loadClip);
      video.pause();
      host.replaceChildren();
      root.classList.remove("winter-gate");
      enter();
    }, {once:true});
  }
}
