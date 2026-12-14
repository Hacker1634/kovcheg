# Battle Royale · Bayview

Open the running Kovcheg Mini App and select **Игры → Battle Royale**.
This is a standalone single-player Godot scene with five local rivals. The web
game is ready to serve from `static/pacific/`. No Godot tools are needed on the server.

On touch screens, **Пауза → Раскладка** lets you drag controls, resize the
selection, reset, save or cancel. Tap a slot to select the item. On a keyboard,
Esc opens the pause menu. Graphics preferences and the touch layout are saved
on the device. Returning to the games shelf releases the iframe.

## Глубина

In free roam, walk into the seed bank on the lower deck of the Ark, or press
P / Глубина to reach the hatch. Walk forward into the bathyscaphe and use
E / Запустить исследование. The expedition accepts up to three different
answers per station. Open the in-game keyboard for touch input. One recognized
answer unlocks the descent. Use Esc or the close icon to disembark, and P
to return to the street. During a match, both shortcuts are disabled.

The question bank and its scoring notes are in game/depth. Saves and words
explicitly marked for the log stay in user://depth.cfg. To rebuild the new
content from the repository root, use Blender for the two model scripts,
Python 3 for the generators, and ffmpeg with Vorbis for audio.

```sh
blender -b --factory-startup -P pacific/source/ark_garden.py
blender -b --factory-startup -P pacific/source/depth_reef.py
python pacific/source/depth_fauna.py
python pacific/source/depth_data.py
python pacific/source/depth_audio.py
godot --headless --path pacific/game --import
godot --headless --path pacific/game --script ../source/depth_checks.gd
godot --path pacific/game --script ../source/depth_playtest.gd -- --dive-test --web-test --mobile-test
```

## Bayview district

The main and cross streets each span 104 metres. All 19 houses have a second
floor and a garage. There are 24 ground-floor cases, 19 upstairs, 19 in garages
and two at the diner. Upstairs cases use separate pickup, movement and route
layers. All runners change floors at the open end of the landing. The mini-map
switches to upper loot when the runner arrives upstairs. High graphics is
the default until the player chooses a different setting.

Walk downhill to Pier 7. Two gangways lead to the liner. Climb either
outer staircase, then the aft stair to the wheelhouse. Use E or the
context button beside the console to call the rescue launch. The eleven
harbour caches share the same floor chart as the crew and route planner.

To regenerate the streets and houses in the production workspace, run Blender
from the repository root with the following commands. Import the models in
Godot before rebuilding the shared shadow geometry.

```sh
blender -b --factory-startup -P pacific/source/road.py
blender -b --factory-startup -P pacific/source/shore.py
blender -b --factory-startup -P pacific/source/ark_pier.py
blender -b --factory-startup -P pacific/source/ark_liner.py
blender -b --factory-startup -P pacific/source/ark_bridge.py
blender -b --factory-startup -P pacific/source/launch.py
blender -b --factory-startup -P pacific/source/ark_garden.py
blender -b --factory-startup -P pacific/source/lighthouse.py
python pacific/source/port_audio.py
blender -b --factory-startup -P pacific/source/houses.py -- --interiors
godot --headless --path pacific/game --import
godot --headless --path pacific/game --script ../source/shadow_meshes.gd
godot --headless --path pacific/game --script ../source/coatings.gd
godot --headless --path pacific/game --script ../source/suit_depth.gd
godot --headless --path pacific/game -- --runner-check --web-test --mobile-test
```

## Building another web edition

The editable scene, scripts and shaders live in `pacific/game`. The unbundled
art directory belongs to the local Pacific production workspace. For a fresh
export, restore that workspace's `game/art/` under `pacific/game/` including its
import settings. Keep the staging folder outside the repo. Use Godot 4.8 with
the matching Web release template and Python 3. Run from the repository root.

```sh
python pacific/source/web_export.py ../pacific-stage --godot godot
python scripts/pacific_web.py ../pacific-stage
```

The public package uses Scout and omits the private alternate avatar.
The two large engine files load only after the user opens the game.
The single-threaded build uses WebGL 2. Serve `.wasm` as `application/wasm`.
Revalidate the files under `/static/pacific/` together. Keep the shell's
preload list free of the engine and pack. The scene uses directional and omni
lights. Revisit `pacificLights` in `play.js` before adding other light types,
using a custom shader with MultiMesh, or upgrading Godot. Glass and shards
use instanced StandardMaterial3D. Credits ship in `static/pacific/credits.txt`.

The web exporter builds and verifies the suit buffers in the staging project.
For the usual third-person view the renderer can skip vertices exclusive to
a closer view. The camera restores the original full-density buffer before
that level is needed. The installer generates `bayview.wasm.gz` and patches
the loader to stream that copy where supported. Keep the uncompressed WASM
next to it for older WebViews and for hosts that cannot serve gzip files.

For a new shell release, copy the previous release, update the arcade module,
cover and entry point, then regenerate its manifest using
`python scripts/build_release_asset_manifest.py static/releases/<release> static --defer-arcade`.
Check launch, rotation, pause, edit, save, return and re-entry on a touch viewport.
