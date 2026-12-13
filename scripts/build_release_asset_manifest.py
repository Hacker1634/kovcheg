"""List the local bundles and artwork required before the entry screen closes."""
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import quote, unquote

release = Path(sys.argv[1])
static = Path(sys.argv[2])
suffixes = {".js", ".css", ".json", ".png", ".jpg", ".jpeg", ".svg", ".webp", ".avif", ".gif",
            ".wav", ".ogg", ".mp3", ".m4a", ".woff", ".woff2", ".glb", ".hdr"}
release_url = "/static/releases/" + release.name + "/"
generated = {"preload.json", "asset-versions.json"}
references = re.compile(r"""(/static/[^\s"'<>\x60{}()]+\.(?:png|jpg|jpeg|webp|svg|gif|avif|wav|mp3|ogg|m4a|css|woff2?)(?:\?[^\s"'<>\x60{}()]+)?)""", re.I)
paths = set()
for file in release.rglob("*"):
    if not file.is_file():
        continue
    relative = file.relative_to(release).as_posix()
    if file.suffix.lower() in suffixes or relative.endswith(".bin.gz"):
        if relative not in generated:
            paths.add(relative)
    if file.suffix in {".js", ".css", ".html"}:
        for source in references.findall(file.read_text(encoding="utf-8")):
            bare = source.split("?", 1)[0]
            if bare.startswith(release_url):
                source = source.removeprefix(release_url)
                local = release / bare.removeprefix(release_url)
            else:
                local = static / bare.removeprefix("/static/")
            if local.is_file():
                paths.add(source)
mesh_index = release / "media" / "custom" / "models.json"
if mesh_index.is_file() and b'"wardrobe_' in mesh_index.read_bytes():
    paths.update("/static/" + file.relative_to(static).as_posix()
                 for file in (static / "img" / "wardrobe").glob("*.webp"))
for file in (static / "img").rglob("*"):
    if file.is_file() and file.suffix.lower() in suffixes:
        paths.add("/static/" + file.relative_to(static).as_posix())
if (release / "pages" / "gift-opening.js").is_file():
    retired = {"box_fragment.svg", "failure_fragment.png", "lootbox_consolation.png",
               "lootbox_consolation_open.png"}
    paths = {path for path in paths if Path(path.split("?", 1)[0]).name not in retired}
# Keep fingerprints for lazy-loaded games as well as assets used on entry.
preload = paths
if "--defer-arcade" in sys.argv[3:]:
    game_media = re.compile(r"(?:^|/)media/(?:arcade|arena|casino|courier|kovzone)/")
    game_modules = re.compile(r"^games/(?:arcade-reward-feedback|arena-|casino|courier-|ice-|kovzone[-.]|pacific\.js$|polar-express|runner-|snow-arena|snow-courier|thin-ice|train-)")
    game_css = {"casino.css", "casino-fx.css", "courier.css", "snow-arena.css", "thin-ice.css", "polar-express.css", "kovzone.css"}
    game_covers = re.compile(r"(?:^|/)media/arcade/[^/]+\.webp$")
    shared = {"games/kovzone-renderer/three.module.min.js", "games/kovzone-renderer/three.core.min.js", "games/game-audio.js"}
    def initial_asset(path: str) -> bool:
        bare = path.split("?", 1)[0].removeprefix(release_url)
        if bare in shared or game_covers.search(bare):
            return True
        return not (game_media.search(bare) or game_modules.match(bare)
                    or bare.rsplit("/", 1)[-1] in game_css)
    preload = {path for path in paths if initial_asset(path)}
    retired_entry_images = {
        "/static/img/ui/villager_assistant.svg", "media/wheel-original.png",
        *("/static/img/items/lootbox_" + tier + ".png" for tier in ("common", "rare", "epic", "seasonal")),
    }
    preload = {path for path in preload if path.split("?", 1)[0] not in retired_entry_images}
if (release / "games" / "item-art.js").is_file():
    replaced_posters = re.compile(
        r"(?:^|/)media/sweet-gifts/(?:fragment-)?(?:classic|chocolate|snacks|large)\.webp$"
        r"|(?:^|/)(?:beta-token|beta-token-still)\.webp$"
    )
    preload = {path for path in preload if path.startswith("media/item-frames/") or not replaced_posters.search(path.split("?", 1)[0])}
(release / "preload.json").write_bytes((json.dumps(sorted(preload), separators=(",", ":")) + "\n").encode("utf-8"))
versions = {}
hashes = {}
raw_models = {url.removesuffix(".gz") for url in paths if url.endswith(".bin.gz")}
shared = {
    "/static/" + file.relative_to(static).as_posix()
    for root in ("uploads", "audio")
    for file in (static / root).rglob("*")
    if file.is_file() and file.suffix.lower() in suffixes
}
for url in sorted(paths | raw_models | shared | {"preload.json"}):
    path, query, version = url.partition("?")
    source = unquote(path)
    file = (static / source.removeprefix("/static/")) if source.startswith("/static/") else (release / source)
    if not file.is_file():
        continue
    if file not in hashes:
        hashes[file] = hashlib.sha256(file.read_bytes()).hexdigest()
    versions[quote(source, safe="/") + query + version] = hashes[file]
(release / "asset-versions.json").write_bytes((json.dumps(versions, separators=(",", ":")) + "\n").encode("utf-8"))
print(f"{len(paths)} bundled and static assets")
