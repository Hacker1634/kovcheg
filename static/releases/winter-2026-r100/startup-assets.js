import { ART, MEDIA } from "./startup-manifest.js";
import { itemArtKey } from "./games/item-catalog.js";

const trackSources = new Map();
const audioBytes = new Map();
const staticBytes = new Map();
const warmed = new Map();
const assetDirectory = new Map();
const readyOnDisk = new Set();
const AUDIO = /\.(?:wav|mp3|ogg|m4a)$/i;
const IMAGE = /\.(?:png|svg|webp|jpe?g|gif|avif)$/i;
const RECORDINGS = new Set(["media/new-year.mp3", "media/arena/winter-breakbeat.mp3",
  "media/courier/christmas-rally.mp3", "media/casino/lounge.mp3"]);
const REQUEST_TIMEOUT = 22000;

function cached(map, key, load) {
  if (!map.has(key)) {
    const promise = load();
    map.set(key, promise);
    promise.catch(() => map.delete(key));
  }
  return map.get(key);
}

async function read(url, parse) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), REQUEST_TIMEOUT);
  try {
    const response = await fetch(url, {cache: "force-cache", signal: controller.signal});
    if (!response.ok) throw new Error("Asset unavailable");
    return await parse(response);
  } finally {
    clearTimeout(timer);
  }
}

export async function startAssetCache() {
  if (window.kovAssetCacheReady) return window.kovAssetCacheReady;
  if (!navigator.serviceWorker || !globalThis.caches) return false;
  const release = new URL(".", import.meta.url).pathname.split("/").filter(Boolean).pop();
  const worker = new URL("/asset-worker.js", location.origin);
  worker.searchParams.set("release", release);
  const usingRelease = () => navigator.serviceWorker.controller?.scriptURL === worker.href;
  try {
    const activated = new Promise((resolve) => {
      if (usingRelease()) return resolve(true);
      const change = () => { if (usingRelease()) finish(true); };
      const timeout = setTimeout(() => finish(false), 1900);
      const finish = (ready) => {
        clearTimeout(timeout);
        navigator.serviceWorker.removeEventListener("controllerchange", change);
        resolve(ready);
      };
      navigator.serviceWorker.addEventListener("controllerchange", change);
      void navigator.serviceWorker.register(worker.href, { scope: "/" })
        .then(change, () => finish(false));
      change();
    });
    return await activated;
  } catch (_) {
    return false;
  }
}

export function readAssetVersions() {
  const url = new URL("./asset-versions.json", import.meta.url).href;
  return cached(assetDirectory, url, () => read(url, (response) => response.json()));
}

async function cachedAssetURLs(items) {
  const urls = items.map(path => new URL(path, import.meta.url).href)
    .filter(url => !readyOnDisk.has(url));
  if (!urls.length || !(await startAssetCache()) || !navigator.serviceWorker.controller) return;
  const found = await new Promise(resolve => {
    const channel = new MessageChannel();
    const finish = (result) => {
      clearTimeout(timer);
      channel.port1.close();
      resolve(result);
    };
    const timer = setTimeout(() => finish([]), 1400);
    channel.port1.onmessage = ({ data }) => finish(Array.isArray(data) ? data : []);
    try {
      navigator.serviceWorker.controller.postMessage(
        { type: "kovcheg-cache-check", urls }, [channel.port2]
      );
    } catch (_) {
      finish([]);
    }
  });
  for (const url of found) readyOnDisk.add(url);
}

export function readStaticBytes(path) {
  const url = new URL(path, location.href).href;
  return cached(staticBytes, url, () => read(url, (response) => response.arrayBuffer()));
}

export function readAudioBytes(path) {
  const url = new URL(path, location.href).href;
  const bytes = cached(audioBytes, url, () => read(url, (response) => response.arrayBuffer()));
  // Web Audio may detach the input buffer as part of decoding.
  return bytes.then((data) => data.slice(0));
}

export function musicSource(path) {
  const url = new URL(path, location.href).href;
  return trackSources.get(url) || url;
}

function prepareOne(path) {
  const url = new URL(path, import.meta.url).href;
  if (RECORDINGS.has(path)) {
    return cached(warmed, url, async () => {
      const song = await read(url, (response) => response.blob());
      trackSources.set(url, URL.createObjectURL(song));
    });
  }
  if (AUDIO.test(url)) return cached(warmed, url, () => read(url, response => response.arrayBuffer()).then(() => {}));
  const pathname = new URL(url).pathname;
  if (/\.(?:bin(?:\.gz)?|json)$/i.test(pathname) || /\/(?:media\/products\/|img\/items\/catalog\/peanut_)/.test(pathname)) {
    return readStaticBytes(url);
  }
  return cached(warmed, url, () => read(url, (response) => response.blob()).then(() => {}));
}

async function prepareBatch(items, report) {
  await cachedAssetURLs(items);
  const missing = items.filter(path => !readyOnDisk.has(new URL(path, import.meta.url).href));
  let next = 0;
  let done = items.length - missing.length;
  const failed = [];
  if (done || !items.length) report?.(done, items.length);
  const run = async () => {
    while (next < missing.length) {
      const path = missing[next++];
      try {
        await prepareOne(path);
        readyOnDisk.add(new URL(path, import.meta.url).href);
      } catch (_) {
        failed.push(path);
      }
      report?.(++done, items.length);
    }
  };
  await Promise.all(Array.from({length: Math.min(10, missing.length)}, run));
  return failed;
}

export async function prepareBundledAssets({admin, progress}) {
  const manifestURL = new URL("./preload.json", import.meta.url);
  const extra = await read(manifestURL, response => response.json()).catch(() => []);
  const fallback = MEDIA.filter(path => !/^media\/(?:arcade|arena|casino|courier|kovzone)\//.test(path));
  const sources = [...new Set([...(extra.length ? extra : fallback), ...ART])];
  const files = new Set(sources);
  const supported = typeof DecompressionStream === "function"
    ? sources.filter(path => !path.endsWith(".bin") || !files.has(path + ".gz"))
    : sources.map(path => path.replace(/\.bin\.gz$/, ".bin"));
  const items = [...new Set(supported)];
  if (admin) {
    items.push(...["banners","battlepass","items","legal","lootboxes","market",
      "news","quizzes","shop","tasks","users","wheel"].map((name) => "/static/img/admin/" + name + ".png"));
  }
  // Start tracks early since they account for most transferred bytes.
  items.sort((a, b) => Number(RECORDINGS.has(b)) - Number(RECORDINGS.has(a)));
  const missing = await prepareBatch(items, progress);
  return missing;
}

export function prepareContentImages(root, snapshots, report) {
  const paths = new Set();
  const remember = (source) => {
    try {
      const url = new URL(source, location.href);
      if (!itemArtKey({icon:url.pathname}) && url.origin === location.origin &&
          url.pathname.startsWith("/static/") && IMAGE.test(url.pathname)
          && !warmed.has(url.href)) paths.add(url.href);
    } catch (_) {}
  };
  const scan = (value) => {
    if (typeof value === "string") {
      if (value.startsWith("/static/") || value.startsWith(location.origin + "/static/")) remember(value);
    } else if (Array.isArray(value)) value.forEach(scan);
    else if (value && typeof value === "object") {
      const rendered = itemArtKey(value);
      for (const [field, child] of Object.entries(value)) {
        if (!rendered || (field !== "image_url" && field !== "icon")) scan(child);
      }
    }
  };
  root?.querySelectorAll("img[src],video[poster]").forEach((image) => remember(image.src || image.poster));
  snapshots.forEach(scan);
  return prepareBatch([...paths], report);
}
