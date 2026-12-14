# Battle Royale · Bayview

Battle Royale · Bayview is a single-player third-person game made in Godot 4.8. Players can explore the neighbourhood, practise on moving targets or compete against five computer-controlled rivals. The residential buildings, diner, pickup, street structures, palms, broadleaf canopy, coast and skyline were modelled for this scene.

## Глубина

The walk-in submersible, reef, whale, ray, moon jellies and shoals were
created for this game. The ocean, animal motion and viewing dome are rendered
in Godot. The dive ambience and signals were synthesised for the expedition.
The question bank ships in depth/catalog.json. Rarity is estimated for the game.
The device saves local progress. Unrecognised open answers can be checked
by the configured model service. Only a short question and term go to the
model. Authenticated Mini App matches send the ten stations and accepted
terms to the game server for scoring. The leaderboard stores personal bests and digests of accepted terms for answer comparisons.

## Bayview neighbourhood

The nineteen accessible homes and their garages use three original residential variants generated with `source/houses.py -- --interiors`. Their furnished ground floors and upstairs rooms use `source/houses_rooms.py` and `source/houses_upper.py`. The stairs, upper landings and gameplay routes connect both floors. The diner and its seating area were made with `source/diner.py`. The sloped streets and waterfront backdrop use `source/road.py`, `source/shore.py` and `source/terraces.py`. The leaf and relief maps for the front gardens were generated with `source/hedgerow.py`. The interior navigation, camera collision checks and entrance markers were developed for Bayview.

## Pier 07 and the Ark

The pier, liner, seed bank, bridge, lighthouse and pilot launch are original
Blender assets for this district. The harbour soundscape and signal are
synthesised locally from the waveforms in source/port_audio.py.

## Match and practice modes

The 64 indoor supply cases use the original case model, medkit and shield from `source/cache.py`. The separate supply pouch was created with `source/bonus.py`. Street closure signs and barriers use `source/roadworks.py`. The control graphics, radar and zone shaders are original. Bayview's match logic controls the shrinking play area, shared supplies, scoring and five rivals. The routes through the neighbourhood, breakable residential windows, glass fragments and window traversal were developed for this project.

## Equipment and sound

The fictional “Риф” and “Шторм” items were modelled in Blender for Bayview. The generator `source/props.py` exports the two game models and renders their inventory icons from the same geometry. The inventory panel, touch controls and nine floating practice targets were designed for this game.

The project uses synthesized cues for the inventory and practice range from `source/arcade_audio.py`. The four Reef and Gale switch and recharge cues were synthesized with `source/actionfx.py`. Notifications, the case mechanism and footsteps were synthesized with `source/signals.py` and `source/steps.py`. The breaking glass, swing and impact effects were synthesized with `source/action_audio.py`.

## Playable characters and rivals

[Cyberpunk Character by Grab3D](https://grab3d.com/models/characters/cyberpunk-character/) · [CC0 1.0, rigged asset notice](https://grab3d.com/dl/cyberpunk-character-rigged/LICENSE.txt). The base body and textures were created with Meshy and refined in Blender by Grab3D. The source rig and walk track use Meshy Auto-Rig. The shared Bayview skeleton adds 30 finger bones, three per digit across both hands. The game replaces the original running motion. Bayview uses the animated mesh with the 4096 pixel texture maps from the static edition. The field relay, suit shader, stance, terrain response and movement controller were made for this scene.

The web edition features the original Scout outfit. The rivals wear additional headwear made in Blender.

## Motion capture

Running is derived from the [TECMIDIA/UFSC Locomotion Dataset](https://tecmidia.ufsc.br/en/locomotion-dataset/) (2018) by Gustavo Eggert Boehs, Milton Luiz Horn Vieira, Flavio Andalo and Wiliam Machado de Andrade. Bayview uses neutral male captures M_Neutral_Run_004 and M_Neutral_Run_002 for jogging and sprinting. The animation library contains short loops adapted to the character, including gait alignment, torso and hip counter-rotation and stride correction. The authors allow inclusion in products and prohibit resale of the motion data itself, including converted data.

The sprint also uses [Universal Animation Library, Standard edition](https://quaternius.com/packs/universalanimationlibrary.html) by Quaternius under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The Sprint_Loop from the root-motion edition supplies the drive, arm and leg swing and torso lean. These are retargeted to the playable rig and blended with the UFSC support phases. The source mannequin is excluded.

## Upper-body animation

Quaternius supplied the Standard editions of [Universal Animation Library](https://quaternius.com/packs/universalanimationlibrary.html) and [Universal Animation Library 2](https://quaternius.com/packs/universalanimationlibrary2.html). Both are available under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).

- `source/carry_bake.gd` converts `Pistol_Idle_Loop`, `Pistol_Reload`, `PickUp_Table`, `Jog_Fwd_Loop` and `Sprint_Loop` from the first library and `Walk_Carry_Loop` and `Chest_Open` from the second into motion curves for the hands, elbows and torso in `carry_motion.res`. Bayview uses these curves as layers over the animated body. The hand poses, two-sided exchange paths and moving Energy fin are specific to these two props.
- The three connected unarmed animations use Male2_E1_JabLeft, Male2_E4_CrossRight and Male2_E5_HookLeft from the [Open Motion Project by ACCAD / The Ohio State University](https://accad.osu.edu/research/motion-lab/mocap-system-and-data), licensed under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). The recordings have been cropped, retimed, filtered and retargeted to the upper body of the playable character by `source/melee_bake.gd`. The game blends these tracks with the current foot cycle, hand shapes and transitions.

## Movement comparison

**Athlete.** The standing takeoff, flight and landing use UFSC M_Neutral_Jump_001. The running jump uses Male1_C20_Run2Jump2Walk from the [Open Motion Project by ACCAD / The Ohio State University](https://accad.osu.edu/research/motion-lab/mocap-system-and-data), licensed under [Creative Commons Attribution 3.0 Unported](https://creativecommons.org/licenses/by/3.0/). The motion was converted from BVH, aligned to forward, trimmed, mirrored, retimed and retargeted to the Bayview skeleton.

**Drive.** The jog and sprint use Jog_Fwd_Loop and Sprint_Loop from the Quaternius Universal Animation Library (CC0, link above). The running jump combines the arm swing from Male1_C03_Run with the lower body of Male1_C19_Run2Hop2Walk. The turn and pivot use Male1_C11_RunTurnLeft90 and Male1_C17_RunTurnAround. These clips from the [Open Motion Project by ACCAD / The Ohio State University](https://accad.osu.edu/research/motion-lab/mocap-system-and-data) are licensed under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). They were converted from BVH, trimmed, mirrored, retimed, blended with authored joint poses and retargeted to the playable skeleton. The two standing jumps, foot placement and landing response were authored for Bayview. Neck and head motion uses the corresponding UFSC running takes aligned to each footfall. The head and eyepiece were resized together, with the original collar preserved.

**Light.** [KayKit Character Animations by Kay Lousberg](https://kaylousberg.com/game-assets/character-animations), [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The game uses rotations adapted from Running_A, Running_B, Jump_Full_Long and Jump_Full_Short.

**Directional steps.** The lateral clips use Running_Strafe_Left and Running_Strafe_Right by Kay Lousberg (KayKit, CC0). The forward step uses Jog_Fwd_Loop by Quaternius (CC0). The backward step uses Male1_C07_RunBack from the [Open Motion Project by ACCAD / The Ohio State University](https://accad.osu.edu/research/motion-lab/mocap-system-and-data), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). The four clips were sampled, phase aligned, reduced to separate foot and pelvis trajectories and retargeted with leg IK for Bayview. The same credits and licenses apply to the exported animation tracks.

The turn and stop curves are derived from UFSC Run_004 and CMU 16_41 and 16_57 ([BVH conversion by Bruce Hahne](https://github.com/una-dinosauria/cmu-mocap)). The data used in this project was obtained from [mocap.cs.cmu.edu](https://mocap.cs.cmu.edu/). The database was created with funding from NSF EIA-0196217.

## Engine

[Godot Engine license](https://godotengine.org/license/) · [Third-party notices](https://github.com/godotengine/godot/blob/4.8-stable/COPYRIGHT.txt).

## Poly Haven

The following sources are available under [CC0](https://polyhaven.com/license). Plant and hydrant meshes have been selected and reduced in Blender.

- [Kloofendal 48d Partly Cloudy (Pure Sky)](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky) by Greg Zaal and Jarod Guest
- [Asphalt 02](https://polyhaven.com/a/asphalt_02) by Rob Tuytel
- [Asphalt 04](https://polyhaven.com/a/asphalt_04) by Jenelle van Heerden and Sergej Majboroda
- [Worn Concrete Floor](https://polyhaven.com/a/worn_concrete_floor) by Dimitrios Savva
- [Bark Brown 01](https://polyhaven.com/a/bark_brown_01) and [Fine Grained Wood](https://polyhaven.com/a/fine_grained_wood) by Rob Tuytel
- [Rough Concrete](https://polyhaven.com/a/rough_concrete) by Dimitrios Savva
- [Palm Tree Bark](https://polyhaven.com/a/palm_tree_bark) by Dimitrios Savva and Rico Cilliers
- [Island Tree 02](https://polyhaven.com/a/island_tree_02) by Rob Tuytel and Rico Cilliers
- [Tree Small 02](https://polyhaven.com/a/tree_small_02) by Rico Cilliers
- [Shrub 02](https://polyhaven.com/a/shrub_02) by Rico Cilliers
- [Flower Gazania](https://polyhaven.com/a/flower_gazania) by James Ray Cock and Jenelle van Heerden
- [Fire Hydrant](https://polyhaven.com/a/fire_hydrant) by Gonçalo Felício

## Godot license

Copyright (c) 2014-present Godot Engine contributors (see AUTHORS.md).
Copyright (c) 2007-2014 Juan Linietsky, Ariel Manzur.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
