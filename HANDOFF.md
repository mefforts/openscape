# Handoff

Where the work stands, for whoever (person or agent) picks it up. `README.md` explains the game and the pipeline; this file covers what is in flight.

## State
- 2027-01-01: see the night below; `tools/win/check.sh` is the standing check, about nine minutes.
- No packaged Windows build of anything after the first evening. Making one needs Godot's export templates.
- Work happens on `claude/optimistic-goodall-juxxge`. No pull request has been opened.
- Developed on Windows with the graphics card since 2026-12-30. `tools/win/` holds the scripts in daily use; the Linux ones (`tools/check.sh`, `test.sh`, `export.sh`) have not been run since.

## The night to 2026-12-31
- **The four lords** (`Fray`, `Foe`; lamps 12 to 15) and their trophies; **homes** (`home.gd`, `tools/homes.py`): every house in the wide world's towns opens onto one of 28 homes (`homes.py`, `homes2.py`), four for each way of building; `rides.sh homes` tries 28 doors. Window panes follow the hour (`surface.gdshader`).
- **Three more deeps**: the hall that froze mid-song, the court of buried hours, the greenhouse that kept going. At most two foes strike at once down there (`fray.gd`).
- **Landmarks**: Astra's `marks3.py` gave eight countries one of their own. Moving parts are rows in `LM` in `zones.py`: pivot, axis, then degrees a second, or seconds and degrees for a swing.
- **Errands** (`errand.gd`): one entry of `ALL` for each country, in order, with a person, what they ask, one or two steps (`find`, `town`, `lamp`, `bring`, `night`, `high`), an ending and a keepsake. Steps lead to whatever is really nearest, worked out at the time, so an entry never names a place. `wishes.gdshader` is the lanterns. `rides.sh errands` does all 32; `--who=3,7` only some. A node of its own under `main` must be on the list of exceptions in `main._abroad`, or everything it draws vanishes outside the islands.
- **Shops** (`shop.gd`, rooms `in_WAY_s` from `tools/shops.py`, goods from `tools/wares.py`): the lived-in house nearest the middle of each town. `Home` opens the door and handles buying; `Shop.sign_` puts up the post outside. In `Wear.ALL` such goods have `["shop", price]`. `rides.sh shops` buys everything once.
- **Wonders**: the second ten kinds (`tools/wonders2.py`) stand in `finds2.json`, which is read after `finds.json` so that what players have seen keeps its number: only ever append. `finds.py more` writes it.
- **The land round each wonder** (`tools/surrounds.py` -> `world/surrounds.json`, `surrounds.gd`): 855 of them have a place composed round them, each kind its own (a teapot has its garden, a bell its fallen church): heaps and hollows, a path from the nearest road, old stonework, the country's rocks and trees. `ways.gd` sends the ground its part (rows with 4000 + r are heaps laid over everything else, and keep off the roads), `wilds.gd` plants, `towns.gd` stands the pieces up with the wonder. To change one, edit the function with its name and run the tool (12 s).
- **The countries of the great ruins** (`tools/precincts.py` -> `world/precincts.json`; pieces `ow_*` from `tools/outworks.py`, which borrows the hand of `tools/great3.py`): two and a half kilometres round each of the thirty-two: an avenue of kings with fires, curtain walls, halls, siege lines, hills with something on top. One function for each of the eight kinds, `mark` for the country landmarks. `towns.gd` puts them up by squares of 512 m (pool 3: 26 squares, 64 pieces and 26 kinds in each; the tool prints the most it used). Flames of anything `towns.gd` stands up burn now (`_burn`).
- **The chief towns as cities** (`tools/cities.py` -> `world/cities.json` + `cities.bin`, nine numbers a piece): round the old town that `towns.gd` lays (radius 104 m) each of the 32 chief towns has rings and spokes of paved streets, 320 to 1,700 more houses, squares, a wall with gates and towers, and one great building of its people. Kits: `tools/cityhouse.py -- WAY` (`cy_WAY_ta/_tb`, the tall town houses) and `tools/citymark.py -- WAY|WAY_mark` (`cy_WAY_mark/_wall/_tower/_gate`). **Order:** after `tombs.py` run `cities.py`, then the game itself with `--selftest --citysit` in a window: it reads the finest land and writes into `cities.bin` how high each thing stands (doors level with the street). With names `cities.py` writes only those towns, so always finish with a full run. Houses stand on slopes, so after any house model is built again run `tools/deepen.py` (footings 4.8 m deep; does nothing twice). In the game: `surrounds.gd` `cities()`, `towns.gd` pool 4 (quarters, seen from 2.9 km), `ways.gd` `sprawl` (roadside things and wilds keep out), `land.gd` global `city_v` (paving), `home.gd` (the doors open), `souls()` walks the streets on a side thread. Check: `--selftest --cities`.
- **The realms** (`tools/realms.py` -> `world/realms.json`; models `rl_*` from `tools/realm_elf|ice|void|war|gild|sun.py`, which all begin with `realmkit.py`; `realmways.py` holds the curves that the builder and the planner share; in the game `realms.gd`): six places one to three kilometres across, each a function (`bough`, `crown`, `acres`, `muster`, `tide`, `sun`) and a row of `ALL`. `s.put/big` set pieces on the ground (squares of `towns.gd` pool 3, 64 things and 26 kinds at most; `sq=256` where it is dense), `s.hang` great pieces at a height (`GIANTS` in `towns.gd` must name them), `s.flat` levelled discs, `s.pits` trenches (rows with 5000 + r), `s.folk/there/round_` the rounds people walk, `s.walk` the way the test goes. `ground` chooses a tint in `terrain.gdshader` and `grass.gdshader` (`realm_v`), and its decimals how far the paving reaches: 5.0478 = 478 m without grass. `AIR` in `realms.gd` gives fog, light and, if wanted, an hour that never changes. `rings` are canals: water, swimming (`Realms.water`) and boats (`ships.gd`, kind 3). Sites are kept between runs unless `--new`. Order: after `cities.py`. Test: `rides.sh realms [--only=tide]`.
- **Great stairs** (`steps` in `tools/citymark.py`): the feet are on a slope under the steps, never on blocks. Keep it under 51 degrees.
- **The halls under the great ruins** (`tools/tombs.py` -> `world/tombs.json`; kit `uc_*` and door data `tools/.tombkit/` from `tools/tombkit.py`): in front of each of the thirty-two stands a tomb whose door is open, and under it 350 to 450 m of passages, a shaft with a stair round it, pillared halls, a chasm with a causeway and a way out of the deep, and a dome with a king under a lit eye. Pieces are entered at 0,0,0 going +z and fitted door to door by quarter turns; `CHAIN` says in what order for each kind of ruin. `caves.gd` reads the rows after those of `caves.json` (no rock of their own, `look` 11, rooms shown only from inside or at the door); the sun and the sea are switched off inside; `surrounds.gd` levels the yard. Test: `cavewalk.sh tomb0 … tomb31` without a window (there `Land.still` stands in for the land, which needs a graphics card). Order: after `precincts.py`.
- **The stone kings** (`tools/effigy.py`): `effigy(b, 'crown' | 'hood' | 'helm' | 'none', seed, res)`, 30 high, along +z; the face is `visage.py`. Three stand along the avenues (`ow_king`, `_b`, `_c`), and all of them in the halls below.
- **Shade under far trees** (`treeshade.gdshader`): multiplied onto the ground, so it piles up; `thin` weakens it where trees stand close. It is drawn a little nearer than it lies; more than that and it shows through the trees on a slope.
- **In the air**: petals, leaves, seeds, straw and ash by country in dry weather (`FALL` in `env.gd`).
- **Full screen** (`fill_screen()` in `main.gd`): in a window on the 4050 laptop The Verdance ran at 46-52 fps although the card needed 8.6 ms; full screen at 2560x1080 it ran at 81-88. The window's picture is copied between the two graphics chips, which costs 2.4-4.4 ms even for an empty Godot window. Direct3D 12 was 78-83 in a window and 79 full screen, so Vulkan stays. These were taken while Blender was busy on the same machine.
- `cpu:1` on a view prints where the processor's time goes, part by part.

## The day of 2026-12-31
The owner had shown it round. What came back: impressive, but closer to Fable, Wildstar and Ghibli than to RuneScape, World of Warcraft, Overwatch or Elden Ring. What each stands for, and the standard since: *RuneScape*, eccentricity and unexpected discoveries; *World of Warcraft*, regional identity, stories told by places, neighbours that fuse; *Overwatch*, material definition, readable outlines, detail and things that react; *Elden Ring*, monumentality, mystery, sightlines, vantages. Whimsy is the exception now, not the rule. A place may wink at one of those worlds; designs and names are always our own.
- **Worn edges** (`kit.py`): every box, slab and post of the kit has a cut edge that catches light, about a third more triangles. All models were rebuilt with it.
- **Glass**: in `surface.gdshader`, layer 20 (paint) with a glow of .745 to .845 on an upright face is a leaded window with a room behind it, dark by day and lit by night. **Give a window pane e=.80, and nothing else a glow in that range.** `tools/win/glows.py "hs_*"` lists what models use.
- **Borders**: within three kilometres of another country, trees and undergrowth take after either (`Wilds.kin`), and ground colours blend.
- **What breaks and rings** (`loose.gd`, `tools/loose.py`): jars, crates, bells, gongs.
- **Great ruins** (`greats.gd`, `tools/great3.py`, places by `tools/greats.py`): eight kinds, thirty-two standing, with lookouts and rounds that lead from one to the next.
- **Scenes by the roads** (`tales.gd`, `tools/scenes.py`): sixteen. `Ways.spots` says where.
- **Armour** (`tools/armour.py`, `wear.gd`): six slots, eighteen new pieces, won from lords, deeps and the fortress rather than bought.
- **Fighting** (`fray.gd`, `foe.gd`, `player.gd`): lock-on (`lock_on`, `_watch`), finishing blow on a foe in `reel` (`_finish`), last-moment dodge (`_in_time`, `slow`).
- **The Stillwatch** (`hold.gd`): `tools/stronghold.py` lays it out and writes `world/keep.json` and `keep_way.json`; `tools/keep.py` models it, `tools/kept.py` its garrison of eight kinds (joints in `Foe.AT`). Everything solid that moves has `sync_to_physics` off.
- **Six places** (`quarters.gd`, `tools/places.py`, models `quarters1.py`, `quarters2.py`): one row in `places.py` each. `MOVE` hangs moving parts at marks. The ground is levelled 14 cm below their paving. The college hangs 140 m up; `LOW` is where the lower dais stands.
- **The shape of the land** (`vistas.gd`, places `tools/vistas.py`, models `tools/carve.py`): one colossal formation to a country, some four hundred standing, drawn to 13.5 km. The far shape is what one sees nearly always. Marks `foot`, `ledge`, `sign`, `warm`. The masses of each are laid out in `landforms1.py` and `landforms2.py`; `carve.py` welds them into one body, wears it into beds, joints and runnels, paints it, puts turf, ivy and trees on it and uses the worn rock itself as the collision (`tools/win/carve.sh KEY ...`, two and a half minutes for all). `python tools/vistas.py seat` only turns them so that their ways up begin on the ground.
- **Trees of their own for the other eighteen countries** (`tools/flora2.py`), chosen in `zones.py`. Crowns in both flora modules are cards of the leaf textures round a small dark heart (`LEAF` in each: which leaf, how large, how dense); every tree needs all four stages `mesh`, `mid`, `far`, `imp`, or `wilds.gd` fails.
- **Champions** (`champs.gd`; models `tools/champs1.py`, `tools/champs2.py`; joints `world/champs.json`): one to a country beside one of its landforms, except the four countries that have a lord. Each fights in one of five ways (`WAYS`), and at half strength adds `MORE`. He leaves a weapon (`armoury.gd`, `champ`). The two modules write to `game/models` and also want `joints.json`, `triangles.json` and `pictures/` beside `tools/`; copy the joints to `world/champs.json` relative to the eye for `glare` bodies.
- **Hidden climbs** (`tools/wildways.py`, `tools/climbs.py`, `world/climbs.json`, `vistas.gd`): needles, clefts, giant stumps and basalt hills, fourteen models of four kinds, 192 standing, six to a country. Each is a route of 46 to 83 natural ledges. The generator proves every step (floor, headroom, rise no more than 1.42 m, gap, free air) and `rides.sh climbs` then has the hero jump each kind from bottom to top; `--who=needles_red` for one. They are not on the map until someone has stood on top. After changing a model run `climbs.py` again, since it places them by their foot. The hero jumps 1.53 m high and about 4.5 m far at a walk.
- **Six more places**: exchange, forge, house, wrecks, temple, walker (`quarters3.py`, `quarters4.py`). A hole in the ground under a place is a `PIT` row in `quarters.gd`; it reaches `Ways.within` as `5000+r` and is dug after everything else.
- **Two dragons in the sky** (`tools/dragons.py`, `drakes.gd`, `drake.gdshader`): one long body each, bent along its path in the shader. They circle each other and follow the traveller about at a distance. The `drake` key in `views.json` photographs them.
- **Towns rebuilt** (`tools/town_WAY.py`, seven modules; `tools/streetware.py` for what every street has): houses, halls, stalls, wells and gates of each people, eleven pieces a module. `plan()` in `towns.gd` sets lanterns down both sides of a street and fills the gaps between houses from `YARD`. Modules whose tints are finished colours call `b.even()` before `b.save()`. The older `hamlet.py`, `houses.py`, `houses2.py` and `townkit.py` are gone.
- **The king's face** (`tools/visage.py`): one sculpted head, used by the drowned king, the kneeling king, the tomb (`tools/monuments.py`), the sea gate, the jungle temple and the wading giant. `monuments.npz` holds their collision and marks, unchanged from the older models.
- **Soft things are round, and other close-up mending (1 January, night).** `B.rock` in `kit.py` draws snow, turf and hedge (`SOFT`) finer and smooth, in the same place and size; stone still breaks. The jade dragon has curved scales, Emberfall round chain links and wandering cracks, the Windmother folded cloths. The hillwalker has three meshes (the last entry of `beasts.bin` is its middle distance; `Carve.tube` refines the near one). The frozen shrine is `tools/icecourt.py` now. Falling leaves and petals have shapes (`leaf_` in `env.gd`), and glowing motes stay off the lens.
- **The first two islands' buildings, rebuilt (31 December, evening).** `castlefront.py` is one model of carved work laid over the old castle walls (rose window, kings' gallery, gate passage; same coordinates as `castle_walls`), `castletown.py` the town and market under it, `ruins2.py` gate, chapel, tower, cloister and aqueduct, `graves2.py` statues, shrines, graves, field walls, `halls2.py` the seven great halls (run `halls.py` afterwards to furnish them), `farm2.py` mill, barn and farmyard, `crops2.py` what grows in the fields, `ships2.py` galleon and sky ship, `harbour2.py` piers, crane, lighthouse and small boats, `fel2.py` and `fire2.py` the works of the demon and fire island (`kiln_reference.npz` belongs to the second), `ramp2.py` the causeway wall, the Frozen Vigil, sea gate, wreck, waking circle and the cliffs, `span2.py` what carries the long bridge, `within.py` the carved throne hall (laid inside `castle_hall`, drawn to 300 m). `castle.py`, `ruins.py`, `legion.py`, `kiln.py` and `span.py` make only what these do not; `farm.py`, `great.py` and `ships.py` are gone.
- **Plain shapes by size** (`switches()` in `tools/west.py`): every heavy model that brings a plain shape is drawn in it from a distance worked out from its size, unless `layout.py` names a nearer one. New heavy pieces need no row of their own.
- **Harbours** (`quay()` in `towns.gd`) have freight, racks, lamps and the paving of their country; the ground shader takes the nearer of town and harbour (`land.gd`, `land_v`).
- **Contact shading of our own** (`contact.gd`, `contact.glsl`) on High: 0.37 ms against 2.2 for the engine's, which has every surface drawn a second time for its slopes. **Anything that wants the normal buffer brings that second drawing back**: `ssao`, `ssil`, and `ssr` (on only in the wet, indoors and in the three countries of ice and salt).
- **Pieces too large for a shadow map** (`CUT` in `game/tools/import_model.gd`) are cut into blocks when imported; `world.gd` shows the blocks where the plain shape does not (`visibility_parent`). After changing `CUT`, run `tools/touch.py NAME` so that Godot imports the model again.
- **Small animals** (`tools/small2.py`, same joints as before; `small.py` keeps the butterflies and the paper bird).
- **Lanterns follow the hour.** Glass that glows warm in layer `paint` above .86 is a tenth as bright by day (`surface.gdshader`), and `World._lit()` turns the lights in the open down by day; `world.indoor` keeps them burning under a roof and underground.
- **Paving** (`PAVE` in `terrain.gdshader`): a country's own stone for its towns, whole in the middle and broken up towards the edges.
- **Ground grain from afar**: `LW` in `terrain.gdshader` turns the texture out of line with distance and lets it give way to broad patches, so that it does not show its grid. `cub()` in `land.glsl` reads the broad heights texel by texel: the card's own blending has 256 steps, which made ledges.
- **Auto-run** (`player.gd`, `auto_run`): middle click. Keeping a foe in view is V alone.
- **Soils** (`terrain.gdshader`): each country has its own (`SOIL`), and the `MUD` table gives the wet ones shores of mud or peat. `sheet()` in `ground.gdshaderinc` lays the still sheets: mirror pools on Saltglass, blue cracked ice in Frostmarch. Whatever grows must ask `sheet()` too, or it grows out of the ice. `EYE` in `env.gd` sets the exposure of the four brightest countries.
- **Plants close to the ground** (`cover.gdshader`, `cover.png`): broad low leaves between the grass and the bushes; which ones, and in what colour, is in its tables `OPEN`, `WOOD` and `TINT`.
- **Material layers 64 to 71** are pale neutral copies of eight others (`light()` in `textures.py`), so that a tint comes out as painted. The atlas is 8 by 9; changing it means changing `slices/vertical` in the import file and `METAL[]` in `surface.gdshader`.
- **Animals** (`tools/wild1.py`, `tools/wild2.py`, collected by `beasts.py`), **undergrowth** (`under1.py`, `under2.py`: one roadside scene to a country) and the trees of `flora.py` and `flora2.py` were all made again. Coat colours are `COAT` in `beasts.gd`. `flora*.py` now build only trees.
- **Reviewing**: `tools/win/review.py SEED LETTER` writes one roadside view for every country, `reviewrun.sh LETTER` photographs all 32. Do that after any change to ground, light or plants; what is wrong shows at once.
- **The hero** (`tools/hero2.py`): a plain adventurer with a red cape, one skinned mesh on the old joints. `Maker` still comes from `hero.py`; do not build from that one. Wardrobe pieces were made round the earlier, slimmer hero and a few clip in wide movements.
- **The twenty-one common creatures** (`tools/foes2.py`, `tools/foes3.py`), same names and joints; `foes.py` and `fiends.py` keep only the lamplighter, the weapons, the great lamps and the two lords.
- **Rock** (`tools/outcrops.py`): sixteen kinds, two for a country at most, in nine natural forms (tor, tower, fins, hoodoo, scour, stack, spires, arch, columns); also ice, crystals and volcanic glass. `KIND` is the table. `Wilds.crag()` chooses among the variants.
- **All thirty-two landmarks** are Astra's now (`marks.py` to `marks4.py`), about 58,000 triangles near and 1,500 far each. Tints there are the finished colour: `B.even()` in `kit.py` takes out what the texture would add. Call it before `save` in any module written that way.
- **After a landmark changes size**: delete `game/world/seats.json`, then `rides.sh seats`. With the old file in place the ground is already levelled at the old spots and every landmark moves.
- **From afar** the terrain reads each rock texture at a third size (`F2` in `terrain.gdshader`), bare patches lose their rim (`vs_`), and beds of rock vary in length; before that whole mountains looked like roof tiles.
- Sea foam in `water.gdshader` is threads, not dots.
- Views `row` [m off, m apart, creatures...] and `stand` [m off, m apart, models...] line things up in the world. The first view of a batch shows none, so put another in front.
- Test names: `rides.sh loose|greats|tales|hold|six|vistas|climbs|champs`.

## Goals
- "Feels like Elden Ring", not "feels like Roblox": muted, weathered, heavy, composed landmarks, moody haze. The neon city stays vivid.
- Look right **from every distance**, not only near the player.
- Far fewer repeated models.
- 300+ fps. **Not reached.** See below.
- The owner likes how close the look sits to Overwatch: clean chunky shapes, bold readable colour, a slightly painted finish. Keep that finish; Elden Ring still sets mood and scale.

## Speed
**How to compare two versions.** The laptop's card is held at 60 W and its clock wanders, by up to 30 % right after a start, so one run against one older figure says nothing. Run both versions in turn, twice, with `--gpu-profile -- --screen=4 --bench=CHAPTER`, and put the logs side by side with `tools/win/passes.py LOG LOG…`: it averages every rendering pass and scales each run by the passes whose work never changes (tone mapping, glow). `-- --costs=CHAPTER,…` switches each effect off in turn; with `TALLY=1` in the environment it lists which models hold the triangles instead; `HIDE=part:prefix,…` leaves models out.

**Ultra** (first measured on 2027-01-01, from a run on an RTX 4060 Ti at 1920x1080: 90 fps overall, 34 at the Ring of Wagons, 55 in the Long Hall, 58 in the city). Soft sun shadows with blended seams, the finest filter and 420 m of reach were half the frame in places: 45 of 80 ms among the wagons on the RTX 4050 laptop. Ultra keeps the soft edges and now has no blended seams, the filter one step lower, 300 m and a 6144 map. Stills on the 4050 at 1080p: city 46.7 to 20.9 ms, Long Hall 36.6 to 19.8, Keep 22.8 to 18.6, a meadow 21.6 to 15.5, and nothing to tell the pictures apart by. `-- --quality=3` sets it for one run; `--costs=` then also tries `sdfgi`, `ssil`, `msaa4` and the `lean` shadows (`ONLY=` names which).

**Stutter in fast flight** (`-- --selftest --swift`: the griffin at its fastest, climbing and diving over seven places, with the slowest frames and what was done in them). `multimesh_set_mesh` on a list that is already filled makes the engine fetch the list back from the card; doing that to every distant wood at each half kilometre stopped the picture for 15 to 26 ms. `Wilds._recut` now makes a new list from the one it kept, one wood a frame. Landmarks are read in the background and made solid 800 triangles a frame (`Vistas._firm`). Over the same five routes 16 stops became 3; those have no work of ours in them, the frame just waits for the card.

**Where the time went on 2026-12-31** (found on 2027-01-01 by running the version of 08:10 beside the newest, same clock): 97 fps against 73 over the Keep, the lake and Blossom Vale. Not the shaders: with the old ones put back nothing changes. It is the geometry added that day (5 million triangles in view at the Keep then, 9 now), and contact shading, 0.4 ms. Taken back since: the woods in the distance have materials of their own (`farleaf`, `farbark`) and a plainer shape beyond a kilometre (`Wilds.sparse`), 1.3 ms in Blossom Vale; and models that were drawn in full from two kilometres off have far shapes made by `tools/thin.py` (run it after rebuilding one of those named in it).

Tour benchmark, 1920x1009, quality 2 (High). Always name the graphics card with a figure.

RTX 4050 Laptop GPU, 2026-12-31 at 21:00, **full screen at 2560x1080**, High, Vulkan, nothing else running (`tools/win/benchfull.sh`, that is `-- --screen=4 --bench=chapters`). 37% more pixels than the tables below, so not comparable with them. In every chapter the card is what limits.

The same on 2027-01-01 at 06:50, after the lighter woods: Hearthwood 83, Kneeling King 99, Keep 82, Long Hall 87, Mirrormere 92, Chapel 121, Larkspur 91, City 91, Embermesa 92, Verdance 79, Frozen Vigil 70, Shallow Sea 106, Span 95, Vilemarch 113, Everkiln 112, Openscape 86; Windroad 110, Violet Steppe 90, Blossom Vale 71, Hillwalkers 80, Haywain 72, Paper Bark 69, Listening 69.

And at 09:15, with the broken rock, the outcrops, the ships and the map in: 91, 95 and 82 fps over the three parts (93, 96 and 82 at 06:50), no chapter more than 6 fps from the line above, up or down. That is within what the card's clock does by itself.

**How empty the first two islands are** (share of the land further than 120 m from anything made, counted the same way before and after that night): first island 30 % to 19 %, second 21 % to 4 %. Further than 60 m: 56 % to 50 %, and 55 % to 27 %.

| Chapter | fps | 99th percentile | card | processor, drawing | at 08:10 that day |
|---|---|---|---|---|---|
| Hearthwood | 82 | 14.74 ms | 11.97 ms | 2.75 ms | 94 |
| The Kneeling King | 96 | 14.91 ms | 9.99 ms | 2.85 ms | 120 |
| Hollowcrown Keep | 85 | 16.90 ms | 11.47 ms | 2.97 ms | 113 |
| The Long Hall | 86 | 15.16 ms | 11.48 ms | 2.26 ms | 105 |
| Mirrormere | 92 | 12.96 ms | 10.57 ms | 2.54 ms | 102 |
| Chapel of the Last Lantern | 116 | 12.95 ms | 8.25 ms | 2.40 ms | 145 |
| Larkspur | 96 | 13.34 ms | 10.14 ms | 2.79 ms | 112 |
| Vantage City | 98 | 15.32 ms | 9.66 ms | 2.66 ms | 110 |
| Embermesa | 93 | 14.56 ms | 10.37 ms | 2.03 ms | 107 |
| The Verdance | 78 | 15.89 ms | 12.18 ms | 3.52 ms | 86 |
| The Frozen Vigil | 72 | 17.29 ms | 13.69 ms | 2.71 ms | 90 |
| The Shallow Sea | 108 | 12.86 ms | 8.97 ms | 1.66 ms | 121 |
| The Forsworn Span | 93 | 17.41 ms | 10.55 ms | 1.62 ms | 115 |
| The Vilemarch | 120 | 11.23 ms | 7.94 ms | 1.68 ms | 138 |
| The Everkiln | 117 | 12.37 ms | 8.00 ms | 1.69 ms | 132 |
| Openscape | 85 | 14.24 ms | 11.12 ms | 3.57 ms | 100 |
| The Windroad | 111 | 13.86 ms | 8.06 ms | 1.35 ms | 135 |
| The Violet Steppe | 90 | 15.28 ms | 10.74 ms | 1.66 ms | 115 |
| Blossom Vale | 65 | 20.37 ms | 15.00 ms | 1.76 ms | 97 |
| The Hillwalkers | 100 | 13.71 ms | 9.68 ms | 2.15 ms | 124 |
| Haywain | 76 | 17.40 ms | 12.85 ms | 2.55 ms | 105 |
| Paper Bark | 70 | 18.90 ms | 14.03 ms | 2.88 ms | 89 |
| Listening | 71 | 18.40 ms | 13.84 ms | 3.17 ms | 99 |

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

Hollowcrown's 99th percentile moves between 10.0 and 11.3 ms from run to run, so it is level with the start. `-- --bench=keep,wake` lists the slowest frames of the chapters named: what the scripts did, and how long the draw call took. Every so often one frame takes 25-63 ms. In the one caught since the draw call is timed, 22.9 of 25.3 ms were spent handing the picture to the card, with scripts, loading and the card's own work all ordinary, so the wait is outside the game (driver, Windows, or another program using the card; which one is not known). Hitches that were ours and are gone: first use of a building's collision (34 ms at the corner shop, now warmed while loading), creatures read from disk on approach (28 ms), a new material per lightning bolt (6 ms).

Same card on High in a slightly taller window (1920x1061, 5% more pixels, so not like for like with the table above). "Before" is with the second island and the city and castle variety; "now" adds the second island's creatures, stones and ground cover, six more house designs, and everything in `motion.gd`; the last of these cost 0-7%. Run in two halves of eight chapters:

| Chapter | fps before | fps now | 99th percentile now |
|---|---|---|---|
| Hearthwood | 121 | 116 | 11.1 ms |
| The Kneeling King | 141 | 137 | 10.2 ms |
| Hollowcrown Keep | 143 | 137 | 10.2 ms |
| The Long Hall | 117 | 114 | 11.5 ms |
| Mirrormere | 115 | 113 | 11.4 ms |
| Chapel of the Last Lantern | 185 | 169 | 8.8 ms |
| Larkspur | 153 | 143 | 9.4 ms |
| Vantage City | 122 | 120 | 11.8 ms |
| Embermesa | 152 | 142 | 8.9 ms |
| The Verdance | 103 | 99 | 12.2 ms |
| The Frozen Vigil | 122 | 113 | 10.8 ms |
| The Shallow Sea | 141 | 139 | 8.5 ms |
| The Forsworn Span | 162 | 163 | 8.7 ms |
| The Vilemarch | 224 | 184 | 7.7 ms |
| The Everkiln | 225 | 190 | 6.9 ms |
| Openscape | 137 | 128 | 9.9 ms |

Presets, GPU ms at 1920x1080 in five fixed views (forest wake, city road, jungle, the king from 50 m, open sea):

| Preset | wake | city | jungle | king | sea |
|---|---|---|---|---|---|
| Performance | 5.1 | 5.8 | 5.5 | 4.4 | 3.7 |
| Balanced (draws at 80% and upscales) | 7.0 | 6.5 | 8.7 | 5.9 | 6.2 |
| High | 8.7 | 10.1 | 9.9 | 7.2 | 8.6 |

An empty sky alone costs 2.4 ms on this card, so 300 fps (3.3 ms) on High at this size is out of reach here.

The RTX 4060 Ti figure (219 fps overall) is older than all of this and has not been taken again.

Where a frame goes on the 4050, measured by switching parts off (`costs=` in `tools/views.py`): sun shadows 1.6-4.4 ms, multisampling 0.6-1.0, grass 0.3-1.3, bloom 0.5, water 0.3-0.6. Halving the resolution saves only about 3 of 8-11 ms, so the rest is mostly geometry: about 2 million triangles and 1,500-2,200 draws in the heavy views.

Tried, and not worth repeating:
- Two shadow passes in place of four: 0.04-0.15 ms once the near one is long enough to look right.
- Distant tree models as shadow casters: about 0.2 ms, within noise.
- Ambient occlusion on High: 1.1-1.6 ms for no visible difference, because the models carry their own. Now Ultra only.
- Plain, uncut shadow casters for the kapok and fig: saved nothing and lost the dappled light.
- FSR 2 in place of FSR 1: little gain. Still there as the `@up` option of a view.

## Done on 2026-12-30
- **Far light** (`tools/farlight.py`, `far.gdshaderinc`): horizons baked for eight sun directions light and shade everything past the 220 m shadow maps, and give lakes a far shore to reflect.
- **Lakes**: wind lanes, shore reflections and roughness that survive distance.
- **Trees**: the dot pattern while changing detail is gone; a middle level of detail is built and in use.
- **Terrain**: keeps its grain past 28 m; snow lies along ledges; water stains only on steep rock; midday haze is thinner and bluer.
- **Steady frames**: crossing into a new area cost 23-29 ms in one frame. The world is now rescanned and released a little at a time (`stream()` in `world.gd`), and reflection shaders, once an 83 ms stall at the castle door, are built while loading.
- **Variety**: `CAST` in `layout.py` gives one placed role several models and keeps neighbours different. New: trees, shrubs, stones, 8 towers, 3 houses, 10 cars in 7 body types. Arches, hoodoos, crags and bluffs were rebuilt from layered stone (`weathered`, `wear` in `nature.py`).

- **Shading rate**: `rates.gd` runs `rates.glsl` on the finished picture and gives the card a map, one value per 16 pixel tile, of what may be shaded two or four pixels at a time next frame (variable rate shading). The limit per preset is in `Env.set_quality`; Ultra shades everything. In Godot 4.8 a map value of about .5 means pairs and 1 means fours; the documented 85/255 does nothing. Cut-out materials must follow `leaf.gdshader`: write .9 to alpha, and widen the cut-out when shaded coarsely, or black specks show when the camera turns.
- **Rooms you can enter**: `rooms.py` builds one lot (`lot_rooms`) with four open shops round a yard. `ROOMS` in `layout.py` says which lots it replaces; `indoors()` in `crowd.py` holds the seats, in the lot's own coordinates, so move furniture in both. `hall()` takes one band of wall at a time: openings above each other need two calls.
- **City and castle pieces**: `street.py` builds 13 kinds of city lot; walls, ramparts, wayshrines, mourners and paving come in several versions each.
- **Great things move** (`motion.gd`): light, sparks and rubble round the ring; the storm over the throne turns, flashes and strikes; the great cone erupts every 40 s; lights rise round the Elder and the ward of ice; sparks between pylons. Floating rocks drift by shader (`drift.gdshaderinc`) and hold still within 45 m, because their collision does not move.
- **The pod**: four sky-whales (`tools/leviathan.py`, 230 m the largest) swim a 6 km round in about six minutes, through the arch. `leviathan.gdshader` bends them; `Motion.place()` says where each is at any moment. `Motion.deck()` repeats the same bending on the processor so that the player can land, walk and be carried (`Player._carry()`): change one and change the other. They have a chapter in the film, whose camera path is worked out when it starts.
- **The arcade machines** (`game/scripts/arcade.gd`): four small games (a shooter, a road at dusk, falling stones, a duel) drawn as lines in one 480x392 SubViewport that is shown on whichever cabinet you stand at, through `crt.gdshader`. `tools/rooms.py` marks each cabinet with `play`, its game (A to D) and the way it faces. Nothing is drawn while nobody stands at one. Best scores go to `user://arcade.cfg`.
- **The mending** (`game/scripts/mending.gd`, `tools/notes.py`): the one quest. Five tuning forks (`NOTES`), one of them on the Sleepwalker's shoulders; waking one sends a light to the broken ring. With all five awake a gold light stands over the Last Anvil on the second island, and striking it plays a 29 s film in which the three missing spans come home. Townsfolk point to the forks still asleep (`Talk.notes`) and talk about the closed ring afterwards. Kept in `user://mending.cfg`; delete that file to start again.
- **Checks** run as four processes side by side: `--selftest --east`, `--selftest --west`, `--selftest --span` (the bridge) and `--selftest --wide`. Plain `--selftest` runs them one after the other.
- **The Sleepwalker** (`tools/wader.py`, `game/scripts/wader.gd`): a 150 m stone giant who wades a round off the south-east and east coasts, turning back short of the bridge to the Patchwork; he hurries while nobody is within 3 km. `Wader.pose(s)` works out all of him from one number, how far along he is: feet planted on the sea bed, legs by two-bone IK, arms and head late. His garden is a height grid (`game/world/wader.json`), and `Motion.deck()` calls him number 4 after the four whales. His wake is `churn()` in `water.gdshader`. The film's Shallow Sea chapter comes up as he passes, from `START`.
- **The sea-whale** surfaces three times, dives and breaches every 64 s in whichever of six deep places (`DEEP`) is nearest. The film's Shallow Sea chapter comes up for air as it leaps.
- **Particles** made by `Fx.burst` used to ignore their size and draw a metre wide. They now keep it, so sizes are true metres.
- **Haze** thins as the camera climbs from 110 to 430 m.
- **Larkspur's pavement** is one model (`larkwalk`) laid from `common.larkruns()`.
- **Haze**: far peaks towards the sun were brighter than the sky behind them; the sky now takes the same scattered light.
- **Second island**: see below.

## Townsfolk

4,100 people in the city, Larkspur and the castle ward, and more in every town of the wide world. Three pieces:
- `tools/people.py` (run inside Blender: `blender -b --factory-startup --python people.py`) models 27 figures, near and far, into `game/models/people.bin`. Cloth, hair and skin are left undyed and coloured per person.
- `tools/crowd.py` (after `layout.py`) cuts every block at body height into a plan of what is in the way, seats people on benches, stools and picnic tables, puts sellers behind stalls and guards at gates, then routes closed walking loops round all of it. Output `game/world/crowd.bin`.
- `shaders/people.gdshader` does the walking: path, gait, talking hands, heads that turn to you, stepping aside. There are no skeletons. `scripts/people.gd` only decides who is near enough to draw, about 0.7 ms every two seconds. Fewer are out at night and in rain.

E beside someone makes them speak (`talk.gd`): remarks by place and trade, or directions to a landmark not yet found, worked out from where they stand. There is a murmur where people are thick.

Cost on the 4050: 0.2-0.5 ms where they are thickest. Views take `folk: [x, y, z, pose, from, to]` to line figures up.

## The wide world
Asked for by the owner: a first target of Oklahoma's size (about 181,000 km2), and in the full game a great many zones.
- **A new zone is one line** in `tools/zones.py`: name, line of verse, where (km east, km south of the origin), shape of the land (height, rise, ridged, rough, stepped, duned), colours (grass, soil, rock, leaves), how much grows, how much is wood, snow line, trees, low plants and rocks by model name, air (haze, weathers), landmarks. Run it with Blender's Python (5 s), import, done. It prints the area, and any model name that does not exist.
- `land.bin` holds kilometre maps (512 x 512). `land.glsl` turns them into seven toroidal levels of 1024 x 1024 heights (2, 4 ... 128 m a sample), and a second pass into hill shadow and open sky. `land.gd` refills a level when the eye has moved 32 of its cells, one a frame, and reads levels 0, 2 and 5 back so that the processor knows the ground (`Land.height`); `World.height` asks it for everything outside the islands' map.
- **Origin.** A true position is the local one plus `Land.org` (`land_f.xy` in the shaders). Past 21 km the traveller is moved back to 12-20 km from the local middle, never nearer, so that the islands' own things are out of sight. `Player.moved` and `Wilds.moved` shift what has to move. Every texture and noise in the wide world repeats in 8192 m, and `org` changes only in steps of that, so nothing shows. Keep new frequencies to whole multiples of 1/8192.
- `away(p)` in the shaders and `Land.away` say whether a place is outside the islands. Terrain, grass, pebbles, water, snow line and far shadow each have a branch for it.
- `wilds.gd` sows 128 m squares on worker threads from integer hashes and hands them to `World`'s own streaming, so trees get their levels of detail, shadows and collision for nothing. Trees further off are `imp` models by the 512 m square. `wooded()` repeats the sums in `terrain.gdshader`: change both.
- Landmarks stand on the flattest ground within 540 m of the zone's middle (`Wilds.seat`). Views: `wide: [km, km, m up]`, `zone: [index, metres off, metres up]`.
- `--selftest --wide` needs a graphics card, so it runs without `--headless`.
- Not there yet: rivers run at sea level only.

### Towns and roads
- **`tools/ways.py`** chooses the places, routes the roads and writes `ways.json` (towns, fields, the way of building of each zone) and `ways.bin` (points of road). It asks the game's own ground for heights through `game/tools/ground_query.gd`; `path.c` finds the cheapest road, and later roads fall in with earlier ones. A point is x, height, z, half width: width 0 ends a run, below 0 is a bridge from there to the next point.
- **`land.glsl`** cuts them in (`graded`): roads, fields (short, wide, level roads), towns (width 1000 + radius) and wonders (3000 + radius, level but not painted).
- **`ways.gd`** answers questions about roads and says what stands beside each piece of one (`spots`). **`towns.gd`** lays a town out (`plan`: a street through a square, `s` along and `c` across), peoples it (`souls`), farms round it (`fields`) and does the putting up and taking down for towns, road pieces and wonders alike. `POOL` is how many of each at once.
- Pieces by first letters: `hm_`, `hs_` houses by way of building; `tk_` gates, stalls and square furniture; `fa_` farm; `br_<way>` one 32 m bridge span each, `br_end`; `wy_` roadside; `wo_` wonders. A new piece needs only its model and a line where it is chosen. Fronts face +z, 4 m of foundation below y = 0.
- **People** in towns are guests in the city's crowd (`people.gd`, `guests`): rows of paths and people for up to three towns at once.
- **Wonders**: `tools/finds.py` picks level ground that shows them, never two of a kind close together. `finds.gd` has their names and what is said of them. Those seen are kept in `user://settings.cfg` and marked on the chart.
- **Standing on ships** (`ships.gd`, `player.gd` `_carry`, `board`; checks: `-- --selftest --sails`): every hull near by gets the solid shape of its own model, and the hero is moved by whatever the deck under them moved (`deck` < 100 is a whale, ≥ 100 a ship, odd numbers the ship's cradle). Moored airships and the two Round Ferries let a cradle down and take it up again (`lowered`), from the clock, so it is the same for everyone. The ferry's stop is `STOP`; what stands there is placed with `stop(x, z)`, in the ship's own measure.
- **The map** (`atlas.gd`, its three leaves drawn in `ui.gd`; checks: `-- --selftest --atlas`): a window of its own, outside `panels`, and `ui_open` stays false while it is up. A leaf is one sheet that is scaled; marks are drawn at `am(x, z)` on a layer with the opposite scale, so that they keep their size. Two things cost an hour: a Control is left out of the picture when its *own rectangle* is out of the window, whatever it draws, so the layer has to have a size; and one drawing of some 300,000 points was silently not drawn (now about 33,000).
- **Ships** (`ships.gd`, `tools/lanes.py`): rings round the coast, lines between towns in the air, one moored over each zone's first town. **Animals** (`beasts.gd`, `tools/beasts.py`, `beasts.gdshader`): herds by the 512 m square, by zone (`HOMES`); they graze, wander and run from you. Hillwalkers (`GIANTS`) move by the clock.
- **Sound** by zone: `env.gd` chooses the tune by the zone's way of building, the town tune in a square.
- Order after a change to the land: `zones.py`, `ways.py`, `finds.py`, `stairs.py`, `harbours.py`, `lanes.py`, `finds.py more`, `greats.py`, `stronghold.py`, `places.py`, `vistas.py` (never two at once: they ask the same game for heights), then the seats (delete `world/seats.json`, run `tools/win/rides.sh seats`), import. After a change to the islands' layout: `tools/win/world.sh`. Then `surrounds.py` and `precincts.py`.

### Working with Astra
Some models are made by a second agent through the Codex command line, outside this repository: a job folder holds a copy of the kit, a guide, a brief and a Blender it may use, and it looks at its own pictures. What comes back is a generator module and `.glb` files, copied into `tools/` and `game/models/` once looked at in the game. What works: one theme a job, ten to fourteen pieces, a second round with a short `FEEDBACK.md` (it takes blunt criticism well), exact sizes and triangle limits, what each piece is for, and what it must not touch. Check in the game at once for things sunk in the ground, floors hidden by grass and pieces that do not meet the wall.

### Views
`tools/views.json` places a camera with one of: `pos`, `wide` [km, km, m up], `zone`, `find`, `town` [name, m along the street, m across, m up], `road` [point number, m along, m sideways, m up], `spot` [model, start piece, distance, height], `ship` ["sea", "air" or "moor", number, distance, height], `herd` [kind, zone, number, distance, height], `wonder` [kind, number, distance, height], `hold` [x, y, z] in the fortress's own measure, `six` [place, x, y, z] likewise, `vista` [kind, number, distance, height], `crag`, `grove`, `camp`, `deep`, `beyond` (a hidden place). `w` is a weather by name. Who is in it: `hero` with `mount`, `mt` (which of the ten), `steed` (a befriended animal), `arm`, `wear`, `pet`, `keeper`, `small` [kind, seconds since startled or -1]. What is open: `ui`, `panel`. `pos` is always needed, `[0, 0, 0]` with the others. In a `zone` view give the metres up, or the camera may stand in the ground.

Smaller things beside the landmarks (mills, a lighthouse, a chapel) are in `tools/wide.py`; what stands where is `LM` and `MARK` in `zones.py`. Things to come across are `SITES` and `FIND` there. When `land.org` is not nought, `main._abroad` and `World.abroad` take the islands' things out of the picture.

## The night to 2027-01-01
The owner's word: "just exploration and immersion. No gameplay, yet. We are just making a world that's worth exploring just for the sake of taking it in." Keeping track of places is fine. Inspiration may come straight from any RuneScape area, any World of Warcraft zone and any Overwatch map: a wink, always with designs and names of our own.
- **No game in normal play** (`play.gd`). `Play.game` is true only with `-- --game`, in the checks (`--selftest`) and for pictures; `--world` makes a check run without it. Everything that fights, asks, trades, rewards or levels up looks at it; the code is all kept. Without it: lamps burn with nobody round them, the great ones stand and turn their heads, the Stillwatch is empty and open, the places under the ground are lit and have no gates, J lists places found, and the First Lamp always stands. `rides.sh quiet --world` proves it. **New systems must ask `Play.game` before they ask anything of the traveller.**
- **The Patchwork** (`tools/patchwork.py`, `world/patchwork.json`, `patch_map.png`, `gates.gd`, `tools/gatepics.py`): a third island south of the first. Its squares borrow zone, ground and plants of each country; the road visits all thirty-two. A door stands in each square and its twin in the country itself, and the picture seen through a door is a real one. Order: after everything else in the wide world's data (needs `GODOT` set), then `gatepics.py`, which has to be repeated when the look of a country changes. `rides.sh gates` walks through doors both ways and looks for gaps in the bridge.
- **Map** (`ui.gd`): three pages; unseen wonders are faint marks; M opens the page for where one is.
- **Nothing changes as one walks up to it** (or much less). `rides.sh lods` measures, for every model, colour and covered area of each plainer shape against the richer one at the distance where they change places, and writes `lods.json`. `tools/match.py lods.json` turns that into `world/matched.json`, and `import_model.gd` applies it to vertex colours and the size of leaf cards on import. Before: 138 of 482 far shapes more than a quarter off in some colour; after two rounds 5. A third was applied since. Do it again after making new models. The `animation/fps` in a model's `.import` counts up only so that Godot imports it again.
- Richer shapes and trim melt away (`VISIBILITY_RANGE_FADE_SELF`) in front of the plainer one; what arrives late fades in (`World._arrive`, `_come`), unless `calm_in`. `rides.sh pops` stops dead after a gallop, a flight and a fast flight and compares with the same view four seconds later.
- **The film** (`tour.gd`): while it plays `World.far_sight(1.5)` keeps every richer shape one and a half times as far; `_rehearse()` flies each stop once behind the black, so that models are loaded and shaders built, and waits for all queues. Costs 0.3 to 1.5 s a stop. `QUIET` holds the stops that took the place of the fights; `stand` is a portrait of a great one, `under` three looks at a deep, `site = ["spot", ...]` and `["door", country, side]` are new kinds of place. The benchmark uses none of this and leaves the new stops out, so that its figures stay comparable.

- **People** (`tools/people.py`): cloth is a dense sheet with folds worked into it (`cloth`, `f_arm`, `f_leg`, `f_body`: few folds and big ones, or the mesh cannot draw them), skirts are one surface that borders follow (`surf`), and most wear a second layer: `vest`, `plate`, `mantle`, `bib` in `trims`. `people.bin` and `beasts.bin` share one form, written and read by `tools/meshbin.py` and read in the game by `People.load_meshes` and `_mesh`: change them together and rewrite **both** files. `--rides` and the long selftest check that every figure and animal still has its own shape. `person()` still makes the far figure from the same lines.
- **Round things are round**: `kit.loft` turns any circle of 9 to 19 sides between 7 cm and 1.15 m into 24 to 40, smooth about the axis and sharp where the profile bends. Modules that set `CRISP=False` do their own.
- **Ground round sites and roads** (`graded` in `land.glsl`): everything near a place has its say by nearness, in no order, so that two sites or two turns of a road lean into one another. Before, the last in a list that differs from block to block won, and steep hillsides ended in walls. Cuts may reach 158 m back, banks only 62 m, or they bury bridges. `ways.gd within()` must hand over what lies that far outside a tile.
- **The corners of the Patchwork** (`tools/corners.py`, `world/corners.json`, `corners.gd`): one small place in every square, composed only from models that existed already; a path leads to each from the Thread, and `ways.gd` levels the ground and treads the yard. To add or change one, edit the list in `corners.py` (+z looks at the road) and run it after `patchwork.py`; `rides.sh corners` walks to all of them. They stand on the third map page and in the book (J).
- **The trails of the first two islands** (`tools/nooks.py`, `world/nooks.json`, `nookware.py`): 33 small places off the roads, and about 16 km of trodden trail from the roads to every one of them. `nooks.py` picks gentle ground near each spot asked for, levels a yard, finds the easiest way on foot, cuts a bed for it (never steeper than .38, each trail starting at the level of the one it leaves), treads it into `cover*_b`, takes out what grew in the way and plants round each yard. It changes `height*.bin`, `instances.bin` and `world.json` in place, so run it from the versions in git, after `layout.py`; `.cache/nooks_base.npz` is the ground before it (delete after a `--reshape`). `corners.gd` stands them up (`main.nooks`, `isle = true`); `UI.LAND` takes them in, so they are announced, inked on the map, counted and pointed at like any landmark. Every random choice is thrown per place, so one can be moved without moving the rest. `-- --selftest --trails` walks all of it on foot; run it after any change there, it found a dozen ledges that looked fine from above.
- **Trees**: thick wood is rounded between its ridges close to (`sweep()` in `flora.py`, `flora2.py`), and each crown has a `heart()` of dark leaf sprays round a small core, where there used to be a bare lump.
- **Order after a rebuild of the two islands**: `layout.py`, `nooks.py`, `thin.py`, `crowd.py`, `nookfolk.py`, `soften.py`, `fill.py`, far light.
- **No knife edges in the meadow** (`tools/soften.py`): single points of the two-metre land grid that stood a metre or more out of a gentle slope are filed down and what stands there goes with them. Cliffs, pinnacles over four metres, roads, trails, yards, the castle, the city and everything molten are left alone. Checking at random found them, not the picked views: `_tools/randviews.py` (not in the repository) draws sixteen random places to stand; do that often.
- **The open ground of the second island** (`tools/fill.py`): small compositions (thicket, ridge, seam, grove, remains; pipes, grove, vents, fallen) of what already grew there, wherever one would otherwise cross a hundred metres of nothing. Its pieces are the last in `instances.bin`; `world.json` `fill` says where they begin, so it can be run again. `--off` takes them out.
- **Fel crystals, the great skull and the spine** (`shaft`, `skull`, `bones` in `tools/legion.py`): crystals are dark at the root and carry the light in their edges; the skull is one surface found by feeling inward along rays from the middle of the head, which suits any carved thing that has a middle.
- **Landmarks mended**: Stormcrown's pillars stand in a basalt causeway one can climb (`causeway` in `marks.py`), Goldenmere's reaper has moss that lies on the stone, and Windmother's streamers are flat torn cloth (`pennant` in `marks4.py`).
- **The two dragons** have a stop of their own on the tour (`n_two`, after Blossom Vale; `cue`, `_shot` in `drakes.gd`): they live over the Five Fingers, 19 km from where Blossom Vale is filmed.
- **Leaves and blocks**: where the picture is shaded by blocks (`rates.glsl`), a shader that cuts holes must cover every pixel its depth pass kept, or the rest stays black. `farleaf` lacked the line `leaf` has for it, and distant woods went black in squares at low sun.
- **Rock of the wide world** (`blocks` in `terrain.gdshader`): long leaning beds, cut in space and not on a plane, so they fit any slope; some have come apart. Before, slopes were smooth as clay. Outcrops are of the country's own stone (`STONE` in `zones.py`), where five mountain countries had the first island's sandstone.
- **Shade on dark ground** (`dim` in `env.gd`): at low sun the sky's light is raised where the soil is dark, and contrast lowered, or the shade of Thornwick and Emberfall is cut off at black.
- **The Patchwork's seams** wander (`lcu` in `common.gdshaderinc`, `bend` in `wilds.gd`: the same sums in both). The numbers were searched for so that every door still stands in its own country.

## Things to do: which script owns what
Each system is one script with its tables at the top, so that adding to it is adding a line. Each keeps its own file in the player's folder; delete the file to start again.

| Script | What | Kept in |
|---|---|---|
| `fray.gd`, `foe.gd` | Fighting. `Foe.KIND` is one line a foe: health, pace, reach, parts and moves (how, warning, blow, recovery, reach, width, harm); `fam` says which of five bodies it moves like. `Fray.LIVES` says who stands in which country and how hard they are, `OLD` the lamps on the two islands and their lords | `lamps.cfg` |
| `keeper.gd` | the last lamplighter, on the longest road near you by night | |
| `deep.gd`, `tools/deeps.py`, `tools/stairs.py` | six places under the ground (`PLACES`; the later three in `tools/deeps2.py`, masters in `tools/bosses2.py`): five rooms in a row, hung 3 km up in the air above their stair | `wear.cfg` |
| `elsewhere.gd`, `tools/hidden.py` | eight places behind the forty lone doors, each with a sky and a gift of its own | `letters.cfg` |
| `errand.gd` | an errand at every country's landmark | `errands.cfg` |
| `hold.gd`, `quarters.gd`, `vistas.gd`, `champs.gd`, `greats.gd`, `tales.gd`, `loose.gd` | see the day of 2026-12-31 | `hold.cfg`, `places.cfg`, `vistas.cfg`, `greats.cfg`, `tales.cfg` |
| `letters.gd` | letters between towns; also friends among the animals and gifts | `letters.cfg` |
| `trade.gd` | smiths, cooks and merchants; the satchel | `trade.cfg` |
| `skills.gd` | fourteen skills to level 60 and what each is good for | `skills.cfg` |
| `wear.gd`, `tools/wear.py`, `tools/armour.py` | six places on the body, and the wardrobe itself (O) with four tabs | `wear.cfg` |
| `pets.gd`, `stable.gd`, `armoury.gd` | 27 companions, 11 mounts, 19 weapons (`tools/pets.py`, `bosses2.py`, `mounts.py`, `arms.py`, `trophies.py`) | `pets.cfg`, `stable.cfg`, `arms.cfg` |
| `book.gd` | the lamplight book (J), pillars of light over lit lamps, and when everything is done | `book.cfg` |
| `lamp.gd`, `tools/firstlamp.py` | the ending: the First Lamp rises between the islands. Its film is the `z_*` chapters in `tour.gd` | `book.cfg` |
| `beasts.gd`, `tools/beasts.py` | sixteen kinds of herds in one file, `beasts.bin`; `HOMES` by country, `STEEDS` are those that carry you | |
| `small.gd`, `tools/small2.py`, `tools/small.py`, `small.gdshader` | twenty-eight kinds of small life by 34 m squares; the shader does all the moving, the script only says who was startled and when | |

Other things made in the same night: every country's own rock (`tools/outcrops.py`, `Wilds.STONE`; crags can be climbed), plants (`tools/flora.py`) and sky (`env.gd`); 32 landmarks with names (`tools/marks.py` to `marks4.py`, places in `world/seats.json`); great buildings with furnished halls (`tools/great.py`, `roomkit.py`, `halls.py`); harbours; a new hero (since replaced, see above; the `hero()` in `creatures.py` is older still, do not run it).

**New models: three things to check at once.**
1. `tools/paint.py PREFIX` if a module was written outside this project: texture layer 0 means *grass* here, and a model that names no layer comes out hairy and green.
2. `tools/outward.py` (add `--fix`): triangles of a collision shape that face inwards let the hero fall through from outside. It reads every model in a minute.
3. `tools/icons.py -- wr|sk|kp|pt|mt|we|be` for its picture in the wardrobe.

## The second island
- World x runs from -6144 to 2048. The second tile is centred on x = -4096 and joined to the first at load into one 2:1 map (`NW`, `X0` in `world.gd`; `muv()` in the shaders).
- Its own coordinates (x + 6144) are used throughout `common.py` (`SITES2`, `ROADS2`), `vile.py` and `west.py`.
- The bridge line is `span(s)` in `common.py`: 2 km of climb, two turns down round `COIL`, through its middle 8 m above the sea, two turns up on the other strand of the same coil (it is the first half turned by 180 degrees), 2 km on. 7.03 km of road, never steeper than 9.6%, at least 30 m between one level and the next. `west.py` writes it to `world/span.json` for the checks. In the coil every length is the same curve, so `span_hc_*` and `span_fc_*` are placed by turning them.
- The second tile is `GAP` metres further west than its own width: `GAP` in `common.py` and in `world.gd`. `world.gd` joins the tiles into one height map and fills the sea bed between. The shaders have the resulting map width written in (`muv` in `common.gdshaderinc`, `gh` in `life.gd`), and places on the second island are world coordinates in `ui.gd`, `motion.gd`, `fiends.gd`, `life.gd`, `gather.gd`, `mending.gd` and `selftest.gd`.
- Fel turns to fire where `x + 4096 + .22 z < -300`. The same test is in `env.gd`, `terrain.gdshader`, `flame.gdshader` and `life.gd`.
- Roads are graded to about 1 in 4. `world/roads.json` is written only for the checks, which ride them.
- Material kind `e` (`energy.gdshader`) is flowing light; UV.y runs along the flow.
- Creatures (`fiends.py`, `fiends.gd`, poses in `rig.gd`): 22 wardens, hounds and slags patrol the roads, stop within 14 m and watch. These do not attack; the demons and elementals that do stand round the dead lamps (`Fray.OLD`). Five drakes fly fixed rings on the griffin's skeleton. The lord of the Unmade Throne is loose plates until someone is inside with him; the lord of the lava lake (`cinder`, `LAKE` in `fiends.gd`) rises when someone comes within 105 m.
- Story stones: placed in `west.py`, positions in `world/tales.json`, words in `TALES` in `ui.gd`. Gathering there: `ore_fel`, `ore_heart`, `fish_vile`.
- Loose stones (`pebble.gdshader`, `stones` in `world.gd`) and the west branch of `grass.gdshader` cover the ground; 0.3 to 1.5 ms.
- After changing only this half: `west.py`, then an import. After reshaping its land: `vile.py --reshape`, `layout.py`, both `farlight.py` runs, `flight.py`.

## Known problems, in order
1. Speed, above. The largest lever left is geometry: fewer draws, and shadow casters.
2. Towns of one way of building share a few dozen pieces, and 28 homes stand behind all their doors.
3. City lots that can be entered are the same four rooms; the shops sell nothing.
4. `hm_kiln_00` and `_01` have doors and windows hidden in their walls.
5. Nights in the west and Emberfall's ground at dusk are rather dark.
6. A few road pieces in steep country cut or bank harshly.
7. `tools/impostors.py` and `game/tools/bake_impostors.gd` have never been run. The far tree models do the job for now.

## Traps
- **Do not pass `--reshape` to `terrain.py` casually.** Another compiler grows slightly different land (up to 21.75 m), and everything is placed on it. Without the flag the committed height map is kept.
- After `layout.py`, run `farlight.py` and `flight.py` (they can run together), then Godot `--headless --import`, then the checks.
- A tower variant must fit the footprint of the one it stands in for, or it blocks the street; the +300% horse check catches this.
- Glass (`glassdark`) tinted full white is drawn as glacier ice.
- In `water.gdshader`, never blend a texture scale by depth or distance: coordinates are hundreds of metres long and the pattern curls.
- Anything drawn as one mesh over the whole world needs a bounding box that covers both islands, or it vanishes when the first is out of view.
- The eruption's curve `blast()` exists three times: `motion.gd`, `ash.gdshader`, `fountain.gdshader`. So does its 40 s beat.
- Never blend two sets of texture coordinates (as with a triplanar choice): blend two samples. The green channel of `noise_tex` is cellular and shows as ovals.
- In GDScript, `if a: if b: x` on one line followed by `elif` attaches the `elif` to the inner `if`. That once stopped the world loading, and the benchmark looked wonderful.
- `layout.py` swaps in tower variants (`CAST`) after placing them. Anything fixed to a tower's wall must be placed after that, against the wall that is really there (`foot`).
- `World.wilds` is null on the home islands until the wide world is near. Anything that belongs to the player must not wait for it: the animal one rode was invisible there for a night.
- A picture (`--shots`) takes its own short way to pose the hero. When something looks wrong only in pictures, compare `main.place()` with `Player._process`.
- A new `class_name` is unknown to other scripts until the project has been imported once.
- Comments in `env.gd` one-liners swallow the rest of the line.

## The evening of 2027-01-01
- **Caves.** `tools/cavelist.py` says where each one runs (ways as points with a width and a height, rooms, shafts, pools, mouths); `tools/caves.py` carves them as a distance field (surface nets, half-metre cells, eight processes) into `world/caves/NAME.bin`; `caves.py join` takes seconds and writes `world/caves.json`: which instances of the island stand in the way (row numbers of `instances.bin`, so **join again after the islands are rebuilt**), and what stands inside (`tools/cavedress.py`, models `tools/cavekit.py`). In the game: `caves.gd`, `cave.gdshader`, `cavewater.gdshader`. The land is cut by two 4x4 globals, `hole_a` and `hole_b` (`hol()` in `ground.gdshaderinc`), so at most eight openings are cut at once, and `World._ground_of` is NAN over them. `env.gloom` is how far from daylight one is. A new piece with a solid shape keeps its own width away from the path (`wide()` in `cavedress.py`).
- **Zoom.** `reach()` in `player.gd` says how far back the eye may go: 45 m on foot, 70 on the griffin, 140 aboard a ship, 220 on a sky-whale. Past 20 m aboard, the ship no longer stops the eye and `_clear_of()` keeps it outside her.
- **Wind.** Nothing may be moved by `wind*TIME`. The wind changes, so the product leaps, and further the longer one has played: after half an hour the gusts over the grass ran some fifty times too fast. Use the global `gale`, which is the wind added up (`x`, `y` by the second; `z`, `w` by the sky's clock). The first check of `--selftest --east` looks for it.
- **People come and go by degrees.** `people.gd` has four levels (`BAND`): the full figure to 25 m, a simple one with a shadow to 45, without to 100, and the plainest (made when the game starts) to 470, which stands still and is laid out once for every 256 m square. Each dissolves into the next over a few metres, so nobody appears at one step. The simple figure throws the shadow for the full one as well.
- **Caves of the wide world.** Six more, in `cavelist.py` with a country instead of a place. `tools/hollows.py find` looks for a hillside with a clear front for each and saves the ground round it (`hollow_*.npy`, `hollows.json`); after that they are carved like the others. Walk them in a window (`rides.sh caves --only=ID`): without a graphics card the far ground is only known coarsely and sinks into the cave. Run `hollows.py find` after anything that moves landmarks.
- **Landmarks sit in the ground.** `tools/settle.py` banks the land up round what stood on a step or over a gap. It does nothing the second time; to run it again, first take `instances.bin`, `height.bin` and `world.json` back from git.
- **The brook above the Verdance falls** is `_brook()` in `main.gd` with `brook.gdshader`; `World.tarn()` says how high its water stands, for swimming.
- **Sky-whales look at you.** The eye is painted by `leviathan.gdshader` (`eye`): it wanders, follows whoever is near, and blinks.
- **Bends in bridges.** `towns.gd` `stretch()` lays a run of spans at a time and puts a bastion (`br_turn`, `tools/bridges4.py`) at every bend over 4 degrees and a leg (`br_leg`) under it where the drop is deep. `tools/spiral.py` laid the climb to the Patchwork afresh: run it after `patchwork.py`.
- **The quarrel on the Forsworn Span.** `quarrel.gd`, with its line in `world/quarrel.json` (`tools/quarrel.py`). `world/span.json` is something else: the route the checks walk. Every fourteen seconds a wave sets out from each end, seven seconds apart; everything is worked out from one clock, so a view with a `clock` always shows the same moment.
- **Alongside a ship.** On the griffin one is carried by any ship within 11 m of any part of her (`ROUND` in `ships.gd`), under a wing, over the mast or astern; on foot, by any part of an airship one stands on. The `sails` ride checks five such places.

### The painterly light, and other things of the night of 1 January
- **Everything alive is lit in two planes** (`game/shaders/cel.gdshaderinc`, included by the shaders of people, animals, drakes and whales, and by `living.gdshader`, which `rig.gd` gives the hero and mounts): a light side, a shaded side, a short rich band between them, a thin rim towards the sun. No ink lines. The global `cel` (0 to 1) fades it out. A local name inside `light()` must not equal a uniform of the shader that includes the file: it then fails to compile and only says so in the log.
- **Energy** (`energy.gdshader`, `quarrel.gd`): the global `war` is where the two sides of the bridge stand; the veins in the deck and the streams above it surge together because both read it.
- **Caves**: each piece has its own body, and collision is only put up within 260 m. One body with many shapes is rebuilt with every shape added, 15 ms each time.
- **Animals** dissolve from one shape into the next over five metres (`band` in `beasts.gdshader`), and out at the end.
- **Woods far off throw a shade** (`treeshade.gdshader`, `World.shaded()`): a flat piece on the ground per tree, from where the shadow maps end to 2.6 km. Far crowns keep their own insides dark, and far grass has tussocks.

## Engine question
Staying on Godot is the decision for this laptop (6 GB of video memory, 16 GB of RAM). Before any move to Unreal, rebuild one small area there (lake and castle approach) on a stronger PC and compare the two side by side on the same card. This needs the owner's go-ahead.
- Quixel Megascans under the Fab Standard License can apparently be used in any engine, but raw files may not be redistributed, so they must not be committed to this public repository. Check the current licence.
- Poly Haven is CC0: free to use and commit. Its API has separate terms.

## Setting up elsewhere
See the Windows section of `README.md`. `.cache/` is scratch and is not in git. The `d_*` views in `tools/views.json` are the distance test set, `cars1` and `cars2` the street close-ups.
