import { itemArtKey, PACK_MODELS } from "./item-catalog.js";
import { kovboxItemFrameInputs, renderKovboxItemFrames } from "./kovbox-view.js";
import { readAssetVersions } from "../startup-assets.js";

const frames = new Map();
const selector = "canvas[data-item-art]";
const frameCacheName = "kovcheg-item-frames:v1";
const releaseRoot = new URL("../", import.meta.url).pathname;
let preparing;

export function itemArtMarkup(item) {
  const key = itemArtKey(item);
  return key ? `<canvas class="item-art-canvas" data-item-art="${key}" aria-hidden="true"></canvas>` : "";
}

function paint(canvas) {
  const frame = frames.get(canvas.dataset.itemArt);
  if (!frame || canvas.dataset.painted) return;
  canvas.width = frame.width;
  canvas.height = frame.height;
  canvas.getContext("2d").drawImage(frame, 0, 0);
  canvas.dataset.painted = "true";
}

export function paintItemArt(root) {
  if (root.matches?.(selector)) paint(root);
  root.querySelectorAll?.(selector).forEach(paint);
}

function sourceHash(versions, path) {
  const url = new URL(path, location.origin);
  const local = url.pathname.startsWith(releaseRoot)
    ? url.pathname.slice(releaseRoot.length)
    : url.pathname;
  return versions[local + url.search] || versions[local] || null;
}

async function frameVersions() {
  const versions = await readAssetVersions().catch(() => ({}));
  const dependencies = (files) => files.map(file => versions["games/" + file]);
  const common = dependencies(["item-art.js", "render-budget.js"]);
  const boxes = [...common, ...dependencies(["kovbox-view.js", "projection.js"])];
  const packs = [...common, ...dependencies([
    "product-pack-view.js", "kovzone-renderer/three.module.min.js", "kovzone-renderer/three.core.min.js",
  ])];
  const inputs = [
    ...kovboxItemFrameInputs().map(({ key, name, directory, pose }) =>
      [key, [...boxes, sourceHash(versions, new URL(name + ".bin.gz", directory)), JSON.stringify(pose)]]),
    ...Object.entries(PACK_MODELS).map(([code, model]) =>
      ["pack-" + code, [...packs, sourceHash(versions, model.source), JSON.stringify({ ...model, source: undefined })]]),
  ];
  if (!globalThis.crypto?.subtle) return new Map();
  return new Map(await Promise.all(inputs.filter(([, hashes]) => hashes.every(Boolean)).map(async ([key, hashes]) => {
    const bytes = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(JSON.stringify(hashes)));
    return [key, Array.from(new Uint8Array(bytes), byte => byte.toString(16).padStart(2, "0")).join("")];
  })));
}

function frameCacheURL(key) {
  return new URL("/__kov_item_frame__/" + key, location.href);
}

async function restoreFrame(cache, key, fingerprint) {
  try {
    const response = await cache.match(frameCacheURL(key));
    if (response?.headers.get("X-Kovcheg-Frame") !== fingerprint) return null;
    return await createImageBitmap(await response.blob());
  } catch (_) {
    return null;
  }
}

function cacheFrame(cache, key, fingerprint, canvas) {
  canvas.toBlob(blob => {
    if (blob) void cache.put(frameCacheURL(key), new Response(blob, {
      headers: { "Content-Type": blob.type, "X-Kovcheg-Frame": fingerprint },
    })).catch(() => {});
  });
}

export function prepareItemArt() {
  if (preparing) return preparing;
  const observer = new MutationObserver(records => {
    for (const record of records) {
      for (const node of record.addedNodes) paintItemArt(node);
    }
  });
  observer.observe(document.body, { childList: true, subtree: true });

  preparing = (async () => {
    const accept = (key, render) => {
      frames.set(key, render);
      document.querySelectorAll(`${selector}[data-item-art="${key}"]`).forEach(paint);
    };

    let cache, fingerprints = new Map();
    if (globalThis.caches && typeof createImageBitmap === "function") {
      try {
        [cache, fingerprints] = await Promise.all([caches.open(frameCacheName), frameVersions()]);
        await Promise.all(Array.from(fingerprints, async ([key, fingerprint]) => {
          const restored = await restoreFrame(cache, key, fingerprint);
          if (restored) accept(key, restored);
        }));
      } catch (_) {}
    }

    const save = ({ key, canvas }) => {
      accept(key, canvas);
      const fingerprint = fingerprints.get(key);
      if (cache && fingerprint) cacheFrame(cache, key, fingerprint, canvas);
    };
    const boxes = new Set(kovboxItemFrameInputs().map(({ key }) => key).filter(key => !frames.has(key)));
    const packs = Object.fromEntries(Object.entries(PACK_MODELS).filter(([code]) => !frames.has("pack-" + code)));
    const tasks = [];
    if (boxes.size) tasks.push(renderKovboxItemFrames(save, boxes));
    if (Object.keys(packs).length) {
      tasks.push(import("./product-pack-view.js").then(({ renderPackageFrames }) => renderPackageFrames(packs, save)));
    }
    await Promise.allSettled(tasks);
  })();
  return preparing;
}
