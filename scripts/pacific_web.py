"""Install the public web export of Pacific in the Mini App. No native packages or private portraits."""
import argparse
import gzip
import hashlib
import json
import shutil
from pathlib import Path

TARGET = Path(__file__).resolve().parents[1] / 'static' / 'pacific'

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', type=Path, help='Directory produced by Pacific source/web_export.py')
    args = parser.parse_args()
    out = args.stage / 'out'
    if any((args.stage / 'game' / 'art').glob('district*')):
        raise SystemExit('Use the public Scout-only export.')
    files = ['bayview.js', 'bayview.wasm', 'bayview.pck',
             'bayview.audio.worklet.js', 'bayview.audio.position.worklet.js']
    sizes = {name:(out / name).stat().st_size for name in files}
    if not all(0 < n < 100 * 1024**2 for n in sizes.values()):
        raise SystemExit('Invalid or oversized asset. Check the export.')
    for name in files:
        shutil.copyfile(out / name, TARGET / name)
    # Keep the original URL for embedded browsers without streaming gzip.
    # Limit the override to the generated game's own network loader.
    wasm=(TARGET/'bayview.wasm').read_bytes()
    version=hashlib.sha256(wasm).hexdigest()[:16]
    compressed=gzip.compress(wasm,compresslevel=7,mtime=0)
    (TARGET/'bayview.wasm.gz').write_bytes(compressed)
    loader=TARGET/'bayview.js'
    js=loader.read_text(encoding="utf-8")
    fetch="return fetch(file).then(function (response) {"
    if js.count(fetch)!=1:
        raise SystemExit("Unrecognised Godot preloader. Check the WASM loading hook.")
    hook=f"return (window.bayviewFetch ? window.bayviewFetch(file, '{version}') : fetch(file)).then(function (response) {{"
    loader.write_bytes(js.replace(fetch,hook).encode("utf-8"))
    print(f"WASM transfer {len(wasm)} -> {len(compressed)} bytes")
    downloads = {k:v for k,v in sizes.items() if k.endswith(('.pck', '.wasm'))}
    (TARGET / 'build.json').write_text(json.dumps(downloads, indent=2)+'\n', encoding='utf-8')
    credits = (args.stage / 'game' / 'CREDITS.md').read_text(encoding='utf-8')
    notices = (out / 'notices.txt').read_text(encoding='utf-8')
    (TARGET / 'credits.txt').write_text(credits.rstrip()+'\n\n'+notices, encoding='utf-8')
    print(f"Pacific ready, {sum(downloads.values()) / 1024**2:.1f} MiB before transport compression.")

if __name__ == '__main__':
    main()
