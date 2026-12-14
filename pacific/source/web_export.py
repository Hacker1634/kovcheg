"""Make an isolated, single-thread Pacific Bayview web build with reduced texture memory."""
from pathlib import Path
import argparse
import fnmatch
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SKIP = ('district*', 'coast_runner*', 'spark.glb*', 'orbit.glb*', 'spark.wav*',
        'orbit.wav*', 'refill.wav*', 'tuft*', 'asphalt_02_normal.jpg*', 'asphalt_02_arm.jpg*')

def copy_game(src, dest):
    for path in sorted(src.rglob('*')):
        rel = path.relative_to(src)
        if '.godot' in rel.parts or not path.is_file() or path.name.endswith('.tmp'):
            continue
        if any(fnmatch.fnmatch(path.name, pattern) for pattern in SKIP):
            continue
        if rel.as_posix() in ['export_presets.cfg', 'project.godot', 'CREDITS.md']:
            continue
        target = dest / rel
        target.parent.mkdir(exist_ok=True, parents=True)
        if path.name.endswith(('.hdr.import', '.jpg.import', '.png.import')):
            text = path.read_text(encoding="utf-8")
            limit = 1024
            if 'player_rig_basecolor' in path.name or 'player_rig_normal' in path.name or path.name in ['asphalt_04_color.jpg.import','bark_brown_01_color.jpg.import','palm_tree_bark_color.jpg.import','pacific.hdr.import']:
                limit=2048
            elif '_arm' in path.name or 'metallic' in path.name:
                limit=512
            text = re.sub(r'process/size_limit=\d+', f'process/size_limit={limit}', text)
            if '.hdr.' not in path.name:
                text = re.sub(r'compress/mode=\d+', 'compress/mode=1', text)
                text = re.sub(r'compress/lossy_quality=[.0-9]+','compress/lossy_quality=0.88', text)
                text = re.sub(r'detect_3d/compress_to=\d+', 'detect_3d/compress_to=0', text)
            if not target.exists() or '[params]' not in target.read_text() or text.split('[params]')[-1]!=target.read_text().split('[params]')[-1]:
                target.write_text(text,encoding="utf-8")
        elif not target.exists() or path.stat().st_mtime_ns != target.stat().st_mtime_ns:
            shutil.copy2(path,target)
    credit=(src/'CREDITS.md').read_text(encoding="utf-8")
    credit=re.sub(r'^\*\*Берег .*$', 'The web edition features the original Scout outfit. The rivals wear additional headwear made in Blender.', credit,flags=re.M)
    (dest/'CREDITS.md').write_text(credit,encoding='utf-8')
    config=(src/'project.godot').read_text(encoding='utf-8').replace('"forward_plus"', '"gl_compatibility"').replace('"mobile"', '"gl_compatibility"').replace('"Forward Plus"', '"GL Compatibility"')
    config=re.sub(r'(?m)^anti_aliasing/quality/.*$', '',config)
    config=config.replace('textures/vram_compression/import_etc2_astc=true','textures/vram_compression/import_etc2_astc=false')
    config=config.replace('directional_shadow/size=4096','directional_shadow/size=2048')
    # The WebGL port is geometry and draw-call bound on this street.
    # Let the normal opaque pass populate depth in the same submission.
    config+='\ndriver/depth_prepass/enable=false\n'
    config+='\n[autoload]\nPacificSession="*res://web_session.gd"\n\n[input_devices]\npointing/emulate_mouse_from_touch=false\n'
    (dest/'project.godot').write_text(config,encoding='utf-8')

PRESET="""[preset.0]
name="Web"
platform="Web"
runnable=true
dedicated_server=false
custom_features=""
export_filter="all_resources"
include_filter="CREDITS.md,depth/*.json,depth/DATA.md"
exclude_filter="art/district*,art/coast_runner*,art/player.glb"
export_path="../out/bayview.html"
encryption_include_filters=""
encryption_exclude_filters=""
encrypt_pck=false
encrypt_directory=false
script_export_mode=2

[preset.0.options]
custom_template/debug=""
custom_template/release=""
variant/extensions_support=false
variant/thread_support=false
vram_texture_compression/for_desktop=false
vram_texture_compression/for_mobile=false
html/export_icon=false
html/custom_html_shell=""
html/head_include=""
html/canvas_resize_policy=2
html/focus_canvas_on_start=true
html/experimental_virtual_keyboard=false
progressive_web_app/enabled=false
"""

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('stage',type=Path)
    parser.add_argument('--godot',default='godot')
    parser.add_argument('--prepare',action='store_true')
    args=parser.parse_args()
    if not (ROOT/'game/art/player_rig_basecolor.jpg').is_file():
        raise SystemExit('Restore the Pacific game/art workspace before exporting. A playable build is in static/pacific.')
    stage=args.stage.resolve()
    dest=stage/'game'
    if dest == ROOT/'game' or (dest.exists() and not (stage/'.pacific-stage').exists()):
        raise SystemExit('Choose a separate staging directory')
    stage.mkdir(exist_ok=True,parents=True)
    (stage/'.pacific-stage').touch()
    (stage/'out').mkdir(exist_ok=True)
    copy_game(ROOT/'game', dest)
    (dest/'export_presets.cfg').write_text(PRESET,encoding='utf-8')
    if args.prepare:return
    opts=[args.godot,'--headless','--path',str(dest)]
    subprocess.run(opts+['--import'],check=True)
    subprocess.run(opts+['--script',str(ROOT/'source/web_suit.gd')],check=True)
    subprocess.run(opts+['--export-release','Web',str(stage/'out/bayview.html')],check=True)
    subprocess.run(opts+['--script',str(ROOT/'source/web_notices.gd'),'--',str(stage/'out/notices.txt')],check=True)
    print('Exported to',stage/'out')
if __name__=='__main__':
    main()
