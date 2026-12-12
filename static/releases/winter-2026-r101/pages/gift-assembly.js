import { mountSweetGiftAssembly } from "../games/kovbox-view.js";
import { FLIGHT, GIFT_END, GIFT_IMPACTS, GIFT_REVEAL, giftFlight, giftPose, unit } from "../games/gift-choreography.js";
import { playGiftAssemblyCue } from "../games/gift-audio.js";
import { sweetGiftVariant } from "./product-models.js";
import { getSettings } from "./settings.js";

const TAU = 2 * Math.PI;
const COLORS = {
  classic: [130, 212, 255], chocolate: [255, 193, 128], snacks: [122, 245, 204], large: [255, 147, 178],
};

function makeEffects(canvas, variant) {
  const context = canvas.getContext("2d");
  if (!context) return () => {};
  const tint = COLORS[variant].join(",");
  const spark = (opacity) => `rgba(${tint},${opacity})`;
  const flecks = Array.from({ length: 68 }, (_, index) => {
    const phase = (index * 2.39996) % TAU;
    return { phase, spread: .48 + ((index * 17) % 31) / 41, size: .7 + index % 4 * .37 };
  });

  return (elapsed) => {
    const width = canvas.clientWidth, height = canvas.clientHeight;
    if (!width || !height) return;
    const ratio = Math.min(1.6, devicePixelRatio);
    const pixelWidth = Math.round(width * ratio), pixelHeight = Math.round(height * ratio);
    if (canvas.width !== pixelWidth || canvas.height !== pixelHeight) {
      canvas.width = pixelWidth;
      canvas.height = pixelHeight;
    }
    context.setTransform(ratio, 0, 0, ratio, 0, 0);
    context.clearRect(0, 0, width, height);
    const scale = Math.min(width * .86, height);
    const travel = scale * .42;
    context.translate(width / 2, height / 2);
    context.globalCompositeOperation = "lighter";
    for (let index = 0; index < GIFT_IMPACTS.length; index++) {
      const flight = giftFlight(index, elapsed);
      if (!flight.visible || flight.age > 230) continue;
      if (flight.age < 0) {
        const previous = giftFlight(index, elapsed - 68);
        const startX = previous.x * travel, startY = -previous.y * travel;
        const endX = flight.x * travel, endY = -flight.y * travel;
        if (Math.hypot(endX - startX, endY - startY) < 1) continue;
        const tail = context.createLinearGradient(startX, startY, endX, endY);
        tail.addColorStop(0, spark(0));
        tail.addColorStop(1, spark(.46 * Math.sin(Math.PI * flight.progress)));
        context.strokeStyle = tail;
        context.lineWidth = 2.5;
        context.beginPath();
        context.moveTo(startX, startY);
        context.quadraticCurveTo(startX * .70, endY * 1.16, endX, endY);
        context.stroke();
        continue;
      }
      const progress = flight.age / 230;
      const arrival = giftFlight(index, GIFT_IMPACTS[index] - FLIGHT * .6);
      const ox = arrival.x * travel * .35, oy = -arrival.y * travel * .35;
      context.fillStyle = spark(.82 * (1 - progress) ** 2);
      for (let ray = 0; ray < 9; ray++) {
        const { phase, spread, size } = flecks[index * 5 + ray];
        const radius = scale * (.014 + progress * .105) * spread;
        context.fillRect(ox + Math.cos(phase) * radius, oy + Math.sin(phase) * radius, size, size);
      }
    }

    const age = elapsed - GIFT_REVEAL;
    const charge = unit((elapsed - GIFT_IMPACTS[9]) / (GIFT_REVEAL - GIFT_IMPACTS[9]));
    if (charge === 0 || age > 1270) return;
    const bloom = unit(age / 930);
    const alpha = (age < 0 ? charge * .66 : (1 - bloom) ** 1.35);
    const spin = elapsed / 140;
    for (let ring = 0; ring < 3; ring++) {
      const radius = scale * (.13 + bloom * .51 + ring * .025);
      context.strokeStyle = spark(alpha * (.60 - ring * .15));
      context.lineWidth = 3.6 - ring;
      context.beginPath();
      context.ellipse(0, 0, radius, radius * (.39 + ring * .065), ring * 1.05 + spin * .25,
        spin + ring, spin + ring + Math.PI * 1.14);
      context.stroke();
    }
    if (age < 0) return;
    for (const { phase, spread, size } of flecks) {
      const radius = scale * (.06 + bloom * .55) * spread;
      const angle = phase + bloom * 1.2;
      const x = Math.cos(angle) * radius;
      const y = Math.sin(angle) * radius * .77;
      context.fillStyle = spark(alpha * spread);
      context.fillRect(x, y, size * 2.6, size);
      if (age < 540) {
        context.fillStyle = `rgba(255,255,255,${alpha * .69})`;
        context.fillRect(x + size, y - size, size, size * 3);
      }
    }
  };
}

function flatPieces(host, asset) {
  // The fallback still builds the silhouette in ten steps if WebGL is unavailable.
  const cuts = [
    "0 0,100 0,100 18,55 25,0 30", "0 30,55 25,48 43,0 47",
    "55 25,100 18,100 36,48 43", "0 47,48 43,41 63,0 59",
    "48 43,100 36,100 54,41 63", "0 59,41 63,47 76,0 80",
    "41 63,100 54,100 70,47 76", "0 80,47 76,53 90,0 100",
    "47 76,100 70,100 86,53 90", "53 90,100 86,100 100,0 100",
  ];
  return cuts.reverse().map((polygon) => {
    const piece = document.createElement("span");
    const image = new Image();
    image.src = asset;
    image.alt = "";
    image.draggable = false;
    image.style.clipPath = `polygon(${polygon.split(",").map((pair) => pair.split(" ").map((n) => n + "%").join(" ")).join(",")})`;
    piece.append(image);
    host.append(piece);
    return piece;
  });
}

export function showGiftAssembly(item) {
  const variant = sweetGiftVariant(item?.lootbox_pool_code);
  if (!variant) return;
  const asset = new URL(`../media/sweet-gifts/${variant}.webp`, import.meta.url).href;
  const reduced = getSettings().reduceMotion || matchMedia("(prefers-reduced-motion: reduce)").matches;
  const modal = window.kov.showModal(`
    <div class="gift-forge-glow" aria-hidden="true"></div>
    <div class="gift-forge-stage" aria-hidden="true">
      <div class="gift-forge-model"><img alt="" draggable="false"></div>
      <div class="gift-forge-pieces"></div>
      <canvas class="gift-forge-effects"></canvas>
    </div>
    <button class="gift-forge-confirm" type="button" hidden>Готово</button>
  `, {label:item.name, preserveScroll:true, cinematic:true});
  modal.classList.add("gift-forge", "sweet-gift-preview");
  modal.dataset.gift = variant;
  const model = modal.querySelector(".gift-forge-model");
  const poster = model.querySelector("img");
  poster.src = asset;
  const confirm = modal.querySelector(".gift-forge-confirm");
  const fragments = modal.querySelector(".gift-forge-pieces");
  const effects = makeEffects(modal.querySelector(".gift-forge-effects"), variant);
  let frame, timeout, view, flat, stopped = false, done = false;
  let elapsed = 0, hit = 0, charging = false, revealed = false;

  function finish() {
    if (done) return;
    done = true;
    modal.classList.add("gift-forge-complete");
    confirm.hidden = false;
    confirm.focus({preventScroll:true});
  }

  function tick(time) {
    if (!modal.isConnected || stopped) return;
    elapsed = time;
    const previousHit = hit;
    while (hit < GIFT_IMPACTS.length && elapsed >= GIFT_IMPACTS[hit]) hit++;
    if (hit > previousHit && elapsed - GIFT_IMPACTS[hit - 1] < 125) {
      playGiftAssemblyCue(variant, "attach", hit - 1);
    }
    if (!charging && elapsed >= GIFT_IMPACTS[9] + 88) {
      charging = true;
      if (elapsed < GIFT_REVEAL) playGiftAssemblyCue(variant, "charge");
    }
    if (!revealed && elapsed >= GIFT_REVEAL) {
      revealed = true;
      modal.classList.add("gift-forge-reveal");
      if (elapsed - GIFT_REVEAL < 200) playGiftAssemblyCue(variant, "reveal");
    }

    effects(elapsed);
    const surge = hit > 0 ? Math.exp(-(elapsed - GIFT_IMPACTS[hit - 1]) / 140) : 0;
    const flash = revealed ? .56 * Math.exp(-(elapsed - GIFT_REVEAL) / 175) : 0;
    modal.style.setProperty("--forge-bloom", .29 + hit * .023 + surge * .12 + flash);
    if (elapsed >= GIFT_END) finish();
  }

  function fallback() {
    if (flat || stopped || !modal.isConnected) return;
    clearTimeout(timeout);
    view?.dispose();
    model.classList.remove("is-live");
    if (done || reduced) return finish();
    flat = flatPieces(fragments, asset);
    let previous = performance.now();
    function draw(now) {
      if (stopped || !modal.isConnected) return;
      const time = Math.min(GIFT_END, elapsed + Math.min(60, Math.max(0, now - previous)));
      previous = now;
      for (let i = 0; i < flat.length; i++) {
        const flight = giftFlight(i, time);
        const piece = flat[i];
        piece.style.opacity = flight.visible && time < GIFT_REVEAL ? unit(flight.progress * 5) : 0;
        piece.style.transform = `translate(${flight.x * 47}%,${-flight.y * 47}%) rotate(${(i % 2 ? 28 : -32) * (1-flight.progress)}deg)`;
      }
      const { turn, lift } = giftPose(time);
      poster.style.transform = `translateY(${-lift * 7}%) perspective(900px) rotateY(${360 * turn}deg)`;
      tick(time);
      if (time < GIFT_END) frame = requestAnimationFrame(draw);
    }
    frame = requestAnimationFrame(draw);
  }

  const releaseGuard = window.kov.onModalBeforeClose(({ reason }) => {
    if (modal.isConnected && !done && reason === "user") return false;
  });
  const observer = new MutationObserver(() => {
    if (modal.isConnected) return;
    stopped = true;
    clearTimeout(timeout);
    cancelAnimationFrame(frame);
    view?.dispose();
    observer.disconnect();
    releaseGuard();
  });
  observer.observe(document.getElementById("modal-root"), { childList:true });
  confirm.addEventListener("click", () => window.closeModal());
  if (reduced) {
    finish();
    return;
  }
  timeout = setTimeout(fallback, 1550);
  view = mountSweetGiftAssembly(model, variant, {
    onStart: () => clearTimeout(timeout),
    onFrame: tick,
    onFallback: fallback,
  });
  if (!view) fallback();
}
