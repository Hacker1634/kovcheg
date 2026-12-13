const release = new URL(self.location.href).searchParams.get("release");
const versionedPath = /^\/static\/releases\/(winter-2026-r\d+)\/(.+)$/;
const versionNumber = (name) => Number(name?.match(/^winter-2026-r(\d+)$/)?.[1]);
const prefix = "kovcheg-static-assets:";
const cacheName = prefix + release;
const contentCache = "kovcheg-content-assets:v1";
const staticFile = /\.(?:js|css|json|svg|webp|png|jpe?g|gif|avif|bin|gz|m4a|mp3|wav|ogg|woff2?)$/i;
const pending = new Map();
const directories = new Map();
let older;

self.addEventListener("install", (event) => event.waitUntil(self.skipWaiting()));
self.addEventListener("activate", (event) => event.waitUntil(self.clients.claim()));

function assetDirectory(name) {
  if (!(versionNumber(name) >= 44)) return Promise.resolve(null);
  if (!directories.has(name)) {
    const pending = (async () => {
      const url = "/static/releases/" + name + "/asset-versions.json";
      const cache = await caches.open(prefix + name);
      const stored = await cache.match(url);
      if (stored) return stored.json();
      const response = await fetch(url, {cache:"force-cache"});
      if (!response.ok) return null;
      const directory = await response.clone().json();
      await cache.put(url, response).catch(() => {});
      return directory;
    })().catch(() => null);
    directories.set(name, pending);
    pending.then((files) => { if (!files) directories.delete(name); });
  }
  return directories.get(name);
}

function olderCaches() {
  if (!older) {
    older = caches.keys().then((keys) => keys
      .filter((key) => key.startsWith(prefix + "winter-2026-r"))
      .sort((a, b) => versionNumber(b.slice(prefix.length)) - versionNumber(a.slice(prefix.length)))
      .slice(0, 3)
      .map((name) => ({ name, release: name.slice(prefix.length) })));
  }
  return older;
}

async function fingerprint(url) {
  const match = url.pathname.match(versionedPath);
  const name = match?.[1] || release;
  const part = match?.[2] || url.pathname;
  const files = await assetDirectory(name);
  if (!files) return null;
  const hash = files[part + url.search] || files[part];
  if (!hash) return null;
  const extension = part.slice(part.lastIndexOf("."));
  return { key: self.location.origin + "/__kov_asset__/" + hash + extension,
    hash, part, release: name, immutable: Boolean(match) };
}

// Cache the bytes without the old response URL. Relative imports and CSS
// references must resolve against the requesting release, even on a cache hit.
function reusable(response) {
  const headers = new Headers(response.headers);
  headers.delete("content-encoding");
  headers.delete("content-length");
  return new Response(response.body, { status: response.status, statusText: response.statusText, headers });
}

async function matchesHash(response, expected) {
  if (!response?.ok || response.status !== 200) return false;
  const digest = await crypto.subtle.digest("SHA-256", await response.clone().arrayBuffer());
  const actual = Array.from(new Uint8Array(digest), (n) => n.toString(16).padStart(2, "0")).join("");
  return actual === expected;
}

async function findLegacy(request, asset) {
  const sameRelease = { name: prefix + asset.release, release: asset.release };
  const previousCaches = (await olderCaches()).filter((entry) => entry.release !== asset.release).slice(0, 2);
  for (const previous of [sameRelease, ...previousCaches]) {
    const url = new URL(request.url);
    if (!asset.part.startsWith("/")) {
      url.pathname = "/static/releases/" + previous.release + "/" + asset.part;
    }
    const saved = await caches.match(url.href, { cacheName: previous.name })
      || await caches.match(url.href, { cacheName: previous.name, ignoreSearch: true });
    if (await matchesHash(saved, asset.hash)) return reusable(saved);
  }
  return null;
}

function deduplicate(key, load) {
  if (!pending.has(key)) {
    const task = load();
    pending.set(key, task);
    task.finally(() => pending.delete(key)).catch(() => {});
  }
  return pending.get(key).then((response) => response?.clone());
}

async function loadResource(request, allowNetwork = true) {
  const url = new URL(request.url);
  if (url.pathname.endsWith("/asset-versions.json")) {
    const name = url.pathname.match(versionedPath)?.[1];
    if (name && await assetDirectory(name)) {
      const cached = await caches.match(url.pathname, {cacheName:prefix + name});
      if (cached) return cached;
    }
  }
  const asset = await fingerprint(url);
  if (asset) {
    const cache = await caches.open(contentCache);
    const saved = await cache.match(asset.key);
    if (saved) return saved;

    const immutable = asset.immutable;
    const requestKey = immutable ? asset.key : url.href;
    return deduplicate(requestKey + (allowNetwork ? "" : ":cached"), async () => {
      const old = await findLegacy(request, asset);
      if (old) {
        await cache.put(asset.key, old.clone()).catch(() => {});
        return old;
      }
      if (!allowNetwork) return null;
      let response = await fetch(request, { cache: "force-cache" });
      let expected = immutable || await matchesHash(response, asset.hash);
      if (!immutable && response.ok && !expected) {
        response = await fetch(request, { cache: "reload" });
        expected = await matchesHash(response, asset.hash);
      }
      if (response.status === 200 && expected) {
        await cache.put(asset.key, reusable(response.clone())).catch(() => {});
      }
      return reusable(response);
    });
  }

  // Support unlisted uploads and pages from older releases still open in a tab.
  const requestedRelease = url.pathname.match(/^\/static\/releases\/([^/]+)\//)?.[1];
  const cache = await caches.open(requestedRelease ? prefix + requestedRelease : cacheName);
  const saved = await cache.match(request);
  if (saved || !allowNetwork) return saved;
  return deduplicate(url.href, async () => {
    const response = await fetch(request, { cache: requestedRelease === release ? "force-cache" : "reload" });
    if (response.ok && response.type === "basic") await cache.put(request, response.clone()).catch(() => {});
    return response;
  });
}

async function partial(request) {
  const match = request.headers.get("Range").match(/^bytes=(\d+)-(\d*)$/);
  if (!match) return fetch(request);
  // Fill the complete versioned track once, including when playback starts
  // before background preloading. Concurrent full/range requests share it.
  const fullRequest = new Request(request.url, { credentials: request.credentials });
  const bundledAudio = versionedPath.test(new URL(request.url).pathname) &&
    /\.(mp3|wav|m4a|ogg)$/i.test(new URL(request.url).pathname);
  const saved = await loadResource(fullRequest, bundledAudio);
  if (!saved || saved.status !== 200) return fetch(request);
  const bytes = await saved.arrayBuffer();
  const start = Number(match[1]);
  const end = match[2] ? Math.min(Number(match[2]), bytes.byteLength - 1) : bytes.byteLength - 1;
  if (start > end) return new Response(null, { status: 416, headers: { "Content-Range": `bytes */${bytes.byteLength}` } });
  return new Response(bytes.slice(start, end + 1), { status: 206, headers: {
    "Content-Type": saved.headers.get("Content-Type") || "application/octet-stream",
    "Content-Range": `bytes ${start}-${end}/${bytes.byteLength}`,
    "Content-Length": String(end - start + 1),
    "Accept-Ranges": "bytes",
  } });
}

self.addEventListener("message", (event) => {
  const port = event.ports[0];
  const urls = event.data?.urls;
  if (event.data?.type !== "kovcheg-cache-check" || !port || !Array.isArray(urls) || urls.length > 2000) return;
  event.waitUntil((async () => {
    const cache = await caches.open(contentCache);
    const saved = new Set((await cache.keys()).map((entry) => entry.url));
    const hits = await Promise.all(urls.map(async (value) => {
      if (typeof value !== "string") return null;
      const url = new URL(value, self.location.origin);
      if (url.origin !== self.location.origin || !url.pathname.startsWith("/static/")) return null;
      const asset = await fingerprint(url);
      return asset && saved.has(asset.key) ? url.href : null;
    }));
    port.postMessage(hits.filter(Boolean));
  })().catch(() => port.postMessage([])));
});

self.addEventListener("fetch", (event) => {
  const request = event.request;
  const url = new URL(request.url);
  if (request.method !== "GET" || url.origin !== self.location.origin ||
      !url.pathname.startsWith("/static/") || !staticFile.test(url.pathname)) return;
  // Pacific ships independently of the shell. Revalidate its loader and
  // build.json along with the WASM and PCK via the normal HTTP cache.
  if (url.pathname.startsWith("/static/pacific/")) return;
  const load = request.headers.has("Range") ? partial(request) : loadResource(request);
  event.respondWith(load.catch(() => fetch(request)));
});
