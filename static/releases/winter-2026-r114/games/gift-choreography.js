export const GIFT_IMPACTS = [550, 865, 1160, 1440, 1705, 1955, 2190, 2410, 2625, 2850];
export const GIFT_REVEAL = 3160;
export const GIFT_END = 4480;
export const FLIGHT = 295;

// Build the carton before the roof and handle, finishing on a visible piece.
const ORDER = [3, 5, 4, 2, 1, 0, 9, 8, 7, 6];
const ANGLES = [2.78, .35, -2.40, 1.96, -.55, -1.20, .92, 3.48, -.10, 4.23];
export const unit = (value) => Math.min(1, Math.max(0, value));
export const smooth = (value) => value * value * (3 - 2 * value);

export function giftFlight(index, elapsed) {
  const age = elapsed - GIFT_IMPACTS[index];
  const progress = unit(1 + age / FLIGHT);
  const remaining = (1 - progress) ** 1.55;
  const angle = ANGLES[index] + (index % 2 ? .56 : -.56) * progress;
  const distance = 1.34 * remaining;
  return { visible: age >= -FLIGHT, age, progress, x: Math.cos(angle) * distance,
    y: Math.sin(angle) * distance, z: (index % 2 ? .45 : -.30) * remaining,
    batch: ORDER[index] };
}

export function giftPose(elapsed) {
  const turn = smooth(unit((elapsed - GIFT_REVEAL) / 1130));
  const lift = Math.sin(Math.PI * turn) ** 1.2;
  const release = unit((elapsed - GIFT_REVEAL) / 620);
  return { turn, lift, release };
}

export function positionGiftAssembly(state, radius, elapsed) {
  const { turn, lift, release } = giftPose(elapsed);
  let impact = 0;
  for (let index = 0; index < GIFT_IMPACTS.length; index++) {
    const { visible, age, x, y, z, batch } = giftFlight(index, elapsed);
    const offset = state.pieceOffsets[batch];
    state.pieceVisible[batch] = visible;
    offset.set([radius * x, radius * y, radius * z]);
    if (age >= 0) impact = Math.max(impact, Math.exp(-age / 62));
  }
  state.yaw = -.54 + 2 * Math.PI * turn;
  state.pitch = .26 + .08 * lift;
  state.roll = lift * .13 * Math.sin(turn * Math.PI * 2);
  state.scale = .88 + .12 * smooth(release) + .065 * lift - .016 * impact;
  state.lift = radius * (.15 * lift - .014 * impact);
  state.light = .26 + .21 * impact + .39 * lift;
  state.whiteout = elapsed >= GIFT_REVEAL ? .36 * Math.exp(-(elapsed - GIFT_REVEAL) / 125) : 0;
}
