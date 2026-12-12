const media = new URL("./media/", import.meta.url);
const sectors = [
  ["#d5f1ff", "#82b9de"], ["#d8f4e8", "#87bcaa"], ["#ffe7b4", "#e7ae73"],
  ["#ffc5bc", "#e8847d"], ["#edc6e2", "#c68ebd"], ["#dcd0fc", "#9f8bc5"],
  ["#c4d6fd", "#849bce"], ["#c4d1f0", "#7385b4"],
];

// These coordinates are shared with the orthographic render. The frame and
// medallion stay fixed while the sector colors and enamel texture turn.
const SIZE = 1200;
const CX = 600;
const CY = 570;
const R = 412.38;
let instance = 0;

export function wheelMarkup(count) {
  count = Number.isInteger(count) && count > 0 ? count : 1;
  const key = "winter-wheel-" + (++instance);
  const arc = angle => [
    CX + R * Math.sin(angle), CY - R * Math.cos(angle),
  ].map(n => n.toFixed(3)).join(",");
  const step = 2 * Math.PI / count;
  const fills = sectors.map(([highlight, shade], i) => `
    <radialGradient id="${key}-ink-${i}" gradientUnits="userSpaceOnUse" cx="${CX}" cy="${CY}" r="${R}">
      <stop stop-color="${highlight}"/><stop offset="1" stop-color="${shade}"/>
    </radialGradient>`).join("");
  const slices = Array.from({length:count}, (_, i) => count === 1
    ? `<circle cx="${CX}" cy="${CY}" r="${R}" fill="url(#${key}-ink-0)"/>`
    : `<path d="M${CX},${CY} L${arc(i * step)} A${R},${R} 0 ${step > Math.PI ? 1 : 0} 1 ${arc((i + 1) * step)} Z"
        fill="url(#${key}-ink-${i % sectors.length})" stroke="#fff4dd" stroke-width="4"/>`
  ).join("");
  const art = name => `<image href="${new URL("wheel-" + name + "-3d.webp", media)}" width="${SIZE}" height="${SIZE}"/>`;
  return `<div class="winter-wheel-art" aria-hidden="true">
    <svg class="winter-wheel-scene" viewBox="0 0 ${SIZE} ${SIZE}" focusable="false">
      <defs>
        ${fills}
        <clipPath id="${key}-aperture"><circle cx="${CX}" cy="${CY}" r="${R}"/></clipPath>
        <radialGradient id="${key}-shade" gradientUnits="userSpaceOnUse" cx="${CX}" cy="${CY}" r="${R}">
          <stop offset=".90" stop-color="#081622" stop-opacity="0"/>
          <stop offset="1" stop-color="#081622" stop-opacity=".36"/>
        </radialGradient>
      </defs>
      <g clip-path="url(#${key}-aperture)">
        <g class="winter-wheel-rotor">
          ${art("disc")}
          <g class="winter-wheel-inlays">${slices}</g>
        </g>
      </g>
      <circle cx="${CX}" cy="${CY}" r="${R}" fill="url(#${key}-shade)"/>
      ${art("frame")}
      ${art("hub")}
    </svg>
  </div>`;
}

export function rotateWheel(el, index, count) {
  const reduced = document.documentElement.classList.contains("motion-lite") ||
    matchMedia("(prefers-reduced-motion: reduce)").matches;
  const previous = Number(el.dataset.rotation || 0);
  const stop = (360 - (index + 0.5) * (360 / count)) % 360;
  const current = previous % 360;
  const next = previous + 5 * 360 + ((stop + 360 - current) % 360);
  const time = reduced ? 0 : 3750;
  el.style.transition = time ? "transform 3.75s cubic-bezier(.14,.73,.15,1)" : "none";
  el.style.transform = "rotate(" + next + "deg)";
  el.dataset.rotation = String(next);
  return new Promise(resolve => setTimeout(resolve, time + 32));
}
