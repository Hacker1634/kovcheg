"""Install the public web export of Pacific in the Mini App. No native packages or private portraits."""
import argparse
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
    downloads = {k:v for k,v in sizes.items() if k.endswith(('.pck', '.wasm'))}
    (TARGET / 'build.json').write_text(json.dumps(downloads, indent=2)+'\n', encoding='utf-8')
    credits = (args.stage / 'game' / 'CREDITS.md').read_text(encoding='utf-8')
    notices = (out / 'notices.txt').read_text(encoding='utf-8')
    (TARGET / 'credits.txt').write_text(credits.rstrip()+'\n\n'+notices, encoding='utf-8')
    print(f"Pacific ready, {sum(downloads.values()) / 1024**2:.1f} MiB before transport compression.")

if __name__ == '__main__':
    main()
