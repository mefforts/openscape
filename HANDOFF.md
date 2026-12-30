# Handoff

Where the work stands, for whoever (person or agent) picks it up on another machine. `README.md` explains the game and the pipeline; this file covers what is in flight.

## State
- All 54 checks in `tools/test.sh` pass on this commit. The last packaged Windows build predates the mount speed stages and everything below.
- Work happens on `claude/optimistic-goodall-juxxge`. No pull request has been opened.

## Goals
- "Feels like Elden Ring", not "feels like Roblox": muted, weathered, heavy, composed landmarks, moody haze. The neon city stays vivid.
- Look right **from every distance**, not only near the player. This is the current priority.
- Far fewer repeated models; generators that can grow into families of variants.
- 300+ fps. Last measured on an RTX 4060 Ti, 1920x1009, quality 2: **219 fps overall**, 4.56 ms average, 6.52 ms 99th percentile. Slowest: Long Hall 176, Verdance 191, Hearthwood 200. GPU-bound; CPU about 1 ms.
- That benchmark was taken **before** the distance work below, whose cost has not been measured on a GPU.

## In flight: quality at a distance
Cause found: trees changed detail in whole 96 m blocks, measured to the block's centre, so a tree 10-20 m away could show its distant model.

Done, running, tests pass:
- `world.gd` `_canopy` / `_sort_canopy`: each tree chooses its detail from its own distance and size. Shaders cross-fade with a dither (`lod_*` in `common.gdshaderinc`, band in `INSTANCE_CUSTOM`).
- `_thinned`: small plants leave one at a time instead of along a line.

Written, **not run**:
- `nature.py`, `kit.py`, `build.py`: a middle level (`b.mid()`), denser near canopies. The models have not been rebuilt. `world.gd` has a `mid` slot, but check that the loader fills it from the new `mid` mesh.
- `tools/impostors.py` and `game/tools/bake_impostors.gd`: photographs trees from 64 directions for the far distance. Never executed. Still needed: an `impostor` flag in the catalogue, a shader, and use in `_forest()`.

Known problems, in order:
1. The dither is visible as a dot pattern on trees that are mid-change. Narrow `BAND` or fade over time.
2. Lakes look like flat polygons from afar (`water.gdshader`): waves, normals and foam all fade out with distance and roughness barely rises. Compare views `d_lake1` to `d_lake4` and `d_air`. Wants large-scale wind patterns, sky and shore reflections that survive distance, and a soft wet shoreline.
3. Terrain collapses to its mean colour between 28 and 170 m (`FAR` in `terrain.gdshader`); blend to a larger-scale sample instead.
4. No shadows beyond 320 m, so distant forest and hills look flat; bake canopy and terrain occlusion.

## After that
- Variety: 65 houses come from 3 models, about 410 towers from 10, about 9,300 oaks from 2. Turn them into `@family` generators. `build.py` cannot track the towers yet (`city:TW` is a list of closures).
- GPU: sun shadows cost 0.7-1.4 ms, grass up to 1.3 ms, and 2.5-3 ms is base shading and sky.
- README does not yet mention the 54 checks, the mount speed stages (R / Shift+R) or `build.py`.

## Engine question
Staying on Godot is the default. Before any move to Unreal, rebuild one small area there (lake and castle approach) and compare the two side by side on the same GPU.
- Epic ships an MCP server inside the editor from 5.8, marked experimental, which an agent can drive on a machine that can run the editor.
- Quixel Megascans under the Fab Standard License can apparently be used in any engine, but raw files may not be redistributed, so they must not be committed to this public repository. Check the current licence.
- Poly Haven is CC0: free to use and commit. Its API has separate terms.
- Tripo needs a paid plan or API key for clear commercial rights.

## Setting up elsewhere
- Godot 4.8. Blender 5.3 as a Python module, or Blender's own Python, plus numpy and Pillow. The scripts assume Linux paths (`/opt/blender/bin/python`) and bash; on Windows use WSL or adapt them.
- `shoot.sh` and `impostors.py` use Xvfb and a software renderer because they were written on a machine without a GPU. With a GPU, run Godot directly.
- `python3 tools/views.py OUT.png 960x540 d_lake2 d_air` renders named views from `tools/views.json`. The `d_*` views are the distance test set.
- `.cache/` is scratch and is not in git.
