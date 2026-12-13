# Pacific · Bayview

Open the running Kovcheg Mini App and select **Игры → Pacific · Battle Royale**.
This is a standalone single-player Godot scene with five local rivals. The web
game is ready to serve from `static/pacific/`. No Godot tools are needed on the server.

On touch screens, **Пауза → Раскладка** lets you drag controls, resize the
selection, reset, save or cancel. Tap a slot to select the item. On a keyboard,
Esc opens the pause menu. Graphics preferences and the touch layout are saved
on the device. Returning to the games shelf releases the iframe.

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
lights. Revisit `pacificLights` in `play.js` before adding other light types or
upgrading Godot. Credits and license notices ship in `static/pacific/credits.txt`.

For a new shell release, copy the previous release, update the arcade module,
cover and entry point, then regenerate its manifest using
`python scripts/build_release_asset_manifest.py static/releases/<release> static --defer-arcade`.
Check launch, rotation, pause, edit, save, return and re-entry on a touch viewport.
