# Handoff

Where the work stands, for whoever (person or agent) picks it up. `README.md` explains the game and the pipeline; this file covers what is in flight.

## State
- All 54 checks pass on this commit. No packaged Windows build has been made since before the mount speed stages.
- Work happens on `claude/optimistic-goodall-juxxge`. No pull request has been opened.
- Developed on Windows with the graphics card since 2026-12-30; the Linux scripts are kept but have not been run since.

## Goals
- "Feels like Elden Ring", not "feels like Roblox": muted, weathered, heavy, composed landmarks, moody haze. The neon city stays vivid.
- Look right **from every distance**, not only near the player.
- Far fewer repeated models.
- 300+ fps. **Not reached.** See below.

## Speed
Tour benchmark, 1920x1009, quality 2 (High). Always name the graphics card with a figure.

RTX 4050 Laptop GPU, 2026-12-30, start of the day and end:

| Chapter | fps before | fps now | 99th percentile before | now |
|---|---|---|---|---|
| Hearthwood | 105 | 133 | 12.5 ms | 10.5 ms |
| The Kneeling King | 124 | 155 | 10.7 ms | 8.9 ms |
| Hollowcrown Keep | 121 | 149 | 10.6 ms | 11.1 ms |
| The Long Hall | 94 | 122 | 13.5 ms | 10.6 ms |
| Mirrormere | 109 | 124 | 10.8 ms | 9.4 ms |
| Chapel of the Last Lantern | 150 | 189 | 11.2 ms | 8.4 ms |
| Larkspur | 121 | 161 | 11.1 ms | 9.0 ms |
| Vantage City | 108 | 126 | 13.7 ms | 10.6 ms |
| Embermesa | 127 | 163 | 10.0 ms | 7.9 ms |
| The Verdance | 101 | 111 | 12.8 ms | 11.9 ms |
| The Frozen Vigil | 115 | 133 | 10.8 ms | 9.5 ms |
| The Shallow Sea | 121 | 145 | 9.9 ms | 8.3 ms |
| Openscape | 121 | 145 | 9.9 ms | 8.7 ms |
| Overall | 117 | 142 | 12.2 ms | 10.6 ms |

Hollowcrown's 99th percentile moves between 10.0 and 11.3 ms from run to run, so it is level with the start. About one frame in some chapters still takes 25-37 ms with nothing loading, no shaders being built and little script time; the cause is not known, and Windows itself has not been ruled out. `-- --bench=keep,wake` lists the slowest frames of the chapters named.

The RTX 4060 Ti figure (219 fps overall) is older than all of this and has not been taken again.

Where a frame goes on the 4050, measured by switching parts off (`costs=` in `tools/views.py`): sun shadows 1.6-4.4 ms, multisampling 0.6-1.0, grass 0.3-1.3, bloom 0.5, water 0.3-0.6. Halving the resolution saves only about 3 of 8-11 ms, so the rest is mostly geometry: about 2 million triangles and 1,500-2,200 draws in the heavy views.

Tried, and not worth repeating:
- Two shadow passes in place of four: 0.04-0.15 ms once the near one is long enough to look right.
- Distant tree models as shadow casters: about 0.2 ms, within noise.
- Ambient occlusion on High: 1.1-1.6 ms for no visible difference, because the models carry their own. Now Ultra only.

## Done on 2026-12-30
- **Far light** (`tools/farlight.py`, `far.gdshaderinc`): horizons baked for eight sun directions light and shade everything past the 220 m shadow maps, and give lakes a far shore to reflect.
- **Lakes**: wind lanes, shore reflections and roughness that survive distance.
- **Trees**: the dot pattern while changing detail is gone; a middle level of detail is built and in use.
- **Terrain**: keeps its grain past 28 m; snow lies along ledges; water stains only on steep rock; midday haze is thinner and bluer.
- **Steady frames**: crossing into a new area cost 23-29 ms in one frame. The world is now rescanned and released a little at a time (`stream()` in `world.gd`), and reflection shaders, once an 83 ms stall at the castle door, are built while loading.
- **Variety**: `CAST` in `layout.py` gives one placed role several models and keeps neighbours different. New: trees, shrubs, stones, 8 towers, 3 houses, 10 cars in 7 body types. Arches, hoodoos, crags and bluffs were rebuilt from layered stone (`weathered`, `wear` in `nature.py`).

## Known problems, in order
1. Speed, above. The largest lever left is geometry: fewer draws, and shadow casters.
2. A faint line where the far sea meets the sky, clearest from the air towards the sun.
3. Larger snow patches on the mountain repeat a little.
4. City blocks, shop fronts and castle pieces still repeat; so do houses, at 6 models for 65.
5. Produce in the grocery and some street props are plainly low-poly close up.
6. `tools/impostors.py` and `game/tools/bake_impostors.gd` have never been run. The far tree models do the job for now.

## Traps
- **Do not pass `--reshape` to `terrain.py` casually.** Another compiler grows slightly different land (up to 21.75 m), and everything is placed on it. Without the flag the committed height map is kept.
- After `layout.py`, run `farlight.py` and `flight.py` (they can run together), then Godot `--headless --import`, then the checks.
- A tower variant must fit the footprint of the one it stands in for, or it blocks the street; the +300% horse check catches this.
- Glass (`glassdark`) tinted full white is drawn as glacier ice.
- In `water.gdshader`, never blend a texture scale by depth or distance: coordinates are hundreds of metres long and the pattern curls.
- Comments in `env.gd` one-liners swallow the rest of the line.

## Engine question
Staying on Godot is the decision for this laptop (6 GB of video memory, 16 GB of RAM). Before any move to Unreal, rebuild one small area there (lake and castle approach) on a stronger PC and compare the two side by side on the same card. This needs the owner's go-ahead.
- Quixel Megascans under the Fab Standard License can apparently be used in any engine, but raw files may not be redistributed, so they must not be committed to this public repository. Check the current licence.
- Poly Haven is CC0: free to use and commit. Its API has separate terms.

## Setting up elsewhere
See the Windows section of `README.md`. `.cache/` is scratch and is not in git. The `d_*` views in `tools/views.json` are the distance test set, `cars1` and `cars2` the street close-ups.
