class_name Wilds extends Node3D
## What grows and stands in the wide world. Squares of 128 m are sown by worker threads from the zone's own list (tools/zones.py), always the same way for the same place, and handed
## to World as if they had been laid out by hand: it gives them their levels of detail, their shadows and something to bump into. Whole woods further off are one flat card a tree.
const T := 128
const R := 5 # squares each way
const TS := 380 # things in a square, at most
const GS := 28 # kinds of thing in a square, at most
const FT := 512
const FR := 6
var w: World; var land: Land
var base_i := 0; var base_g := 0
var free_: Array[int] = []
var tiles := {} # true square -> [slot, [groups], local square]
var woods := {} # true 512 m square -> [[mm, rid], ..., where]
var asked := {}; var asked_w := {}
var done: Array = []; var mx := Mutex.new()
var idx := {}
var nz: PackedByteArray; var nn := 0; var nc := 4
var towns: Towns
var marks := [] # [zone, state, groups]
var mark_i := 0; var mark_g := 0
const MS := 96
const CS := 4096 # one place to come across in every square of this size
const GIRTH := {titan = 2.6, fen = .9, ochre = .8, cinder = 1., hollow = .7, dusk = .6, wraith = .5, ember = .5, thorn = .8, golden = .7, lion = 2.4, crown = 1.6, jade = 1.9, amber = 1., fold = 1.1, fjord = .7, last = .7}
const PM := 12 # pieces of one, at most
const SL := 9 # of them at a time
var site_i := 0; var site_g := 0; var sites := {}; var free_s: Array[int] = [] # square -> [slot, [[id, group, body]...], [lamps], [flames]]; empty where nothing will stand
var fires := MultiMesh.new(); var fire_n := MultiMeshInstance3D.new()

func setup(world: World, l: Land) -> void:
	w = world; land = l
	var own: Array = land.own_models.duplicate() # of every rock there are three great formations and two boulders (tools/outcrops.py)
	for q in land.own_models:
		if q.begins_with("st_"): for e in {a = ["d", "e"], b = ["f"], c = []}[q[-1]]: if ResourceLoader.exists("res://models/%s.glb" % (q.trim_suffix(q[-1]) + e)): own.append(q.trim_suffix(q[-1]) + e)
	for q in own:
		w.load_asset(q)
		if q.begins_with("st_"): # the rock of a country: a great formation, something to hide behind, and what lies about
			var k: String = {d = "a", e = "a", f = "b"}.get((q as String)[-1], (q as String)[-1]); if k == "a" and w.lib[q].imp == null: w.lib[q].imp = w.lib[q].far
			w.assets.append({name = q, cell = 96 if k != "c" else 48, view = {a = 2600, b = 460, c = 80}[k], far = {a = 190, b = 60, c = 26}[k], imp = 420 if k == "a" else 0, r = 0, col = "mesh" if k != "c" else "", g = "", shadow = 1 if k != "c" else 0}); continue
		if q.begins_with("fl_"):
			var tree: bool = q.ends_with("_a"); w.assets.append({name = q, cell = 96 if tree else 48, view = 2600 if tree else 95, far = 70 if tree else 34, imp = 240 if tree else 0, r = GIRTH.get(q.get_slice("_", 1), .35) if tree else 0, col = "r" if tree else "", g = "wood" if tree else "", shadow = 1}); continue
		w.assets.append({name = q, cell = 4096 if not q.begins_with("wd_shard") else 96, view = 5200 if not q.begins_with("wd_shard") else 900, far = 0, imp = 0, r = 0, col = "mesh" if w.lib[q].shapes.size() else "", g = "", shadow = 1})
	for i in w.assets.size():
		idx[w.assets[i].name] = i; if (w.assets[i].name as String).begins_with("kapok"): w.assets[i].g = "wood"
	var im: Image = (load("res://textures/noise.png") as Texture2D).get_image()
	if im.is_compressed(): im.decompress()
	im.clear_mipmaps(); im.convert(Image.FORMAT_RGBA8); nz = im.get_data(); nn = im.get_width()
	var many := (2 * R + 3) * (2 * R + 3); base_i = w.inst_asset.size(); base_g = w.groups.size(); mark_i = base_i + many * TS; mark_g = base_g + many * GS
	site_i = mark_i + MS; var ni := site_i + SL * PM; w.inst.resize(ni * 8); w.inst_asset.resize(ni); w.inst_group.resize(ni)
	for s in many: free_.append(s)
	for g in many * GS: w.groups.append([0, base_i, 0])
	for z in land.zones.size():
		for q in land.zones[z].mark: if idx.has(q[0]): marks.append([z, q, w.groups.size(), mark_i + marks.size(), false]); w.groups.append([idx[q[0]], mark_i + marks.size() - 1, 0])
	site_g = w.groups.size()
	for q in SL * PM: w.groups.append([0, base_i, 0])
	for q in SL: free_s.append(q)
	fires.transform_format = MultiMesh.TRANSFORM_3D; fires.use_custom_data = true; var qm := QuadMesh.new(); qm.center_offset = Vector3(0, .5, 0); fires.mesh = qm; fires.instance_count = 32; fires.visible_instance_count = 0; fire_n.multimesh = fires; fire_n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; fire_n.custom_aabb = AABB(Vector3(-30000, -500, -30000), Vector3(60000, 5000, 60000)); add_child(fire_n)
	for q in Finds.all: if q[0] == "mark": seats[int(q[1])] = Vector2(q[2], q[3])
	towns = Towns.new(); add_child(towns); towns.setup(world, l, self)
	if not w.reach_.is_empty(): w.reach_.resize(w.groups.size()); w.leaves_.resize(w.groups.size())

static func hs(x: int, y: int, s: int) -> int:
	var h := (x * 0x9E3779B1 ^ y * 0x85EBCA77 ^ s * 0xC2B2AE3D) & 0xFFFFFFFF; h ^= h >> 15; h = h * 0x2C1B3C6D & 0xFFFFFFFF; h ^= h >> 12; h = h * 0x297A2D39 & 0xFFFFFFFF; return h ^ h >> 15
func noise(u: float, v: float) -> float: # the red of noise_tex, as the shaders read it
	u = (u - floorf(u)) * nn - .5; v = (v - floorf(v)) * nn - .5; var i := floori(u); var j := floori(v); var f := u - i; var g := v - j; var m := nn - 1; var a := (j & m) * nn; var b := (j + 1 & m) * nn; var c := i & m; var d := i + 1 & m
	return lerpf(lerpf(nz[(a + c) * 4], nz[(a + d) * 4], f), lerpf(nz[(b + c) * 4], nz[(b + d) * 4], f), g) / 255.
const K := 1. / 8192.
const VEIN := {"Emberfall": "ore_ember", "Cinder Barrens": "ore_ember", "Ochre Reach": "ore_ember", "Suncradle": "ore_ember", "Ironmoor": "ore_heart", "Titan's Steps": "ore_heart", "Wraithwood": "ore_fel", "Mossgrave Fen": "ore_fel", "Duskmire": "ore_fel", "Glimmerdeep": "ore_azure", "Frostmarch": "ore_azure", "Highwinter": "ore_azure", "Skerrow Fjords": "ore_azure", "Violet Steppe": "ore_azure"}
func bend(tx: float, tz: float) -> Vector2: # borders wander
	var s := Land.sewn(tx, tz); var r := Vector2(noise(tx * 4. * K, tz * 4. * K) - .5, noise(tx * 4. * K + .37, tz * 4. * K + .37) - .5) * lerpf(900., 2600., s)
	return r if s > .999 else r + Vector2(noise(tx * 53. * K, tz * 53. * K) - .5, noise(tx * 53. * K + .37, tz * 53. * K + .37) - .5) * 130. * (1. - s) - Vector2(noise(tx * 12. * K, tz * 12. * K) - .5, noise(tx * 12. * K + .37, tz * 12. * K + .37) - .5) * 600. * (1. - s)
func wooded(tx: float, tz: float) -> Vector2: # (how thick the wood stands here, how far the ground is grown over): the same sums as terrain.gdshader
	var wo := bend(tx, tz); var wx := wo.x; var wz := wo.y; var a := land.look(1, tx + wx, tz + wz).a; var c := land.look(0, tx + wx, tz + wz).a; var n1 := noise(tx * 75. * K, tz * 75. * K); var n4 := noise(tx * 19. * K + .2, tz * 19. * K + .2); var n5 := noise(tx * 7. * K, tz * 7. * K)
	return Vector2(a * smoothstep(.62 - a * .55, .80 - a * .55, n1 * .55 + n4 * .45 + .10 * (n5 - .5)), c)
static func scene(n: String) -> bool: return n.begins_with("fl_") and n.ends_with("_b") or n == "vl_bones_0"
static func plain(low: Array, n: String, h: int) -> String: # the little scenes of a country (fl_*_b) stay rare enough to be found
	if not scene(n) or h % 9 < 2: return n
	var o := low.filter(func(q): return not scene(q)); return o[(h >> 5 & 255) % o.size()] if o.size() else (n if h % 9 == 2 else "")
func zone_of(tx: float, tz: float) -> int:
	var wo := bend(tx, tz); var wx := wo.x; var wz := wo.y; return land.own[clampi(int((tz + wz + Land.HALF) / 1024.), 0, 511) * 512 + clampi(int((tx + wx + Land.HALF) / 1024.), 0, 511)]

## which country a plant takes after. Not always the one it stands in: it looks some way off, near or far by chance, so that two neighbours thin out into one another over three kilometres
func kin(tx: float, tz: float, h: int) -> int:
	var d := pow((h & 255) / 255., 1.7) * (1700. if Land.sewn(tx, tz) > .5 else 70.); var a := (h >> 8 & 255) / 255. * TAU; return zone_of(tx + cos(a) * d, tz + sin(a) * d)
func edge(tx: float, tz: float, zi: int) -> bool: # is another country anywhere near?
	var s := 1. if Land.sewn(tx, tz) > .5 else .10
	for q in [Vector2(1700, 0), Vector2(-1700, 0), Vector2(0, 1700), Vector2(0, -1700), Vector2(1200, 1200), Vector2(-1200, -1200)]: if zone_of(tx + q.x * s, tz + q.y * s) != zi: return true
	return false
## the great formation of a square, if it has one: asset, x, y, z from the corner, turn, size. One square in eleven, on ground that is nearly level and well off the roads
func crag(c: Vector2i, g: Dictionary, zi: int, near: Array) -> PackedFloat32Array:
	var h := hs(c.x, c.y, 57); if h % 11: return PackedFloat32Array()
	var s: String = land.zones[zi].get("stone", ""); var k: int = idx.get("st_%s_%s" % [s, "ade"[(h >> 8) % 3]], idx.get("st_%s_a" % s, -1)); if k < 0: return PackedFloat32Array()
	var x := 30. + (h >> 5 & 63) * 1.08; var z := 30. + (h >> 11 & 63) * 1.08; var tx := c.x * T + x; var tz := c.y * T + z; if w.away_not(tx, tz) or near.size() and Ways.clear(near, tx, tz) < 17.: return PackedFloat32Array()
	var lo := 1e9; var hi := -1e9
	for i in 8:
		var e := Vector2.from_angle(i * TAU / 8.) * 8.; var y := Land.hat(g, tx + e.x, tz + e.y); if is_nan(y): return PackedFloat32Array()
		lo = minf(lo, y); hi = maxf(hi, y)
	if lo < 2.6 or hi - lo > 4.2: return PackedFloat32Array()
	return PackedFloat32Array([k, x, lo + .55, z, 0. if s == "rust" else (h >> 17 & 1023) / 1024. * TAU, .85 + .5 * pow((h >> 24 & 255) / 255., 1.5)])
## every tree of a square: asset, x, y, z from the square's corner, turn, size
func trees(c: Vector2i, g: Dictionary) -> PackedFloat32Array:
	var r := PackedFloat32Array(); var zi := zone_of(c.x * T + 64., c.y * T + 64.); var kinds: Array = land.zones[zi].trees
	if Surrounds.grow.has(c): r.append_array(around(c, g))
	var near := land.ways.within(c.x * T + 64., c.y * T + 64., 100.); var free := near.is_empty(); var big := crag(c, g, zi, near); r.append_array(big); var mixed := edge(c.x * T + 64., c.y * T + 64., zi); if kinds.is_empty() and not mixed: return r
	for j in 8: for i in 8:
		var q := wooded(c.x * T + i * 16. + 8., c.y * T + j * 16. + 8.); var lone := .014 * q.y
		for s in 4:
			var cx := c.x * 16 + i * 2 + (s & 1); var cz := c.y * 16 + j * 2 + (s >> 1); var h := hs(cx, cz, 7); var p := (h & 0xFFFF) / 65536.
			if p > maxf(q.x * .62, lone): continue
			var x := (i * 2 + (s & 1)) * 8. + 4. + ((h >> 16 & 0xFF) / 255. - .5) * 6.4; var z := (j * 2 + (s >> 1)) * 8. + 4. + ((h >> 24 & 0xFF) / 255. - .5) * 6.4; if big.size() and Vector2(x - big[1], z - big[3]).length() < 13.: continue
			var tx := c.x * T + x; var tz := c.y * T + z; var y := Land.hat(g, tx, tz)
			if is_nan(y) or y < 3.2 or w.away_not(tx, tz): continue
			if not free and Ways.clear(near, tx, tz) < 3.5: continue
			var sl := absf(Land.hat(g, tx + 3., tz) - y) + absf(Land.hat(g, tx, tz + 3.) - y); if not sl < 3.4: continue
			var h2 := hs(cx, cz, 11); var line := land.look(2, tx, tz).a * 3000.; if line < 2900. and y > line + 180. + (h2 & 255) * .5: continue
			var kk := kinds
			if mixed: kk = land.zones[kin(tx, tz, hs(cx, cz, 13))].trees
			if kk.is_empty(): continue
			var k: int = idx.get(kk[(h2 >> 8 & 0xFFFF) % kk.size()], -1); if k < 0: continue
			r.append_array([k, x, y - .12 - sl * .10, z, (h2 & 1023) / 1024. * TAU, .85 + .75 * pow((h2 >> 20 & 1023) / 1024., 1.6)])
	return r
func around(c: Vector2i, g: Dictionary) -> PackedFloat32Array: # what stands about a wonder (surrounds.gd), added to the trees of a square
	var r := PackedFloat32Array()
	for q: Array in Surrounds.grow.get(c, []):
		var k: int = idx.get(q[0], -1); if k < 0: continue
		var y := Land.hat(g, q[1], q[2]); if is_nan(y) or y < 1.: continue
		if w.assets[k].cell == 96 and w.assets[k].g == "": for e in 4: y = minf(y, Land.hat(g, q[1] + [3, -3, 0, 0][e] * q[4], q[2] + [0, 0, 3, -3][e] * q[4]) + 1.)
		r.append_array([k, q[1] - c.x * T, y - q[5], q[2] - c.y * T, q[3], q[4]])
	return r
func sow(c: Vector2i, g: Dictionary) -> void:
	var by := {}; var t := trees(c, g)
	for i in range(0, t.size(), 6): var k := int(t[i]); if not by.has(k): by[k] = PackedFloat32Array()
	for i in range(0, t.size(), 6): by[int(t[i])].append_array(t.slice(i + 1, i + 6))
	var zi := zone_of(c.x * T + 64., c.y * T + 64.); var low: Array = land.zones[zi].low; var mixed := edge(c.x * T + 64., c.y * T + 64., zi)
	var near := land.ways.within(c.x * T + 64., c.y * T + 64., 100.); var free := near.is_empty()
	if low.size(): for i in range(0, t.size(), 6): # something at the foot of every other tree
		var h := hs(int(t[i + 1] * 8.) + c.x * T, int(t[i + 3] * 8.) + c.y * T, 29); if h & 1 or w.assets[int(t[i])].g != "wood" and not (w.assets[int(t[i])].name as String).begins_with("pine") and w.assets[int(t[i])].imp <= 0: continue
		for m in 1 + (h >> 1 & 1):
			var hm := hs(h, m, 3); var nm: String = plain(low, low[(hm & 255) % low.size()], hs(h, m, 5)); if nm in ["reeds", "lily", "cactus", "yucca", "ocotillo"] or nm.begins_with("rock"): continue
			var k: int = idx.get(nm, -1); if k < 0 or w.assets[k].col == "mesh": continue
			var an := (hm >> 8 & 255) / 255. * TAU; var far_ := 1.1 + (hm >> 16 & 255) / 255. * 1.9; var x := t[i + 1] + cos(an) * far_; var z := t[i + 3] + sin(an) * far_; var y := Land.hat(g, c.x * T + x, c.y * T + z); if is_nan(y) or absf(y - t[i + 2]) > 1.4 or not free and Ways.clear(near, c.x * T + x, c.y * T + z) < 1.5: continue
			if not by.has(k): by[k] = PackedFloat32Array()
			by[k].append_array([x, y - .05, z, an * 3., .7 + .8 * (hm >> 24 & 255) / 255.])
	for j in 9: for i in 9:
		var h := hs(c.x * 9 + i, c.y * 9 + j, 23); var x := (i + .5) * 14.2 + ((h & 255) / 255. - .5) * 12.; var z := (j + .5) * 14.2 + ((h >> 8 & 255) / 255. - .5) * 12.; var tx := c.x * T + x; var tz := c.y * T + z
		var gr := noise(tx * 75. * K + .5, tz * 75. * K); if (h >> 16 & 255) / 255. > smoothstep(.36, .62, gr) * .93 + .07: continue
		if mixed: low = land.zones[kin(tx, tz, hs(c.x * 9 + i, c.y * 9 + j, 37))].low
		if low.is_empty(): continue
		var k: int = idx.get(low[mini(int(noise(tx * 23. * K, tz * 23. * K + .3) * 1.6 * low.size() - .3 * low.size() + (h >> 24 & 63) / 64. * .8), low.size() - 1) if low.size() > 1 else 0], -1); if k < 0: continue
		if scene(w.assets[k].name): k = idx.get(plain(low, w.assets[k].name, hs(c.x * 9 + i, c.y * 9 + j, 53)), -1); if k < 0: continue
		var a: Dictionary = w.assets[k]; var big: bool = a.col == "mesh"; if big and (h >> 26 & 3) and not a.name.begins_with("rock"): continue
		var y := Land.hat(g, tx, tz); var wet: bool = a.name in ["reeds", "lily"]; if is_nan(y) or w.away_not(tx, tz) or y < (-.4 if wet else 2.6) or wet and y > 2.4: continue
		if not free and Ways.clear(near, tx, tz) < (4. if big else 1.5): continue
		var sl := absf(Land.hat(g, tx + 2., tz) - y) + absf(Land.hat(g, tx, tz + 2.) - y); if not sl < (5. if big else 1.9): continue
		var n := 1 if big or a.name in ["bones", "stump", "log", "cactus", "yucca", "ocotillo"] or scene(a.name) else 3
		if not by.has(k): by[k] = PackedFloat32Array()
		for m in n:
			var h3 := hs(tx as int, tz as int, 31 + m); var ox := x + (((h3 & 255) / 255. - .5) * 7. if m else 0.); var oz := z + (((h3 >> 8 & 255) / 255. - .5) * 7. if m else 0.); var oy := Land.hat(g, c.x * T + ox, c.y * T + oz) if m else y
			if not is_nan(oy): by[k].append_array([ox, (oy if a.name != "lily" else .02) - (.35 + sl * .4 if big else .03), oz, (h3 >> 16 & 255) / 255. * TAU, .8 + .8 * (h3 >> 24 & 255) / 255.])
	var hv := hs(c.x, c.y, 41) # one square in four has a vein: a few stones of it together, on open ground
	if hv & 3 == 0:
		var k: int = idx.get(VEIN.get(land.zones[zi].name, "ore_gold" if hv & 4 else "ore_azure"), -1); var vx := 20. + (hv >> 4 & 63) * 1.4; var vz := 20. + (hv >> 10 & 63) * 1.4
		if k >= 0: for m in 2 + (hv >> 16 & 1) + (hv >> 17 & 1):
			var an := m * 2.4 + (hv >> 20 & 7); var x := vx + cos(an) * (1.5 + m * 1.7); var z := vz + sin(an) * (1.5 + m * 1.7); var tx := c.x * T + x; var tz := c.y * T + z; var y := Land.hat(g, tx, tz)
			if is_nan(y) or y < 2.6 or w.away_not(tx, tz) or not free and Ways.clear(near, tx, tz) < 5.: continue
			var sl := absf(Land.hat(g, tx + 2., tz) - y) + absf(Land.hat(g, tx, tz + 2.) - y); if not sl < 4.: continue
			if not by.has(k): by[k] = PackedFloat32Array()
			by[k].append_array([x, y - .05 - sl * (1.35 if (w.assets[k].name as String).begins_with("crag") else .3), z, an * 1.7, .9 + .5 * (hv >> 24 & 255) / 255.])
	var st: String = land.zones[zi].get("stone", ""); var kb: int = idx.get("st_%s_b" % st, -1); var kc: int = idx.get("st_%s_c" % st, -1); var kf: int = idx.get("st_%s_f" % st, kb)
	if kb >= 0: # boulders in families, round the great formation if there is one; the small stuff lies about them and in the open
		var hb := hs(c.x, c.y, 61); var big := crag(c, g, zi, near); var nb := 2 + hb % 3 if big.size() else (1 + (hb >> 3) % 3 if hb % 5 < 2 else 0); var mx_ := big[1] if big.size() else 22. + (hb >> 6 & 63) * 1.3; var mz_ := big[3] if big.size() else 22. + (hb >> 12 & 63) * 1.3
		for m in nb + 5:
			var hm := hs(c.x * 31 + m, c.y * 31 - m, 67); var boulder := m < nb; var an := (hm & 1023) / 1024. * TAU; var far_ := (14. if big.size() else 3.) + (hm >> 10 & 127) * .10 if m < nb + 3 and nb else 0.; var x := mx_ + cos(an) * far_; var z := mz_ + sin(an) * far_
			if far_ == 0.: x = 5. + (hm >> 10 & 127) * .92; z = 5. + (hm >> 17 & 127) * .92
			if x < 0. or z < 0. or x >= T or z >= T: continue
			var tx := c.x * T + x; var tz := c.y * T + z; var y := Land.hat(g, tx, tz); if is_nan(y) or y < 2.4 or w.away_not(tx, tz) or not free and Ways.clear(near, tx, tz) < (6. if boulder else 2.): continue
			var sl := absf(Land.hat(g, tx + 2., tz) - y) + absf(Land.hat(g, tx, tz + 2.) - y); if not sl < (3.6 if boulder else 1.5): continue
			var k := (kb if hm >> 27 & 1 else kf) if boulder else kc; if k < 0: continue
			if not by.has(k): by[k] = PackedFloat32Array()
			by[k].append_array([x, y - .06 - sl * (.45 if boulder else .2), z, 0. if st == "rust" else (hm >> 20 & 1023) / 1024. * TAU, (.62 + .62 * (hm >> 8 & 255) / 255.) if boulder else .7 + .7 * (hm >> 8 & 255) / 255.])
	mx.lock(); done.append([0, c, by]); mx.unlock()
func wood(c: Vector2i, g: Dictionary) -> void:
	var by := {}
	for j in 4: for i in 4:
		var t := trees(Vector2i(c.x * 4 + i, c.y * 4 + j), g)
		for q in range(0, t.size(), 6):
			var k := int(t[q]); if w.assets[k].imp <= 0: continue
			if not by.has(k): by[k] = PackedFloat32Array()
			var s := t[q + 5]; var a := t[q + 4]; var cs := cos(a) * s; var sn := sin(a) * s; var ss: float = w.sight(w.assets[k].imp, s)
			by[k].append_array([cs, 0, sn, t[q + 1] + i * T, 0, s, 0, t[q + 2], -sn, 0, cs, t[q + 3] + j * T, ss * (1. - World.BAND), ss * (1. + World.BAND), 0, 0])
	mx.lock(); done.append([1, c, by]); mx.unlock()

func _take(c: Vector2i, by: Dictionary) -> void:
	asked.erase(c); if tiles.has(c) or free_.is_empty(): return
	var s: int = free_.pop_back(); var gi := base_g + s * GS; var at := base_i + s * TS; var used := 0; var kinds := 0; var gs := []; var o := land.org; var lc := Vector2i(c.x - int(o.x) / T, c.y - int(o.y) / T)
	for k: int in by:
		var d: PackedFloat32Array = by[k]; var n := mini(d.size() / 5, TS - used); if n <= 0 or kinds >= GS: break
		var a: Dictionary = w.assets[k]
		for i in n:
			var q := i * 5; var id := at + used + i; var v := id * 8; var yw := d[q + 3] * .5; w.inst[v] = lc.x * T + d[q]; w.inst[v + 1] = d[q + 1]; w.inst[v + 2] = lc.y * T + d[q + 2]; w.inst[v + 3] = 0.; w.inst[v + 4] = sin(yw); w.inst[v + 5] = 0.; w.inst[v + 6] = cos(yw); w.inst[v + 7] = d[q + 4]; w.inst_asset[id] = k; w.inst_group[id] = gi + kinds
			if a.col != "": _solid(id, true)
		w.groups[gi + kinds] = [k, at + used, n]; w.reach_[gi + kinds] = (a.imp * 1.5 if a.imp > 0 else a.view) * w.lod_k + 190.; w.leaves_[gi + kinds] = 1; gs.append(gi + kinds); used += n; kinds += 1
	tiles[c] = [s, gs, at, used]; if not w.stream_cells.has(lc): w.stream_cells[lc] = []
	(w.stream_cells[lc] as Array).append_array(gs)
	for q: int in gs: # only the newcomers are looked at; the big comparison need not start again for them
		w.scan_w[q] = true; if not w.live.has(q) and not w.queued.has(q): w.queued[q] = true; w.stream_q.append([2, 1, q])
func _solid(id: int, on: bool) -> void:
	var cc := Vector2i(floori(w.inst[id * 8] / World.CC), floori(w.inst[id * 8 + 2] / World.CC))
	if on:
		if not w.col_cells.has(cc): w.col_cells[cc] = PackedInt32Array()
		w.col_cells[cc].append(id); if w.col_live.has(cc): (w.col_live[cc] as Array).append(w._body(id, get_world_3d().space))
	elif w.col_cells.has(cc): w.col_cells.erase(cc); if w.col_live.has(cc): for r in w.col_live[cc]: PhysicsServer3D.free_rid(r)
	if not on: w.col_live.erase(cc)
func _drop(c: Vector2i) -> void:
	var t: Array = tiles[c]; tiles.erase(c); var o := land.org; var lc := Vector2i(c.x - int(o.x) / T, c.y - int(o.y) / T)
	for gi in t[1]:
		if w.live.has(gi): w._hide(gi); w.can_ids.erase(gi)
		w.groups[gi] = [0, base_i, 0]
		if w.stream_cells.has(lc): w.stream_cells[lc].erase(gi)
	if w.stream_cells.has(lc) and w.stream_cells[lc].is_empty(): w.stream_cells.erase(lc)
	for id in range(t[2], t[2] + t[3]): w.hidden.erase(id); w.hidden.erase("felled%d" % id); if w.assets[w.inst_asset[id]].col != "": towns._unsolid(id)
	free_.append(t[0])
const NEARW := 2 # squares of wood nearer than this have the better of the two far shapes
var plains := [{}, {}]
var recut: Array = [] # woods that should be drawn with their other shape, one a frame
func _plainer(c: Vector2i) -> int: return 0 if maxi(absi(c.x - lastw.x), absi(c.y - lastw.y)) <= NEARW else 1
func _many(k: int, c: Vector2i, d: PackedFloat32Array, box: AABB) -> RID:
	var mm := RenderingServer.multimesh_create(); RenderingServer.multimesh_allocate_data(mm, d.size() / 16, RenderingServer.MULTIMESH_TRANSFORM_3D, false, true); RenderingServer.multimesh_set_custom_aabb(mm, box); RenderingServer.multimesh_set_mesh(mm, _far(k, c)); RenderingServer.multimesh_set_buffer(mm, d); return mm
func _recut(c: Vector2i) -> void: # a new list from the one kept here: giving the old one another mesh makes the engine fetch it back from the card, and fifty of those stopped the picture for 25 ms at every half kilometre
	if not woods.has(c) or woods[c][3] == _plainer(c): return
	woods[c][3] = _plainer(c)
	for q in woods[c][0]: var mm := _many(q[2], c, q[3], q[4]); RenderingServer.instance_set_base(q[1], mm); RenderingServer.free_rid(q[0]); q[0] = mm
func _far(k: int, c: Vector2i) -> RID: # the shape a wood is drawn with: beyond a kilometre its trees are a dozen dots high, and there are tens of thousands of them
	var o := _plainer(c)
	if not plains[o].has(k):
		var m: Mesh = w.lib[w.assets[k].name].imp; plains[o][k] = w.plainly(sparse(m) if o else m)
	return (plains[o][k] as Mesh).get_rid()
static func sparse(m: Mesh) -> Mesh: # the same outline out of a third of the triangles: half the sprays of leaves, each of them larger, and a trunk whose points have been drawn together
	var out := ArrayMesh.new(); var box := m.get_aabb()
	for s in m.get_surface_count():
		var a := m.surface_get_arrays(s); var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]; var keep := PackedInt32Array(); var nv := v.duplicate()
		if v.size() * 3 == ix.size() * 2 and ix.size() > 72: # sprays, four points and two triangles each
			var all_ := []; var full := 0.
			for q in range(0, v.size(), 4): var ar := (v[q + 1] - v[q]).cross(v[q + 2] - v[q]).length(); all_.append([ar, q]); full += ar
			all_.sort_custom(func(x, y): return x[0] > y[0]); var some := all_.slice(0, ceili(all_.size() * .5)); var got := 0.
			for q in some: got += q[0]
			var k := minf(sqrt(full / got), 1.3); var use := {}
			for q in some:
				var mid := (v[q[1]] + v[q[1] + 1] + v[q[1] + 2] + v[q[1] + 3]) * .25; use[q[1] / 4] = true
				for e in 4: nv[q[1] + e] = mid + (v[q[1] + e] - mid) * k
			for e in ix: if use.has(e / 4): keep.append(e)
		elif ix.size() > 60:
			for cut: float in [7., 5., 4., 3.]:
				var size := box.size.y / cut; var cell := {}; var at := PackedInt32Array(); var many := PackedInt32Array(); var sum := PackedVector3Array(); at.resize(v.size()); keep.clear(); var had := {}
				for e in v.size():
					var key := Vector3i(roundi((v[e].x - box.position.x) / size * 1.6), roundi((v[e].y - box.position.y) / size), roundi((v[e].z - box.position.z) / size * 1.6))
					if not cell.has(key): cell[key] = many.size(); many.append(0); sum.append(Vector3.ZERO)
					var c: int = cell[key]; at[e] = c; many[c] += 1; sum[c] += v[e]
				for e in v.size(): nv[e] = sum[at[e]] / many[at[e]]
				for e in range(0, ix.size(), 3):
					var q := [at[ix[e]], at[ix[e + 1]], at[ix[e + 2]]]; q.sort(); if q[0] == q[1] or q[1] == q[2] or had.has(q): continue
					had[q] = true; for o in 3: keep.append(ix[e + o])
				if keep.size() <= 54: break
		else: keep = ix
		if keep.is_empty(): continue
		a[Mesh.ARRAY_VERTEX] = nv; a[Mesh.ARRAY_INDEX] = keep; out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); out.surface_set_material(out.get_surface_count() - 1, m.surface_get_material(s))
	return out
func _plant(c: Vector2i, by: Dictionary) -> void:
	asked_w.erase(c); if woods.has(c): return
	var p := Vector3(c.x * FT - land.org.x, 0, c.y * FT - land.org.y); var out := []; var shade := []; var b := land.broad(c.x * FT + 256., c.y * FT + 256.)
	for k: int in by:
		var d: PackedFloat32Array = by[k]; var lo := 1e9; var hi := -1e9
		for i in range(7, d.size(), 16): lo = minf(lo, d[i]); hi = maxf(hi, d[i])
		var box := AABB(Vector3(-10, lo - 2., -10), Vector3(FT + 20, hi - lo + 50., FT + 20)); var mm := _many(k, c, d, box)
		var r := RenderingServer.instance_create2(mm, get_world_3d().scenario); RenderingServer.instance_set_transform(r, Transform3D(Basis(), p)); RenderingServer.instance_set_custom_aabb(r, box); RenderingServer.instance_geometry_set_cast_shadows_setting(r, RenderingServer.SHADOW_CASTING_SETTING_OFF); out.append([mm, r, k, d, box])
		shade.append(w.shaded(k, d, box, p))
	woods[c] = [out, p]; var rs := []; for q in out: rs.append(q[1])
	woods[c].append(rs); woods[c].append(_plainer(c)); woods[c].append(shade); w._arrive(rs, AABB(Vector3(p.x, -500, p.z), Vector3(FT, 3000, FT)))
func _fell(c: Vector2i) -> void:
	(woods[c][2] as Array).clear()
	for q in woods[c][0] + woods[c][4]: RenderingServer.free_rid(q[1]); RenderingServer.free_rid(q[0])
	woods.erase(c)

var tick := 0; var last := Vector2i(1 << 28, 0); var lastw := Vector2i(1 << 28, 0); var due := false
func update(eye: Vector3, speed: float, all := false) -> void:
	var tb := Time.get_ticks_usec(); var tx := eye.x + land.org.x; var tz := eye.z + land.org.y; tick += 1; var up := eye.y - land.height(eye.x, eye.z)
	if land.org == Vector2.ZERO and eye.x > World.X0 + 3200. and eye.x < -1100. + 2048. and absf(eye.z) < 1.: return
	var c := Vector2i(floori(tx / T), floori(tz / T)); var fc := Vector2i(floori(tx / FT), floori(tz / FT)); var g := land.got; if not g.has(2): return
	if c != last or due or all or tick % 20 == 0:
		last = c; due = false
		var let := 0
		for k in tiles.keys(): if maxi(absi(k.x - c.x), absi(k.y - c.y)) > R + 1:
			if let > 2 and not all: due = true; break
			let += 1; _drop(k)
		if speed < 260. and up < 700.: for r in range(0, R + 1): for y in range(-r, r + 1): for x in range(-r, r + 1):
			if maxi(absi(x), absi(y)) != r: continue
			var k := c + Vector2i(x, y); if tiles.has(k) or asked.has(k) or not _dry(k, T) or asked.size() > (999 if all else 24): continue
			if land.reads(k.x * T + 64., k.y * T + 64., 72.): asked[k] = WorkerThreadPool.add_task(sow.bind(k, g.duplicate()))
	if fc != lastw or all or tick % 23 == 0:
		if fc != lastw: lastw = fc; recut.clear(); for q in woods: if woods[q][3] != _plainer(q): recut.append(q) # some have come nearer
		var cut := 0
		for k in woods.keys(): if maxi(absi(k.x - fc.x), absi(k.y - fc.y)) > FR + 1:
			if cut > 1 and not all: lastw = Vector2i(1 << 28, 0); break
			cut += 1; _fell(k)
		if speed < 400.: for r in range(0, FR + 1): for y in range(-r, r + 1): for x in range(-r, r + 1):
			if maxi(absi(x), absi(y)) != r: continue
			var k := fc + Vector2i(x, y); if woods.has(k) or asked_w.has(k) or not _dry(k, FT) or asked_w.size() > (999 if all else 8): continue
			if land.reads(k.x * FT + 256., k.y * FT + 256., 262.): asked_w[k] = WorkerThreadPool.add_task(wood.bind(k, g.duplicate()))
	if recut.size(): _recut(recut.pop_back()); while all and recut.size(): _recut(recut.pop_back())
	if all: for q in asked.values() + asked_w.values(): WorkerThreadPool.wait_for_task_completion(q)
	var t0 := w.slow(tb, "squares")
	while true:
		mx.lock(); var q: Array = done.pop_front() if done.size() else []; mx.unlock(); if q.is_empty(): break
		if q[0] == 0: _take(q[1], q[2])
		else: _plant(q[1], q[2])
		if not all and Time.get_ticks_usec() - t0 > (700 if speed < 90. else 1300): break
	var t1 := w.slow(t0, "taken in"); if tick % 31 == 0 or all: _marks(tx, tz)
	var t2 := w.slow(t1, "landmarks"); if tick % 17 == 0 or all: _sites(tx, tz)
	w.slow(t2, "sites"); towns.update(tx, tz, all)
	why = "squares %.1f  taken in %.1f  landmarks %.1f  sites %.1f" % [(t0 - tb) * .001, (t1 - t0) * .001, (t2 - t1) * .001, (Time.get_ticks_usec() - t2) * .001]
	if all and OS.has_environment("WILDS"):
		var n := 0; var m := 0
		for q in tiles: n += tiles[q][3]
		for q in woods: m += woods[q][0].size()
		var tt := trees(c, g); print("prof things %d, wood kinds %d, trees here %d, groups live %d of %d, slope %s" % [n, m, tt.size() / 6, w.live.size(), w.can_ids.size(), Land.hat(g, tx, tz)])
	if all and OS.has_environment("WILDS"): print("prof wilds: squares %d woods %d asked %d %d  org %s zone %d near %s  %s" % [tiles.size(), woods.size(), asked.size(), asked_w.size(), land.org, zone_of(tx, tz), wooded(tx, tz), land.reads(tx, tz, 72.)])
func _dry(k: Vector2i, s: int) -> bool: # nothing to sow on the open sea or on the islands
	var x := (k.x + .5) * s; var z := (k.y + .5) * s; if absf(x + 3072.) < 5120. + s and absf(z) < 2048. + s: return false
	return land.broad(x, z)[0] > -22.

func _marks(tx: float, tz: float) -> void: # what stands in the middle of each zone, on the flattest ground near it
	for m in marks:
		var a = land.zones[m[0]].at if not seats.has(m[0]) else seats[m[0]]; var q: Array = m[1]; var d := maxf(absf(a[0] - tx), absf(a[1] - tz)); var gi: int = m[2]; var id: int = m[3]
		if d < 3300. and not m[4] and land.got.has(2) and land.reads(a[0], a[1], 700.):
			if not seats.has(m[0]): seats[m[0]] = seat(a[0], a[1])
			var c: Vector2 = seats[m[0]]; var x: float = c.x + q[2]; var z: float = c.y + q[3]; var y := 1e9; var s: float = q[1]; var bb: AABB = w.lib[q[0]].mesh.get_aabb(); var f := minf(maxf(bb.size.x, bb.size.z) * .35 * s, 40.)
			for i in 9: y = minf(y, land.height(x + (i % 3 - 1) * f - land.org.x, z + (i / 3 - 1) * f - land.org.y))
			if q.size() < 9: last_y = y - q[5]
			var v := id * 8; var yw := deg_to_rad(q[4]) * .5; w.inst[v] = x - land.org.x; w.inst[v + 1] = y - q[5]; w.inst[v + 2] = z - land.org.y; w.inst[v + 3] = 0.; w.inst[v + 4] = sin(yw); w.inst[v + 5] = 0.; w.inst[v + 6] = cos(yw); w.inst[v + 7] = s
			var k: int = idx[q[0]]; w.inst_asset[id] = k; w.inst_group[id] = gi; w.groups[gi] = [k, id, 1]; w.reach_[gi] = 99999.; w.leaves_[gi] = 0
			if q.size() > 8: # it turns, so it is a thing of its own
				var n := MeshInstance3D.new(); n.mesh = w.lib[q[0]].mesh; _parts(n, q[0]); n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if q[0] == "wd_beam" else GeometryInstance3D.SHADOW_CASTING_SETTING_ON; if q[0] == "wd_beam": n.material_override = ShaderMaterial.new(); n.material_override.shader = load("res://shaders/beam.gdshader")
				add_child(n); n.position = Vector3(x - land.org.x, last_y + q[8], z - land.org.y); n.scale = Vector3.ONE * s; turners.append([n, q[6], q[7], m, q[9] if q.size() > 9 else 0.])
			else:
				w._show(gi); if w.assets[k].col != "": m.append(w._body(id, get_world_3d().space))
				var L := []; var tf := w.xform(id)
				for an in w.lib[q[0]].anchors: if World.LK.has(an[0]): L.append([tf * an[1], an[0]])
				_lamps(L, true); lit[id] = L
			m[4] = true
		elif d > 5200. and m[4]:
			m[4] = false; _lamps(lit.get(id, []), false); lit.erase(id)
			for q_ in turners.duplicate(): if q_[3] == m: q_[0].queue_free(); turners.erase(q_)
			if w.live.has(gi): w._hide(gi)
			w.can_ids.erase(gi); w.groups[gi] = [0, base_i, 0]
			if m.size() > 5: PhysicsServer3D.free_rid(m.pop_back())
func _stand(id: int, gi: int, q: Array, x: float, y: float, z: float) -> Array: # one piece on the ground at a local place; [id, group, body or nothing]
	var v := id * 8; var yw := deg_to_rad(q[4]) * .5; w.inst[v] = x; w.inst[v + 1] = y - q[5]; w.inst[v + 2] = z; w.inst[v + 3] = 0.; w.inst[v + 4] = sin(yw); w.inst[v + 5] = 0.; w.inst[v + 6] = cos(yw); w.inst[v + 7] = q[1]
	var k: int = idx[q[0]]; w.inst_asset[id] = k; w.inst_group[id] = gi; w.groups[gi] = [k, id, 1]; w.reach_[gi] = 99999.; w.leaves_[gi] = 0; w._show(gi); return [id, gi, w._body(id, get_world_3d().space)] if w.assets[k].col != "" else [id, gi]
func _sites(tx: float, tz: float) -> void:
	var c := Vector2i(floori(tx / CS), floori(tz / CS)); var dirty := false
	for k: Vector2i in sites.keys():
		if maxi(absi(k.x - c.x), absi(k.y - c.y)) <= 1 and (sites[k].is_empty() or sites[k][4].distance_to(Vector2(tx, tz)) < 3900.): continue
		if maxi(absi(k.x - c.x), absi(k.y - c.y)) <= 1 and sites[k].is_empty(): continue
		if sites[k].size():
			for p in sites[k][1]:
				if w.live.has(p[1]): w._hide(p[1])
				w.can_ids.erase(p[1]); w.groups[p[1]] = [0, base_i, 0]
				if p.size() > 2: PhysicsServer3D.free_rid(p[2])
			_lamps(sites[k][2], false); free_s.append(sites[k][0]); dirty = true
		sites.erase(k)
	for j in range(-1, 2): for i in range(-1, 2):
		var k := c + Vector2i(i, j); if sites.has(k) or free_s.is_empty(): continue
		var h := hs(k.x, k.y, 71); var mx := (k.x + .2 + .6 * (h & 255) / 255.) * CS; var mz := (k.y + .2 + .6 * (h >> 8 & 255) / 255.) * CS
		if Vector2(mx - tx, mz - tz).length() > 3300. or not land.reads(mx, mz, 420.): continue
		if absf(mx + 3072.) < 5700. and absf(mz) < 2600. or land.broad(mx, mz)[0] < -8.: sites[k] = []; continue
		var at := _flat(mx, mz, h); if at == Vector2.INF or Ways.clear(land.ways.within(at.x, at.y, 200.), at.x, at.y) < 34.: sites[k] = []; continue
		var zi := zone_of(at.x, at.y); var Q: Array = land.zones[zi].finds; var kind: Array = land.sites[Q[(h >> 16 & 255) % Q.size()]]; var s: int = free_s.pop_back(); var P := []; var L := []; var F := []; var ya := (h >> 24 & 255) / 255. * TAU; var ca := cos(ya); var sa := sin(ya)
		for n in mini(kind.size(), PM):
			var q: Array = kind[n].duplicate(); var x: float = at.x + q[2] * ca + q[3] * sa - land.org.x; var z: float = at.y - q[2] * sa + q[3] * ca - land.org.y; q[4] += rad_to_deg(ya); var y := 1e9; var bb: AABB = w.lib[q[0]].mesh.get_aabb(); var f := clampf(maxf(bb.size.x, bb.size.z) * .3 * q[1], .3, 16.)
			for e in 5: y = minf(y, land.height(x + [0., f, -f, 0., 0.][e], z + [0., 0., 0., f, -f][e]))
			var id := site_i + s * PM + n; P.append(_stand(id, site_g + s * PM + n, q, x, y, z)); var tf := w.xform(id)
			for an in w.lib[q[0]].anchors:
				var nm: String = an[0]
				if nm.ends_with("e") and nm.substr(1, 1).is_valid_int(): var wh := nm.trim_prefix("f").trim_suffix("e").split("x"); F.append([tf * an[1], float(wh[0]) * .01 * q[1], float(wh[1]) * .01 * q[1]])
				elif World.LK.has(nm): L.append([tf * an[1], nm])
		_lamps(L, true); sites[k] = [s, P, L, F, at, Q[(h >> 16 & 255) % Q.size()]]; dirty = true
	if dirty: _burn()
func _flat(x: float, z: float, h: int) -> Vector2: # somewhere near here level enough to build on
	var best := Vector2.INF; var bs := 11.
	for i in 24:
		var g := hs(h, i, 5); var px := x + ((g & 1023) / 1023. - .5) * 700.; var pz := z + ((g >> 10 & 1023) / 1023. - .5) * 700.; var lo := 1e9; var hi := -1e9
		for q in 9: var y := land.height(px + (q % 3 - 1) * 16. - land.org.x, pz + (q / 3 - 1) * 16. - land.org.y); lo = minf(lo, y); hi = maxf(hi, y)
		if lo > 3. and hi - lo < bs: bs = hi - lo; best = Vector2(px, pz)
	return best
func _lamps(L: Array, on: bool) -> void:
	for q in L:
		var c := Vector2i(floori(q[0].x / 32.), floori(q[0].z / 32.))
		if on: w.lights_cells.get_or_add(c, []).append(q)
		elif w.lights_cells.has(c): w.lights_cells[c].erase(q)
func _burn() -> void:
	var n := 0; fire_n.material_override = w.flame_mat
	for k in sites: if sites[k].size(): for f in sites[k][3]: if n < 32: fires.set_instance_transform(n, Transform3D(Basis.IDENTITY, f[0])); fires.set_instance_custom_data(n, Color(f[1], f[2], fposmod(f[0].x * .37 + f[0].z * .71, 1.), 0.)); n += 1
	fires.visible_instance_count = n
func _parts(n: MeshInstance3D, a: String) -> void: # its small parts near by, its plain shape far off
	if a.begins_with("wd_") or w.lib[a].far == null: return
	n.visibility_range_end = 420.; var L: Dictionary = w.lib[a]
	if L.det: var e := MeshInstance3D.new(); e.mesh = L.det; e.visibility_range_end = 160.; n.add_child(e)
	var v := MeshInstance3D.new(); v.mesh = L.far; v.visibility_range_begin = 420.; n.add_child(v)
var seats := {}
var why := "" # what the last frame here went on, for the tests
var turners := [] # [node, axis, radians a second, its mark]
var lit := {} # landmark -> its lamps
var last_y := 0. # where the piece before stands: what turns is fixed to it
var turn_t := 0.
func _process(d: float) -> void:
	turn_t += d; var t := turn_t
	for q in turners:
		var n: Node3D = q[0]; var s := n.scale; var a: float = t * q[2]
		match q[1]:
			"z": n.basis = Basis(Vector3.BACK, a)
			"y": n.basis = Basis(Vector3.UP, a)
			"x": n.basis = Basis(Vector3.RIGHT, a)
			"sz": n.basis = Basis(Vector3.BACK, sin(a) * q[4]) # hangs and swings
			"sx": n.basis = Basis(Vector3.RIGHT, sin(a) * q[4])
			"sy": n.basis = Basis(Vector3.UP, sin(a) * q[4])
			"bob": n.position.y += (cos(a) * q[2] * d) * q[4]
			"o": n.basis = Basis(Vector3.UP, a) * Basis(Vector3.RIGHT, .4) # the brass rings, each on an axis of its own
			"p": n.basis = Basis(Vector3(1, .5, .2).normalized(), -a) * Basis(Vector3.RIGHT, 1.2)
			"q": n.basis = Basis(Vector3.UP, a) * Basis(Vector3.RIGHT, 1.32 + .1 * sin(a * 2.))
		n.scale = s
		if n.mesh == w.lib.wd_beam.mesh: n.visible = w.night > .05
func seat(x: float, z: float, room := 0.) -> Vector2: # true positions
	var best := Vector2(x, z); var bs := 1e9
	for j in range(-6, 7): for i in range(-6, 7):
		var px := x + i * 90.; var pz := z + j * 90.; var lo := 1e9; var hi := -1e9
		for q in 9: var y := land.height(px + (q % 3 - 1) * 45. - land.org.x, pz + (q / 3 - 1) * 45. - land.org.y); lo = minf(lo, y); hi = maxf(hi, y)
		var s := hi - lo + (400. if lo < 4. else 0.) + Vector2(i, j).length() * .8
		if room > 0. and Ways.clear(land.ways.within(px, pz, 200.), px, pz) < room + 8.: s += 300.
		if s < bs: bs = s; best = Vector2(px, pz)
	return best

func moved(by: Vector3) -> void: # called after land.org has changed
	var gs := {}
	for c in tiles: for id in range(tiles[c][2], tiles[c][2] + tiles[c][3]): w.col_cells.erase(Vector2i(floori(w.inst[id * 8] / World.CC), floori(w.inst[id * 8 + 2] / World.CC)))
	for k in sites: if sites[k].size():
		_lamps(sites[k][2], false)
		for p in sites[k][1]:
			w.inst[p[0] * 8] -= by.x; w.inst[p[0] * 8 + 2] -= by.z; gs[p[1]] = true
			if p.size() > 2: PhysicsServer3D.free_rid(p[2]); p[2] = w._body(p[0], get_world_3d().space)
		for q in sites[k][2] + sites[k][3]: q[0] -= by
		_lamps(sites[k][2], true)
	_burn()
	for c in tiles:
		for id in range(tiles[c][2], tiles[c][2] + tiles[c][3]): w.inst[id * 8] -= by.x; w.inst[id * 8 + 2] -= by.z
		for gi in tiles[c][1]: gs[gi] = true
	for q in turners: q[0].position -= by
	for id in lit:
		_lamps(lit[id], false)
		for q in lit[id]: q[0] -= by
		_lamps(lit[id], true)
	for m in marks: if m[4]:
		w.inst[m[3] * 8] -= by.x; w.inst[m[3] * 8 + 2] -= by.z; gs[m[2]] = true
		if m.size() > 5: PhysicsServer3D.free_rid(m[5]); m[5] = w._body(m[3], get_world_3d().space)
	for c in tiles: w.stream_cells.erase(c - Vector2i(int(land.org.x - by.x) / T, int(land.org.y - by.z) / T))
	for c in tiles: w.stream_cells[c - Vector2i(int(land.org.x) / T, int(land.org.y) / T)] = tiles[c][1].duplicate()
	for gi in gs:
		if w.live.has(gi):
			var st := int(w.groups[gi][1]) * 8; var o := Vector3(w.inst[st], w.inst[st + 1], w.inst[st + 2])
			for r in w.live[gi]: RenderingServer.instance_set_transform(r, Transform3D(Basis(), o))
		if w.canopy.has(gi): var k: Dictionary = w.canopy[gi]; k.o -= by; k.c -= by; k.at -= by
	for q in w.col_live.keys(): for r in w.col_live[q]: PhysicsServer3D.free_rid(r)
	w.col_live.clear()
	for q in w.ter_live.keys(): PhysicsServer3D.free_rid(w.ter_live[q])
	w.ter_live.clear()
	for c in tiles: for id in range(tiles[c][2], tiles[c][2] + tiles[c][3]): if w.assets[w.inst_asset[id]].col != "":
		var cc := Vector2i(floori(w.inst[id * 8] / World.CC), floori(w.inst[id * 8 + 2] / World.CC)); if not w.col_cells.has(cc): w.col_cells[cc] = PackedInt32Array()
		w.col_cells[cc].append(id)
	for c in woods: woods[c][1] -= by; for q in woods[c][0] + woods[c][4]: RenderingServer.instance_set_transform(q[1], Transform3D(Basis(), woods[c][1]))
	towns.moved(by); w.last_cell = Vector2i(99999, 9); w.scan_c = Vector2i(99999, 9)
