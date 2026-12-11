export const ROW = 1200;
export const LANES = [-480,0,480];

function mix(seed,row) {
  let value = (seed ^ Math.imul(row,2654435761)) >>> 0;
  value = Math.imul(value ^ (value >>> 16),0x7feb352d) >>> 0;
  return (value ^ (value >>> 15)) >>> 0;
}

export function objects(seed,row) {
  if (row < 2) return [];
  const bits = mix(seed,row);
  const safe = row % 4 === 0 ? 1 : mix(seed,Math.floor(row/4)) % 3;
  const remaining = [0,1,2].filter(lane => lane !== safe);
  const position = row * ROW, drops = [];
  if (row > 3 && row % 7 !== 0) {
    drops.push([bits & 8 ? "barrier" : "log",remaining[bits % 2],position]);
    if (row > 24 && bits % 7 < 2) drops.push(["log",remaining[1-bits % 2],position]);
  }
  if (row % 32 === 3) {
    for (const offset of [-320,0,320]) drops.push(["flake",safe,position+offset]);
  } else if (row % 23 === 12) {
    drops.push(["rocket",safe,position]);
  } else if (bits % 5 < 3) {
    drops.push(["gift",safe,position]);
  }
  return drops;
}

export function step(s,seed,control) {
  if (!s.lives) return [];
  const events = [], lane = control & 3;
  if (lane !== s.lane || (control & 4) && !(s.last & 4)) s.activity = 160;
  if ((control & 4) && !(s.last & 4) && !s.jump && !s.boost) {
    s.jump = 16;
    events.push("jump");
  }
  s.last = control;
  s.lane = lane;
  s.tick++;
  s.x += Math.min(108,Math.max(-108,LANES[lane]-s.x));
  s.jump = Math.max(0,s.jump-1);
  s.immune = Math.max(0,s.immune-1);
  if (s.boost === 1) s.immune = Math.max(s.immune,10);
  s.boost = Math.max(0,s.boost-1);
  let speed = Math.min(58,42+Math.floor(s.distance/75000));
  if (s.boost) speed += Math.min(30,(110-s.boost)*5,s.boost*5);
  const start = s.distance, end = start+speed;
  s.distance = end;
  for (let row = Math.max(2,Math.floor((start-320)/ROW)); row <= Math.floor((end+320)/ROW); row++) {
    for (const [kind,index,position] of objects(seed,row)) {
      if (!(start < position && position <= end) || Math.abs(s.x-LANES[index]) > 195) continue;
      if (kind === "log" || kind === "barrier") {
        if (!(s.boost || s.immune || kind === "log" && s.jump >= 4 && s.jump <= 13)) {
          s.lives--;
          s.immune = 26;
          events.push("hit");
        }
      } else if (kind === "rocket" && !s.boost) {
        s.boost = 110;
        events.push("rocket");
      } else if (!s.boost && s.jump < 11) {
        if (kind === "gift") s.gifts++;
        events.push(kind);
      }
    }
  }
  if (s.activity) s.activity--;
  return events;
}
