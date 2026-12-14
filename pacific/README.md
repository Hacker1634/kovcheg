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
E / Запустить исследование. Choose a topic or the mixed playlist.
Each of ten distinct questions uses the same free-answer mechanic. Players
have two attempts sharing 25 seconds. Each correct answer earns between 12
and 700 metres based on its estimated rarity. The last tier is red. Every
metre is worth ten points. Review any round from the match summary. Use Esc
to return to the ship and P to reach the street. Both shortcuts are disabled
during a battle.

The catalogue and scoring notes are in game/depth. Each local player has
separate saved matches and bests in user://depth.cfg. Earlier five-round
records are preserved outside this competition. The browser only requests
shared standings for an authenticated player. The server checks all ten IDs,
recalculates the score, and stores the best match per player and topic.
The mixed playlist requires ten distinct topics. Ties share a rank. The
top percentage requires at least two people. A breakdown can also show the
frequency of an answer among players who completed a match and got that
question right. Only the most recent successful choice per player counts.
The server stores hashed choices and hashed accepted terms, without saving
the free text. The client controls the clock, so these are casual rankings.

### Optional answer judge

Only unknown terms on open questions go to /api/depth/judge. Online checks
pause the timer. Corrections require confirmation. Known terms, numerical
puzzles and closed sets do not incur any model calls.

Set DEPTH_API_KEY in the server environment to enable OpenRouter. Keep this
key outside the repository and application builds. DEPTH_API_MODEL defaults
to google/gemini-2.5-flash-lite. A check uses a single question and term,
with at most 64 output tokens. DEPTH_API_DAILY_LIMIT defaults to 150 calls
per worker per UTC day. Restarting a worker resets its counters and cache.
For a hard cost ceiling, set a spending limit on the provider key.

Alternatively, set DEPTH_OLLAMA_MODEL without DEPTH_API_KEY for local inference.
DEPTH_OLLAMA_URL defaults to http://127.0.0.1:11434 and must be reachable
from the API process. In Docker, supply a private service address. Keep the
model service private. If the service is unavailable, the player can check
the same term again or spend an attempt.

For development on a trusted PC, run the following command from the repo root
after selecting a provider as above. This optional loopback service supports
the local web preview at http://127.0.0.1:8012 and the native test builds.
It does not expose a game account, wallet or the general assistant.

```sh
python -m uvicorn app.depth_preview:app --host 127.0.0.1 --port 8013 --no-proxy-headers --no-access-log
```

Android test builds can connect over an authorized USB development connection
with `adb reverse tcp:8013 tcp:8013`. To disconnect, run
`adb reverse --remove tcp:8013`. Without the PC bridge, local answers and
spelling suggestions still work. Do not publish the bridge as a public route.

### Rebuild

From the repository root, use Blender for the two model scripts, Python 3 for
the generators, and ffmpeg with Vorbis for audio.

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
