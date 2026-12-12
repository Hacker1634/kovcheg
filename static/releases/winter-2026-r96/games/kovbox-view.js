import { perspective } from "./projection.js";
import { RenderBudget } from "./render-budget.js";
import { readStaticBytes } from "../startup-assets.js";
import { KOVBOX_MODELS, kovboxModelName } from "./kovbox-models.js";

export { kovboxModelName };

// Linear RGB for the light diffused through each frosted shell.
const INNER_LIGHT = {
  bronze: [1, .34, .083], silver: [.37, .66, 1], gold: [1, .60, .078],
  rainbow: [.65, .39, 1], ice: [.075, .67, 1], festive: [1, .12, .17],
};
const BASE = new URL("../media/kovboxes/", import.meta.url);
const BASE_STRIDE = 18;
const TAU = 2 * Math.PI;
const DEFAULT_POSE = { yaw: -.63, pitch: .32, shift: 0, lift: 0 };
const DRAG_AXES = ["yaw", "pitch", "shift", "lift"];
const TOKEN_POSE = { yaw: -.55, pitch: .21, roll: -.06, scale: .64 };
const GIFT_POSE = { yaw: -.54, pitch: .26 };
const GIFT_VARIANTS = ["classic", "chocolate", "snacks", "large"];

function modelState(pose, interactive) {
  return { ...DEFAULT_POSE, light: interactive ? .34 : .14,
    coreGlow: interactive ? .48 : .42, scale: 1, roll: 0, ...pose };
}

export function springStep(state, target, velocity, dt, axes = DRAG_AXES) {
  const damping = 13;
  const frequency = 13;
  const decay = Math.exp(-damping * dt);
  const cos = Math.cos(frequency * dt);
  const sin = Math.sin(frequency * dt);
  let moving = false;
  for (const axis of axes) {
    const displacement = state[axis] - target[axis];
    const offset = (velocity[axis] + damping * displacement) / frequency;
    const next = decay * (displacement * cos + offset * sin);
    const speed = -damping * next + decay * frequency * (offset * cos - displacement * sin);
    if (Math.abs(next) < .001 && Math.abs(speed) < .01) {
      state[axis] = target[axis];
      velocity[axis] = 0;
    } else {
      state[axis] = target[axis] + next;
      velocity[axis] = speed;
      moving = true;
    }
  }
  return moving;
}

function nearestTurn(angle, current) {
  const delta = angle - current;
  return current + Math.atan2(Math.sin(delta), Math.cos(delta));
}
const cache = new Map();
const ease = (t) => t * t * t * (10 + t * (-15 + 6 * t));
const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

export function readMesh(buffer) {
  const data = new DataView(buffer);
  const version = data.getUint16(4, true);
  const stride = version === 3 ? 22 : BASE_STRIDE;
  if (data.getUint32(0) !== 0x4b424f58 || (version !== 2 && version !== 3)) {
    throw new Error("Invalid Kovbox mesh");
  }
  const count = data.getUint16(6, true);
  const radius = data.getFloat32(8, true);
  if (!count || !Number.isFinite(radius) || radius < .01 || radius > 4) throw new Error("Invalid Kovbox bounds");
  let offset = 12;
  const batches = [];
  for (let i = 0; i < count; i++) {
    const vertices = data.getUint32(offset, true);
    const indices = data.getUint32(offset + 4, true);
    offset += 8;
    if (!vertices || vertices > 65536 || !indices || indices % 3) throw new Error("Invalid Kovbox batch");
    const vertexBytes = new Uint8Array(buffer, offset, vertices * stride);
    offset += vertexBytes.byteLength;
    const indexBytes = new Uint8Array(buffer, offset, indices * 2);
    offset += indexBytes.byteLength;
    batches.push({ vertexBytes, indexBytes, indices, stride });
  }
  if (offset !== buffer.byteLength) throw new Error("Invalid Kovbox mesh length");
  return { batches, radius };
}

async function fetchMesh(name, directory) {
  if (typeof DecompressionStream === "function") {
    try {
      const bytes = await readStaticBytes(new URL(name + ".bin.gz", directory));
      const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"));
      return readMesh(await new Response(stream).arrayBuffer());
    } catch (error) {
      console.warn("Повторная загрузка 3D-модели без сжатия", name, error);
    }
  }
  return readMesh(await readStaticBytes(new URL(name + ".bin", directory)));
}

export function prepareKovboxMeshes() {
  return Promise.allSettled([...KOVBOX_MODELS, "beta-token"].map((name) => loadMesh(name).ready));
}

function loadMesh(name, directory = BASE) {
  const key = new URL(name, directory).href;
  let entry = cache.get(key);
  cache.delete(key);
  if (!entry) {
    entry = { mesh: null };
    entry.ready = fetchMesh(name, directory)
      .then((mesh) => (entry.mesh = mesh))
      .catch((error) => {
        if (cache.get(key) === entry) cache.delete(key);
        throw error;
      });
  }
  cache.set(key, entry);
  return entry;
}

export const MODEL_ROTATION_GLSL = `
mat3 modelRotation(vec4 pose) {
  float yc = cos(pose.x), ys = sin(pose.x);
  mat3 yaw = mat3(yc,0.,-ys, 0.,1.,0., ys,0.,yc);
  float pc = cos(pose.y), ps = sin(pose.y);
  mat3 pitch = mat3(1.,0.,0., 0.,pc,ps, 0.,-ps,pc);
  float rc = cos(pose.z), rs = sin(pose.z);
  mat3 roll = mat3(rc,rs,0., -rs,rc,0., 0.,0.,1.);
  return roll * pitch * yaw;
}
`;

const VERTEX = `
attribute vec3 aPosition;
attribute vec3 aNormal;
attribute vec3 aColor;
attribute vec3 aEmission;
attribute vec3 aMaterial;
attribute vec4 aDecorLight;
uniform mat4 uProjection;
uniform vec4 uPose;
uniform vec3 uPlacement;
uniform vec3 uPieceOffset;
uniform vec2 uLid;
varying vec3 vPosition;
varying vec3 vNormal;
varying vec3 vLocal;
varying vec3 vLocalRay;
varying vec3 vColor;
varying vec3 vEmission;
varying vec3 vMaterial;
varying vec4 vDecorLight;
${MODEL_ROTATION_GLSL}
void main() {
  mat3 rotation = modelRotation(uPose);
  vLocal = aPosition / 8192.;
  vec3 hinge = vec3(0., .25 * uLid.y, -.48 * uLid.y);
  float ca = cos(uLid.x), sa = sin(uLid.x);
  mat3 lidRotation = mat3(1.,0.,0.,0.,ca,sa,0.,-sa,ca);
  vec3 hinged = hinge + lidRotation * (vLocal - hinge);
  vPosition = rotation * (hinged * uPose.w) + vec3(uPlacement.xy, -uPlacement.z);
  vPosition += uPieceOffset;
  vNormal = rotation * lidRotation * aNormal;
  vLocalRay = vec3(dot(rotation[0], vPosition), dot(rotation[1], vPosition), dot(rotation[2], vPosition));
  vColor = aColor;
  vEmission = aEmission;
  vMaterial = aMaterial;
  vDecorLight = aDecorLight;
  gl_Position = uProjection * vec4(vPosition, 1.);
}`;

const FRAGMENT = `
precision mediump float;
uniform float uLight;
uniform float uWhiteout;
uniform float uCoreGlow;
uniform float uCharacter;
uniform vec3 uInnerLight;
uniform float uRainbow;
uniform float uPanelCenterY;
uniform bool uGroundShadow;
uniform vec2 uGarlandLight;
varying vec3 vPosition;
varying vec3 vNormal;
varying vec3 vLocal;
varying vec3 vLocalRay;
varying vec3 vColor;
varying vec3 vEmission;
varying vec3 vMaterial;
varying vec4 vDecorLight;
// Rectangular studio lights reflected across the bevels and polished faces.
float panel(vec3 ray, vec3 direction, vec3 axis, float width, float softness) {
  float angle = dot(ray, direction);
  float edge = abs(dot(ray, axis));
  return smoothstep(.68 - softness, .94, angle) *
    (1. - smoothstep(width, width + softness, edge));
}
void main() {
  if (uGroundShadow) {
    vec2 ground = vLocal.xz;
    float ambient = length((ground - vec2(.16,-.12)) / vec2(.93,.62));
    float contact = length(vec2(abs(ground.x) - .237, ground.y - .071) / vec2(.31,.40));
    float shadow = .30 * (1. - smoothstep(.09,1.,ambient)) +
      .54 * (1. - smoothstep(.10,1.,contact));
    gl_FragColor = vec4(.012,.018,.032,shadow);
    return;
  }
  vec3 n = normalize(vNormal);
  vec3 view = normalize(-vPosition);
  vec3 base = vColor * vColor;
  float luminance = dot(base, vec3(.21,.72,.07));
  base = max(vec3(.0), mix(vec3(luminance), base, 1.20));
  float materialBits = vMaterial.z * 255.;
  float ice = step(127.5, materialBits);
  float occlusion = clamp((materialBits - ice * 128.) / 127., .13, 1.);
  vec3 ray = reflect(-view, n);
  float rough = max(.12, vMaterial.x);
  float metal = vMaterial.y;
  vec3 key = vec3(-.46,.64,.615);
  vec3 fill = vec3(.71,.26,.654);
  vec3 rim = vec3(.32,.79,-.522);
  vec3 warm = vec3(1.,.84,.64);
  vec3 cool = vec3(.61,.82,1.);
  float keyLight = max(0., dot(n, key));
  float fillLight = max(0., dot(n, fill));
  float rimLight = max(0., dot(n, rim));
  float facing = max(0., dot(n, view));
  float grazing = (1. - facing) * (1. - facing);
  float softness = .075 + rough * .38;
  float softbox = panel(ray, key, vec3(.80,.59,-.01), .23, softness);
  float strip = panel(ray, fill, vec3(.32,-.93,.02), .09, softness);
  float top = smoothstep(.39,.99,ray.y);
  float bouncePanel = panel(ray, vec3(-.74,-.46,.49), vec3(.50,-.86,-.03), .15, .19 + rough * .34);
  vec3 bounce = vec3(.16,.19,.26) + .12 * max(0., n.y);
  vec3 direct = warm * (keyLight * 1.08) + cool * (fillLight * .55 + rimLight * .30);
  vec3 diffuse = bounce * occlusion + direct * mix(.40, 1., occlusion);
  diffuse += uCharacter * (.32 * keyLight * warm + .20 * fillLight * cool);
  vec3 metalTint = mix(vec3(.072), mix(base, sqrt(base), .48), metal);
  vec3 fresnel = metalTint + (1. - metalTint) * (grazing * .26);
  vec3 studio = vec3(.11,.15,.23) + warm * (1.64 * softbox + .31 * top) + cool * (1.36 * strip + .52 * bouncePanel);
  vec3 color = base * diffuse * (1. - metal * .20) + fresnel * studio * mix(.25, 1., occlusion);
  color += cool * (.14 * rimLight * grazing * occlusion);
  if (ice > .5) {
    float crystal = sin(vLocal.x * 39. + vLocal.y * 12.) + sin(vLocal.y * 34. + vLocal.z * 29.);
    color += cool * smoothstep(1.46,1.91,crystal) * (.027 + grazing * .053);
  }
  vec3 strips = vEmission * vEmission;
  float saturation = max(max(base.r, base.g), base.b) - min(min(base.r, base.g), base.b);
  float inlay = smoothstep(.06,.32,saturation) * (1. - .32 * grazing);
  color += strips * (1.04 + uLight * .66 + uCoreGlow * 1.9);
  color += base * inlay * uCoreGlow * (.87 + softbox * .21);
  vec3 glow = vDecorLight.rgb * uGarlandLight.x + vDecorLight.a * vec3(1.,.56,.18) * uGarlandLight.y;
  color += glow * (vec3(.31) + sqrt(base) * .73) * (1.12 + .29 * grazing);
  float opacity = 1.;
  if (uInnerLight.r > 0.) {
    vec3 local = vLocal - vec3(0.,uPanelCenterY,0.);
    vec3 extent = abs(local);
    float outer = max(extent.x, max(extent.y, extent.z));
    float across = extent.x + extent.y + extent.z - outer - min(extent.x,min(extent.y,extent.z));
    float walls = (1. - smoothstep(1.080,1.172,outer)) * (1. - .66 * smoothstep(.77,1.03,across));
    float lamp = max(strips.r, max(strips.g, strips.b));
    float greenery = smoothstep(.028,.16,base.g-base.r) * smoothstep(.03,.16,base.g-base.b);
    float glass = walls * (1. - (1. - uRainbow) * .69 * smoothstep(.28,.79,lamp)) *
      (1. - (1. - uRainbow) * .97 * greenery);

    // Sample the colored plate just behind the polished wall. The position
    // shifts through the glass with the viewing angle and crosses no bulb.
    vec3 axis = extent.x >= extent.y && extent.x >= extent.z ? vec3(1.,0.,0.) :
      extent.y >= extent.z ? vec3(0.,1.,0.) : vec3(0.,0.,1.);
    vec3 face = axis * sign(local);
    vec3 transmitted = refract(normalize(vLocalRay),face,.69);
    float depth = 0.0660;
    vec3 backing = local + transmitted * (depth / max(.36,abs(dot(transmitted,face))));
    vec3 inPlane = abs(backing) * (1. - axis);
    float edge = max(inPlane.x,max(inPlane.y,inPlane.z));
    float plate = 1. - smoothstep(.780,.913,edge);
    float fineRim = smoothstep(.756,.824,edge) * (1. - smoothstep(.835,.905,edge));

    vec3 tint = mix(uInnerLight, sqrt(base), .19 + .09 * inlay);
    if (uRainbow > .5) {
      // The original vertex colors carry the full rainbow, including the
      // warm top and the green side. Lit glass keeps those hues.
      vec3 nativeTint = vColor * vColor;
      float peak = max(nativeTint.r,max(nativeTint.g,nativeTint.b));
      vec3 saturated = pow(nativeTint / max(.34,peak),vec3(1.24)) * (.71 + .35 * peak);
      tint = mix(nativeTint * .81,saturated,smoothstep(.06,.29,saturation));
    }
    float power = 2.0300 + .33 * uCoreGlow + .34 * uLight;
    float lightField = .19 + .81 * plate;
    vec3 coloredPlate = tint * power * lightField * (.88 + .12 * occlusion);
    coloredPlate += mix(tint,vec3(.76,.89,1.),.32) * fineRim * .43;

    // The clear coat keeps a light rolloff across faces. Reflections move
    // with the camera, independently of the illuminated material underneath.
    float glossSpread = 0.1300;
    float frontSoftbox = panel(ray, key, vec3(.80,.59,-.01), .23, glossSpread);
    float sideSoftbox = panel(ray, fill, vec3(.32,-.93,.02), .13, glossSpread*.86);
    float brightLine = panel(ray, vec3(-.61,.19,.77), vec3(.78,-.12,.60), .087, glossSpread*.46);
    // Broad studio light and a thin glint on the raised lip. The surface
    // reflection is laid over the colored backing in its own coordinates.
    float u = axis.x > .5 ? local.z : local.x;
    float v = axis.y > .5 ? local.z : local.y;
    float tilt = axis.x > .5 ? transmitted.z : transmitted.x;
    float sheet = v - u * .105 + tilt * .19;
    float ribbon = smoothstep(.24 - glossSpread,.40 + glossSpread,sheet) *
      (1. - smoothstep(.64,.81 + glossSpread,sheet));
    ribbon *= (1. - smoothstep(.62,.84,abs(u))) * (.48 + .52 * facing);
    float lip = smoothstep(.794,.861,edge) * (1. - smoothstep(.866,.917,edge));
    float coat = 0.7700 * (.66 * frontSoftbox + .53 * sideSoftbox +
      .23 * top + .26 * brightLine + .25 * grazing + ribbon * 1.12 + lip * .36);
    float blueGreen = uRainbow * smoothstep(.08,.44,max(tint.g,tint.b)-tint.r);
    vec3 reflectionTint = mix(vec3(.87,.95,1.),tint,.23 + uRainbow * .42 + .28 * blueGreen);
    vec3 reflection = reflectionTint * coat * (1. - .27 * blueGreen);
    float occluded = .57 + .43 * smoothstep(.10,.66,occlusion);
    vec3 glassColor = coloredPlate * (.94 + .088 * keyLight + .048 * fillLight) + reflection * occluded;
    color = mix(color, glassColor, glass * (.92 + .05 * uRainbow + .025 * blueGreen));

    // Keeping outward depth-tested faces avoids stacking transparent layers.
    // The metal corners, snow, emblems and garlands stay solid.
    float transmission = 0.1850 * glass * (.74 + .26 * facing) * (1. - .28 * grazing);
    opacity = mix(1. - transmission, 1., uWhiteout);
  }
  color *= 1. + uLight * .23;
  vec3 film = color * (1. + color * .52) / (.87 + color * (1.22 + color * .52));
  vec3 displayColor = mix(sqrt(film), vec3(.97,.992,1.), uWhiteout);
  gl_FragColor = vec4(displayColor * opacity, opacity);
}`;

export function compile(gl, type, source) {
  const shader = gl.createShader(type);
  gl.shaderSource(shader, source);
  gl.compileShader(shader);
  if (gl.getShaderParameter(shader, gl.COMPILE_STATUS)) return shader;
  const message = gl.getShaderInfoLog(shader);
  gl.deleteShader(shader);
  throw new Error(message || "Could not compile Kovbox shader");
}

export class KovboxRenderer {
  constructor(gl, mesh, innerLight = [0, 0, 0], { rainbow = false, panelCenterY = 0 } = {}) {
    this.gl = gl;
    this.innerLight = innerLight;
    this.rainbow = rainbow;
    this.panelCenterY = panelCenterY;
    this.radius = mesh.radius;
    this.budget = new RenderBudget(matchMedia("(pointer: coarse)").matches ||
      Boolean(document.documentElement.dataset.kovTelegram));
    const program = gl.createProgram();
    const shaders = [];
    try {
      shaders.push(compile(gl, gl.VERTEX_SHADER, VERTEX));
      shaders.push(compile(gl, gl.FRAGMENT_SHADER, FRAGMENT));
      for (const shader of shaders) gl.attachShader(program, shader);
      gl.linkProgram(program);
      if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw new Error("Could not prepare Kovbox shading");
    } catch (error) {
      gl.deleteProgram(program);
      throw error;
    } finally {
      for (const shader of shaders) gl.deleteShader(shader);
    }
    this.program = program;
    this.projection = gl.getUniformLocation(program, "uProjection");
    this.pose = gl.getUniformLocation(program, "uPose");
    this.placement = gl.getUniformLocation(program, "uPlacement");
    this.pieceOffset = gl.getUniformLocation(program, "uPieceOffset");
    this.lid = gl.getUniformLocation(program, "uLid");
    this.light = gl.getUniformLocation(program, "uLight");
    this.whiteout = gl.getUniformLocation(program, "uWhiteout");
    this.coreGlow = gl.getUniformLocation(program, "uCoreGlow");
    this.character = gl.getUniformLocation(program, "uCharacter");
    this.innerLightLocation = gl.getUniformLocation(program, "uInnerLight");
    this.rainbowLocation = gl.getUniformLocation(program, "uRainbow");
    this.panelCenterLocation = gl.getUniformLocation(program, "uPanelCenterY");
    this.groundShadow = gl.getUniformLocation(program, "uGroundShadow");
    this.garlandLight = gl.getUniformLocation(program, "uGarlandLight");
    this.decorLight = gl.getAttribLocation(program, "aDecorLight");
    this.attributes = [
      [gl.getAttribLocation(program, "aPosition"), gl.SHORT, false, 0],
      [gl.getAttribLocation(program, "aNormal"), gl.BYTE, true, 6],
      [gl.getAttribLocation(program, "aColor"), gl.UNSIGNED_BYTE, true, 9],
      [gl.getAttribLocation(program, "aEmission"), gl.UNSIGNED_BYTE, true, 12],
      [gl.getAttribLocation(program, "aMaterial"), gl.UNSIGNED_BYTE, true, 15],
    ];
    this.uploaded = new Map();
    this.selectBatches(mesh.batches);
    this.ground = mesh.ground ? this.uploadBatch(mesh.ground) : null;
    gl.useProgram(program);
    gl.enable(gl.DEPTH_TEST);
    gl.enable(gl.CULL_FACE);
    for (const [position] of this.attributes) gl.enableVertexAttribArray(position);
  }

  selectBatches(batches) {
    this.batches = batches.map((batch) => this.uploadBatch(batch));
  }

  uploadBatch(batch) {
    if (this.uploaded.has(batch)) return this.uploaded.get(batch);
    const gl = this.gl;
    const { vertexBytes, indexBytes, indices, stride } = batch;
    const vertex = gl.createBuffer();
    const index = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, vertex);
    gl.bufferData(gl.ARRAY_BUFFER, vertexBytes, gl.STATIC_DRAW);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, index);
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, indexBytes, gl.STATIC_DRAW);
    const uploaded = { vertex, index, indices, stride };
    this.uploaded.set(batch, uploaded);
    return uploaded;
  }

  draw(width, height, state, delta) {
    const gl = this.gl;
    gl.useProgram(this.program);
    const changed = this.budget.observe(delta, delta < .05);
    if (changed || width !== this.width || height !== this.height) {
      this.width = width;
      this.height = height;
      const ratio = this.budget.ratio(width, height, devicePixelRatio, 1.8, 510000);
      gl.canvas.width = Math.max(1, Math.round(width * ratio));
      gl.canvas.height = Math.max(1, Math.round(height * ratio));
      gl.viewport(0, 0, gl.drawingBufferWidth, gl.drawingBufferHeight);
      const fov = .43;
      const aspect = width / height;
      const fill = .97 * Math.min(1, aspect);
      this.distance = this.radius / Math.sin(Math.atan(Math.tan(fov / 2) * fill));
      this.cameraProjection = perspective(fov, aspect, .2, 60);
      gl.uniformMatrix4fv(this.projection, false, this.cameraProjection);
    }
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.uniform4f(this.pose, state.yaw, state.pitch, state.roll, state.scale);
    gl.uniform3f(this.placement, state.shift, state.lift, this.distance);
    gl.uniform1f(this.light, state.light);
    gl.uniform1f(this.whiteout, state.whiteout || 0);
    gl.uniform1f(this.coreGlow, state.coreGlow || 0);
    gl.uniform1f(this.character, this.ground ? 1 : 0);
    gl.uniform3fv(this.innerLightLocation, this.innerLight);
    gl.uniform1f(this.rainbowLocation, this.rainbow ? 1 : 0);
    gl.uniform1f(this.panelCenterLocation, this.panelCenterY);
    gl.uniform2f(this.garlandLight, state.auroraLight || 0, state.amberLight || 0);
    for (const [position] of this.attributes) gl.enableVertexAttribArray(position);
    gl.uniform3f(this.pieceOffset, 0, 0, 0);
    gl.uniform2f(this.lid, 0, 0);
    if (state.lidAngle) gl.disable(gl.CULL_FACE);
    if (this.ground) {
      gl.uniform1i(this.groundShadow, 1);
      gl.enable(gl.BLEND);
      gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      gl.depthMask(false);
      this.drawBatch(this.ground);
      gl.depthMask(true);
      gl.disable(gl.BLEND);
      gl.uniform1i(this.groundShadow, 0);
    }
    for (let index = 0; index < this.batches.length; index++) {
      if (state.pieceOffsets) gl.uniform3fv(this.pieceOffset, state.pieceOffsets[index]);
      if (state.lidAngle && index === 5) gl.uniform2f(this.lid, state.lidAngle, this.radius);
      this.drawBatch(this.batches[index]);
    }
    if (state.lidAngle) gl.enable(gl.CULL_FACE);
  }

  drawBatch({ vertex, index, indices, stride }) {
    const gl = this.gl;
    gl.bindBuffer(gl.ARRAY_BUFFER, vertex);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, index);
    for (const [position, type, normalized, offset] of this.attributes) {
      gl.vertexAttribPointer(position, 3, type, normalized, stride, offset);
    }
    if (stride > BASE_STRIDE) {
      gl.enableVertexAttribArray(this.decorLight);
      gl.vertexAttribPointer(this.decorLight, 4, gl.UNSIGNED_BYTE, true, stride, BASE_STRIDE);
    } else {
      gl.disableVertexAttribArray(this.decorLight);
      gl.vertexAttrib4f(this.decorLight, 0, 0, 0, 0);
    }
    gl.drawElements(gl.TRIANGLES, indices, gl.UNSIGNED_SHORT, 0);
  }

  dispose() {
    const gl = this.gl;
    for (const { vertex, index } of this.uploaded.values()) {
      gl.deleteBuffer(vertex);
      gl.deleteBuffer(index);
    }
    gl.deleteProgram(this.program);
  }
}

// One view per open card or stage. Geometry is uploaded once and reused for
// every angle. With the box at rest the viewer does not schedule frames.
export function mountKovboxView(host, options = {}) {
  const name = kovboxModelName(options.code);
  return name ? mountModelView(host, name, BASE, options) : null;
}

export function mountBetaTokenView(host, reduceMotion) {
  return mountModelView(host, "beta-token", BASE, {
    pose: TOKEN_POSE, interactive: true, reduceMotion, freeRotation: true, returnToPose: true,
  });
}

const gifts = new URL("../media/sweet-gifts/", import.meta.url);

export function mountSweetGiftView(host, { code, fragment = false, reduceMotion = false }) {
  if (!GIFT_VARIANTS.includes(code)) return null;
  return mountModelView(host, fragment ? "fragment-" + code : code, gifts, {
    pose: GIFT_POSE,
    interactive: true, reduceMotion, freeRotation: true, returnToPose: true,
  });
}

export function kovboxItemFrameInputs() {
  const entries = [{ key: "beta-token", name: "beta-token", directory: BASE, pose: TOKEN_POSE }];
  for (const variant of GIFT_VARIANTS) {
    entries.push(
      { key: "gift-" + variant, name: variant, directory: gifts, pose: GIFT_POSE },
      { key: "fragment-" + variant, name: "fragment-" + variant, directory: gifts, pose: GIFT_POSE },
    );
  }
  return entries;
}

export async function renderKovboxItemFrames(accept, wanted) {
  const size = 320;
  const source = document.createElement("canvas");
  const gl = source.getContext("webgl", { alpha: true, antialias: true, premultipliedAlpha: true });
  if (!gl) return;
  try {
    const entries = kovboxItemFrameInputs();
    const frames = wanted ? entries.filter(({ key }) => wanted.has(key)) : entries;
    await Promise.allSettled(frames.map(async ({ key, name, directory, pose }) => {
      const mesh = await loadMesh(name, directory).ready;
      const renderer = new KovboxRenderer(gl, mesh);
      try {
        renderer.draw(size, size, modelState(pose, true), .016);
        const canvas = document.createElement("canvas");
        canvas.width = canvas.height = size;
        canvas.getContext("2d").drawImage(source, 0, 0, size, size);
        accept({ key, canvas });
      } finally {
        renderer.dispose();
      }
    }));
  } finally {
    gl.getExtension("WEBGL_lose_context")?.loseContext();
  }
}

export function mountSweetGiftOpening(host, code, options) {
  return mountModelView(host, code, gifts, {
    freeRotation: true,
    pose: options.pose || {yaw:-.54,pitch:.26},
    reduceMotion: options.reduceMotion,
  });
}

const ASSEMBLY_JOIN = 0.58;

export function mountSweetGiftAssembly(host, code, assembly) {
  return mountModelView(host, code, gifts, {
    pose: { yaw: -.54, pitch: .26 },
    interactive: true,
    freeRotation: true,
    returnToPose: true,
    assembly,
  });
}

function updateAssembly(state, meshRadius, progress) {
  const turn = Math.max(0, (progress - ASSEMBLY_JOIN) / (1 - ASSEMBLY_JOIN));
  const hop = Math.sin(turn * Math.PI) ** 1.65;
  const join = Math.min(1, progress / ASSEMBLY_JOIN);
  state.yaw = -.54 - .36 * (1 - join) + TAU * ease(turn);
  state.pitch = .26 + .14 * (1 - join) + .17 * hop * Math.cos(TAU * turn);
  state.roll = -.12 * Math.sin(TAU * turn) * hop;
  state.lift = meshRadius * .25 * hop;
  state.scale = .64 + .36 * ease(join) + .035 * hop;
  state.light = .24 + .62 * hop;
  for (let index = 0; index < state.pieceOffsets.length; index++) {
    const delay = (index % 5) * .032;
    const spread = 1 - ease(Math.max(0, Math.min(1, (join - delay) / (.91 - delay))));
    const angle = TAU * index / 10 - .3 + (1 - spread) * .34;
    const offset = state.pieceOffsets[index];
    offset[0] = meshRadius * .76 * spread * Math.cos(angle);
    offset[1] = meshRadius * .80 * spread * Math.sin(angle);
    offset[2] = meshRadius * .36 * spread * Math.sin(angle * 2.5);
  }
}

function mountModelView(host, name, directory, {
  pose, interactive = false, reduceMotion = false, freeRotation = false, assembly = null, returnToPose = false,
} = {}) {
  const motion = !reduceMotion && !matchMedia("(prefers-reduced-motion: reduce)").matches;
  host.dataset.model = name;
  const poster = host.querySelector("img");
  const previousImage = poster?.getAttribute("src");
  if (poster) {
    poster.addEventListener("error", () => {
      if (previousImage) poster.src = previousImage;
    }, { once: true });
    poster.src = new URL(name + (directory === BASE ? "-still.webp" : ".webp"), directory).href;
    poster.draggable = false;
  }
  const canvas = document.createElement("canvas");
  canvas.setAttribute("aria-hidden", "true");
  canvas.className = "live-item-canvas";
  host.append(canvas);
  const contextOptions = {
    alpha: true, antialias: true, premultipliedAlpha: true, powerPreference: "default",
  };
  let gl;
  try {
    gl = canvas.getContext("webgl", contextOptions) || canvas.getContext("experimental-webgl", contextOptions);
  } catch (error) {
    console.warn("WebGL недоступен", error);
  }
  if (!gl) {
    canvas.remove();
    assembly?.onFallback();
    return null;
  }

  const listeners = new AbortController();
  const { signal } = listeners;
  const original = {...DEFAULT_POSE, ...pose};
  const state = modelState(pose, interactive);
  const velocity = { yaw: 0, pitch: 0, shift: 0, lift: 0 };
  let renderer, mesh, frame, animation, lastFrame, drag, target;
  let width = host.clientWidth;
  let height = host.clientHeight;
  let live = false;
  let assemblyStarted = false;
  const resize = new ResizeObserver(([entry]) => {
    width = entry.contentRect.width;
    height = entry.contentRect.height;
    wake();
  });
  const surface = host.closest(".modal-overlay, .lootbox-chest-overlay") || host;
  const disconnect = new MutationObserver(() => {
    if (!host.isConnected) dispose();
  });
  disconnect.observe(surface.parentNode || host, { childList: true, subtree: true });

  function wake() {
    if (renderer && !frame && !signal.aborted) frame = requestAnimationFrame(draw);
  }

  function draw(now) {
    frame = 0;
    if (!host.isConnected) return dispose();
    if (!width || !height) return;
    const delta = (now - (lastFrame || now)) / 1000;
    if (target && !springStep(state, target, velocity, Math.min(delta || .016, .05))) target = null;
    if (animation) {
      const progress = Math.min(1, Math.max(0, (now - animation.start) / animation.duration));
      animation.update(progress);
      if (progress === 1) animation = null;
    }
    renderer.draw(width, height, state, delta);
    lastFrame = now;
    if (!live) {
      live = true;
      host.classList.add("is-live");
      if (interactive && !assembly) host.tabIndex = 0;
      if (assembly && !assemblyStarted) startAssembly();
    }
    if (animation || target) wake();
  }

  function animate(duration, update) {
    target = null;
    animation = { start: performance.now(), duration, update };
    wake();
  }

  function startAssembly() {
    assemblyStarted = true;
    assembly.onStart();
    let joined = false;
    animate(2410, (progress) => {
      updateAssembly(state, mesh.radius, progress);
      if (progress >= ASSEMBLY_JOIN && !joined) {
        joined = true;
        assembly.onJoin();
      }
      if (progress === 1) {
        host.tabIndex = 0;
        assembly.onDone();
      }
    });
  }

  function returnToOriginalPose() {
    const defaultPose = returnToPose ? original : DEFAULT_POSE;
    const rest = {
      ...defaultPose,
      yaw: nearestTurn(defaultPose.yaw, state.yaw),
      pitch: nearestTurn(defaultPose.pitch, state.pitch),
    };
    if (motion) target = rest;
    else Object.assign(state, rest);
    wake();
  }

  function drift(yaw, pitch, duration) {
    const fromYaw = state.yaw;
    const fromPitch = state.pitch;
    animate(duration, (t) => {
      const eased = 1 - (1 - t) ** 3;
      state.yaw = fromYaw + yaw * eased;
      state.pitch = fromPitch + pitch * eased;
      if (returnToPose && t === 1) returnToOriginalPose();
    });
  }

  function dispose() {
    if (signal.aborted) return;
    listeners.abort();
    cancelAnimationFrame(frame);
    resize.disconnect();
    disconnect.disconnect();
    renderer?.dispose();
    gl.getExtension("WEBGL_lose_context")?.loseContext();
  }

  function initialise() {
    if (!mesh || signal.aborted || gl.isContextLost()) return;
    try {
      renderer = new KovboxRenderer(gl, mesh, INNER_LIGHT[name] || [0,0,0], {
        rainbow: name === "rainbow",
        panelCenterY: name === "festive" ? -.165 : 0,
      });
      if (width && height && !frame) draw(performance.now());
      else wake();
    } catch (error) {
      console.warn("Не удалось показать модель", error);
      dispose();
      assembly?.onFallback();
    }
  }
  canvas.addEventListener("webglcontextlost", (event) => {
    event.preventDefault();
    cancelAnimationFrame(frame);
    frame = 0;
    live = false;
    renderer = null;
    host.classList.remove("is-live");
    host.removeAttribute("tabindex");
    if (assembly) {
      dispose();
      assembly.onFallback();
    }
  }, { signal });
  canvas.addEventListener("webglcontextrestored", initialise, { signal });
  resize.observe(host);

  if (interactive) {
    host.addEventListener("pointerdown", (event) => {
      if (!live || (assembly && animation) || !event.isPrimary || event.button !== 0) return;
      animation = null;
      target = null;
      for (const axis of DRAG_AXES) velocity[axis] = 0;
      drag = { id: event.pointerId, x: event.clientX, y: event.clientY, yaw: state.yaw, pitch: state.pitch };
      host.setPointerCapture(event.pointerId);
      host.classList.add("is-dragging");
    }, { signal });

    host.addEventListener("pointermove", (event) => {
      if (drag?.id !== event.pointerId) return;
      const size = Math.max(135, Math.min(width, height));
      const x = (event.clientX - drag.x) / size;
      const y = (event.clientY - drag.y) / size;
      const next = freeRotation ? {
        yaw: drag.yaw + x * 4.9,
        pitch: Math.max(-.82, Math.min(.95, drag.pitch + y * 1.65)),
        shift: 0,
        lift: 0,
      } : {
        yaw: drag.yaw + 2.48 * Math.tanh(x * .96),
        pitch: drag.pitch + 1.65 * Math.tanh(y * 1.34),
        shift: .19 * Math.tanh(x),
        lift: -.17 * Math.tanh(y),
      };
      if (motion) target = next;
      else Object.assign(state, next);
      wake();
    }, { signal });

    function endDrag(event) {
      if (drag?.id !== event.pointerId) return;
      drag = null;
      host.classList.remove("is-dragging");
      if (!freeRotation || returnToPose) returnToOriginalPose();
    }
    for (const type of ["pointerup", "pointercancel", "lostpointercapture"]) {
      host.addEventListener(type, endDrag, { signal });
    }
    host.addEventListener("keydown", (event) => {
      const directions = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] };
      const direction = directions[event.key];
      if (!live || (assembly && animation) || !direction) return;
      event.preventDefault();
      drift(direction[0] * .33, direction[1] * .33, motion ? 190 : 1);
    }, { signal });
  }

  function setMesh(loaded) {
    if (!host.isConnected || signal.aborted) return;
    mesh = loaded;
    if (assembly) {
      if (mesh.batches.length !== 10) {
        dispose();
        assembly.onFallback();
        return;
      }
      state.pieceOffsets = Array.from({length: 10}, () => new Float32Array(3));
      updateAssembly(state, mesh.radius, assemblyStarted ? 1 : 0);
    }
    initialise();
    if (interactive && !freeRotation && motion && !drag) {
      state.yaw -= .22;
      state.pitch += .06;
      target = DEFAULT_POSE;
    }
  }
  const entry = loadMesh(name, directory);
  if (entry.mesh) setMesh(entry.mesh);
  else entry.ready.then(setMesh).catch((error) => {
    if (signal.aborted) return;
    console.warn("Не удалось загрузить модель", error);
    dispose();
    assembly?.onFallback();
  });

  return {
    pose: () => ({ yaw: state.yaw % TAU, pitch: state.pitch % TAU }),
    dispose,
    openGift(duration) {
      if (!motion || signal.aborted) {
        state.lidAngle = -1.60;
        state.scale = .64;
        state.lift = -.28;
        wake();
        return;
      }
      const yaw = state.yaw;
      const pitch = state.pitch;
      animate(duration, (t) => {
        const wind = t < .26 ? Math.sin(Math.PI * t / .26) : 0;
        const opening = ease(Math.max(0, (t - .16) / .84));
        state.lidAngle = -1.60 * opening;
        state.yaw = yaw + .27 * opening;
        state.pitch = pitch - .20 * opening;
        state.scale = 1 - .36 * opening - .038 * wind;
        state.lift = -.30 * opening - .051 * wind;
        state.light = .22 + .44 * Math.sin(Math.PI * opening);
      });
    },
    spin(duration, kind) {
      if (!motion || signal.aborted) return wait(duration);
      const opening = kind !== "charge";
      const legendary = kind === "legendary";
      const startYaw = state.yaw;
      const startPitch = state.pitch;
      animate(duration, (t) => {
        if (legendary) {
          const progress = t ** 2.62;
          const wakeup = Math.sin(Math.PI * Math.min(t * 5, 1));
          const rise = Math.sin(t * Math.PI);
          const orbit = progress * TAU * 8.1;
          state.yaw = startYaw + orbit - wakeup * .26;
          state.pitch = startPitch + (.13 + .25 * rise) * Math.sin(orbit * .40) - wakeup * .17;
          state.roll = Math.sin(orbit * .52) * (.05 + .19 * rise);
          state.lift = rise * .35 + t * .16 - wakeup * .19;
          state.scale = 1 + .056 * rise + .053 * ease(t);
          state.light = .44 * progress + 1.24 * ease(Math.max(0, (t - .60) / .40));
          state.whiteout = ease(Math.max(0, (t - .63) / .37)) * .985;
          return;
        }
        const windup = t < .19 ? Math.sin(Math.PI * t / .19) : 0;
        const rise = Math.sin(Math.PI * t);
        const swing = Math.sin(t * TAU) * rise;
        const turn = opening ? TAU * 1.08 * ease(t) : 1.28 * rise * rise;
        state.yaw = startYaw + turn - windup * (opening ? .30 : .19);
        state.pitch = startPitch - windup * .18 + swing * (opening ? .36 : .20);
        state.roll = swing * (opening ? -.26 : -.12);
        state.lift = rise * (opening ? .23 : .10) - windup * .24;
        state.scale = 1 + rise * (opening ? .058 : .023) - windup * .035;
        state.light = opening ? ease(t) * 1.35 : rise * .33;
      });
      return wait(duration);
    },
  };
}
