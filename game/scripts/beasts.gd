class_name Beasts extends Node3D
## Herds of the wide world. tools/beasts.py makes the animals and shaders/beasts.gdshader moves their limbs; here they choose where to graze, when to wander, and when to run from you.
## Each square of land either has a herd or has not, always the same one. Hillwalkers go their rounds by the clock alone.
const CELL := 512.
const REACH := 470. # how far off a herd is brought in
const NEAR := 58. # the full shape gives way to the plainer one over EDGE metres to either side
const EDGE := 5.
const CAP := 40
const WALK := {puff = .8, moorback = .9, fleet = 1.5, frostelk = 1.4, dunehump = 1.3, cinderhog = 1.2, lanternback = .5, hillwalker = 2.4, tideling = 1.4, mirebuck = .8, prismback = .7, petalhart = 1.4, ironhorn = 1.0, duskmare = 1.5, sunstrider = 1.4, galecalf = 1.2}
const RUN := {puff = 5.5, moorback = 7., fleet = 15., frostelk = 13., dunehump = 9., cinderhog = 8.5, lanternback = 1.6, tideling = 13., mirebuck = 5.5, prismback = 4.5, petalhart = 14., ironhorn = 9.5, duskmare = 16., sunstrider = 13., galecalf = 11.}
const MANY := {puff = [7, 14], moorback = [3, 7], fleet = [8, 16], frostelk = [3, 8], dunehump = [3, 7], cinderhog = [4, 9], lanternback = [2, 4], tideling = [4, 9], mirebuck = [2, 5], prismback = [2, 5], petalhart = [4, 9], ironhorn = [2, 5], duskmare = [2, 5], sunstrider = [4, 9], galecalf = [6, 13]}
const COAT := {puff = ["cfc2a2", "a8977a", "d8d2c0", "8c8074"], moorback = ["5e4636", "4a3a32", "75583e", "3f3a34"], fleet = ["b08e5e", "97764e", "bfa47a", "86705a"], frostelk = ["b9bfc2", "a4a9ab", "cfd2d0", "8a9096"], dunehump = ["b0926a", "94764f", "c0a784", "7f6650"], cinderhog = ["3a3538", "463636", "332f34", "524040"], lanternback = ["5a614a", "4b5548", "6a6a50", "54584e"], hillwalker = ["6e726a", "7c7060", "5f6a68", "6a625a"], tideling = ["6d7f78", "5e7376", "84918a", "5c6a70"], mirebuck = ["4a4434", "545038", "3e4236", "5a4c3a"], prismback = ["54565e", "4a5260", "605c68", "4e5a5c"], petalhart = ["a08666", "8e735a", "b09a7c", "7a6656"], ironhorn = ["7a4a38", "5f4438", "8a5a42", "664e44"], duskmare = ["2e2c34", "38363e", "2a262c", "45414a"], sunstrider = ["b89358", "a58550", "c8a874", "957048"], galecalf = ["85705a", "98866c", "6e6054", "7c6c66"]}
const HOMES := {"Goldenmere Downs": "puff fleet galecalf", "Thornwick": "moorback lanternback duskmare", "Bellwether Coast": "tideling puff", "Saltglass Flats": "prismback dunehump", "Highwinter": "frostelk", "Frostmarch": "frostelk", "Stormcrown": "frostelk galecalf", "Skerrow Fjords": "tideling frostelk puff", "Silverbirk": "frostelk petalhart", "Violet Steppe": "fleet galecalf sunstrider", "Ochre Reach": "sunstrider dunehump fleet", "Copperfall Canyons": "dunehump ironhorn", "Bonewhite": "dunehump prismback", "Suncradle": "sunstrider sunstrider dunehump", "Amberwood": "petalhart frostelk puff", "Blossom Vale": "petalhart petalhart puff", "The Crownlands": "puff petalhart fleet", "Titan's Steps": "galecalf frostelk moorback", "Ironmoor": "ironhorn ironhorn moorback", "Mossgrave Fen": "mirebuck mirebuck lanternback", "Jadewater": "mirebuck moorback petalhart", "Halcyon Shore": "tideling tideling", "Duskmire": "duskmare mirebuck lanternback", "Emberfall": "cinderhog", "Cinder Barrens": "cinderhog ironhorn", "Glimmerdeep": "prismback lanternback", "Wraithwood": "duskmare duskmare moorback", "Windmother Plateau": "galecalf galecalf fleet", "The Hollow Hills": "puff galecalf", "Greywater": "mirebuck moorback puff", "Kingsfold": "puff moorback petalhart", "Last Light": "lanternback tideling"}
const GIANTS := ["Goldenmere Downs", "Violet Steppe", "Suncradle", "Windmother Plateau", "Titan's Steps", "The Crownlands", "Ironmoor", "Kingsfold", "The Hollow Hills"]
var w: World
var land: Land
var env
var kinds := {} # name -> {mm: [near, far], legs, free, n}
var herds := {} # square -> herd
var giants := {} # square -> [node, node far, square, which]
var tick := 0
var look := 0.
var clock := 300.
var alarm := 0.
var close := 1e9 # the nearest animal, for whoever listens
var heard := ""

func setup(world: World, e) -> void:
	w = world; land = w.land; env = e; if land == null: return
	var got := People.load_meshes("res://models/beasts.bin"); var head: Array = got[0]; var b: PackedByteArray = got[1]
	for i in range(0, head.size() / 2 * 2, 2):
		var h: Array = head[i]; var piv := PackedVector3Array(); for q in h[4]: piv.append(Vector3(q[0], q[1], q[2]))
		var mt := ShaderMaterial.new(); mt.shader = load("res://shaders/beasts.gdshader"); mt.set_shader_parameter("PIV", piv); mt.set_shader_parameter("bend", h[6][0]); mt.set_shader_parameter("reach", h[6][1]); mt.set_shader_parameter("heavy", 1. if h[0] == "hillwalker" else (.5 if h[0] in ["moorback", "lanternback", "mirebuck", "ironhorn", "prismback"] else 0.))
		var mm := []; var its := [i, i + 1]; if h[0] == "hillwalker" and head.size() % 2 == 1: its.append(head.size() - 1) # the last mesh is the hillwalker at a middle distance
		for k in its.size():
			var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.use_custom_data = true; m.mesh = w.folk._mesh(b, head[its[k]]); m.instance_count = CAP; m.visible_instance_count = 0
			var mi := MultiMeshInstance3D.new(); mi.multimesh = m; var mk: ShaderMaterial = mt.duplicate(); mk.set_shader_parameter("band", _band(k, its.size())); mi.material_override = mk; mi.visible = false; mi.top_level = true; add_child(mi); mm.append(mi)
		kinds[h[0]] = {mm = mm, legs = float(h[4][4][1]), tall = float(h[5]), who = []}

## the ones that will carry somebody: where they sit (up, back), how big, how fast beside the horse, what is said of them
const STEEDS := {frostelk = [1.86, .05, 1.16, 1.2, "leaps like a thrown stone", "Frostelk"], dunehump = [2.34, .0, 1.0, 1.1, "has never once hurried, and is always early", "Dunehump"], moorback = [1.98, .1, 1.05, .9, "goes through things", "Moorback"], cinderhog = [1.50, .0, 1.35, 1.3, "leaves small fires", "Cinderhog"], lanternback = [1.42, .1, 1.3, .7, "swims, and brings its own light", "Lanternback"],
	tideling = [1.27, .15, 1.25, 1.2, "runs along the edge of the wave", "Tideling"], mirebuck = [1.92, .1, 1.05, .8, "knows every bog by name", "Mirebuck"], ironhorn = [2.05, .45, 1.0, .95, "does not go round things", "Ironhorn"], duskmare = [1.55, .2, 1.1, 1.35, "makes no sound at all", "Duskmare"], sunstrider = [1.72, .2, 1.1, 1.25, "can see tomorrow from up there", "Sunstrider"], galecalf = [1.22, .1, 1.3, 1.1, "would rather have jumped", "Galecalf"]}
var calm := 0. # how long you have stood still
var mine := [] # what you are riding: [kind, where, stride, go, coat, size]
func friend(p: Vector3) -> Array: # somebody who has come to look at you: [herd, animal]
	for c in herds:
		var H = herds[c]; if H == null or H.get("trust", 0.) <= 0.: continue
		for a in H.all: if a.st == 3 and Vector2(a.x - land.org.x - p.x, a.z - land.org.y - p.z).length() < 3.6: return [H, a]
	return []
func leave(H: Dictionary, a: Dictionary) -> void: H.all.erase(a); kinds[H.kind].who.erase(a)
var top := [] # the hillwalker's back, metre by metre: 13 x 17 heights
const TX := 6
const TZ := 8
func _top() -> void:
	var tm: TriangleMesh = (kinds.hillwalker.mm[0].multimesh as MultiMesh).mesh.generate_triangle_mesh()
	for j in range(-TZ, TZ + 1): for i in range(-TX, TX + 1): var h := tm.intersect_ray(Vector3(i * .8 + .01, 18.9, j * .8 + .01), Vector3.DOWN); top.append(h.position.y if not h.is_empty() else 0.)
func back(x: float, z: float) -> float: # how high its back is there; 0 = over the edge
	if top.is_empty(): _top()
	var u := x / .8 + TX; var v := z / .8 + TZ; if u < 0. or v < 0. or u >= TX * 2. or v >= TZ * 2.: return 0.
	var i := int(u); var j := int(v); var f := u - i; var g := v - j; var k := j * 13 + i; var lo: float = minf(minf(top[k], top[k + 1]), minf(top[k + 13], top[k + 14])); var hi: float = maxf(maxf(top[k], top[k + 1]), maxf(top[k + 13], top[k + 14])) # its hide, not the trees that grow there
	return 0. if lo < 14. or hi > 18.8 else lerpf(lerpf(top[k], top[k + 1], f), lerpf(top[k + 13], top[k + 14], f), g)
func walker(q: Vector2i, g: int) -> Transform3D: # where one is just now, its middle on the ground
	var s: Array = stride(q, g); var p := Vector3(s[0] - land.org.x, 0, s[1] - land.org.y); var h := 0.; for k in [[0, 0], [5, 0], [-5, 0], [0, 5], [0, -5]]: h += land.height(p.x + k[0], p.z + k[1]) * .2
	var K: Dictionary = kinds.hillwalker; var ph: float = s[3] * TAU / (K.legs * 1.5); p.y = h - .5 + K.legs * sin(ph * 2. + .6) * .012; return Transform3D(Basis(Vector3.UP, s[2]) * Basis(Vector3.BACK, sin(ph) * .022), p)
func underfoot(p: Vector3) -> Array: # a hillwalker near enough to climb: [square, which]
	if not kinds.has("hillwalker"): return []
	var c := Vector2i(floori((p.x + land.org.x) / 6144.), floori((p.z + land.org.y) / 6144.))
	for i in range(-1, 2): for j in range(-1, 2): var q := c + Vector2i(i, j); for g in mini(int(giants.get(q, 0)), 2): if Vector2(stride(q, g)[0] - land.org.x - p.x, stride(q, g)[1] - land.org.y - p.z).length() < 13.: return [q, g]
	return []

func _kind(z: int, h: int) -> String: var L: PackedStringArray = String(HOMES.get(land.zones[z].name, "")).split(" ", false); return "" if L.is_empty() else L[h % L.size()]
func _herd(c: Vector2i) -> void:
	var h := Wilds.hs(c.x, c.y, 41); herds[c] = null
	if h % 100 >= 38: return
	var x := (c.x + .2 + .6 * float(h >> 8 & 255) / 255.) * CELL; var z := (c.y + .2 + .6 * float(h >> 16 & 255) / 255.) * CELL; var k := _kind(w.land.wilds.zone_of(x, z), h >> 5); if k == "" or not kinds.has(k): return
	var t = land.ways.town_at(x, z, 400.); if t != null and Vector2(t.x - x, t.q - z).length() < t.r + 60.: return
	for i in 9: # the first good ground near the middle of the square
		if _good(x, z): break
		if i == 8: return
		x = (c.x + .15 + .7 * float(Wilds.hs(h, i, 3) & 255) / 255.) * CELL; z = (c.y + .15 + .7 * float(Wilds.hs(h, i, 4) & 255) / 255.) * CELL
	var r := RandomNumberGenerator.new(); r.seed = h; var n := r.randi_range(MANY[k][0], MANY[k][1]); var H := {kind = k, x = x, z = z, all = [], fear = 0., next = r.randf_range(6., 30.)}
	for i in n:
		var an := r.randf() * TAU; var q := sqrt(r.randf()) * (5. + n * 1.3); var ax := x + cos(an) * q; var az := z + sin(an) * q; if not _good(ax, az): continue
		var col: Array = COAT[k]; H.all.append({x = ax, z = az, yaw = r.randf() * TAU, size = r.randf_range(.86, 1.1) * (.62 if i and r.randf() < .18 else 1.), ph = r.randf() * TAU, go = 0., gr = float(r.randf() < .6), st = 0, t = r.randf() * 9., tx = 0., tz = 0., coat = People.pack(col[r.randi() % col.size()]), y = 0., tilt = 0., late = 0., sp = 0., lod = 1})
	herds[c] = H; if OS.has_environment("HERDS"): print("prof herd ", k, " ", H.all.size(), " at ", Vector2(x - land.org.x, z - land.org.y).round())
	for a in H.all: kinds[k].who.append(a)
func _good(x: float, z: float) -> bool:
	var y := land.height(x - land.org.x, z - land.org.y); if y < 2.2: return false
	return absf(land.height(x + 3. - land.org.x, z - land.org.y) - y) < 2. and absf(land.height(x - land.org.x, z + 3. - land.org.y) - y) < 2. and land.ways.pieces(x, z, 9.).is_empty()
func _find(tx: float, tz: float) -> void:
	var c := Vector2i(floori(tx / CELL), floori(tz / CELL))
	for i in range(-1, 2): for j in range(-1, 2):
		var q := c + Vector2i(i, j); if herds.has(q): continue
		if w.away_not(tx, tz) or not land.reads((q.x + .5) * CELL, (q.y + .5) * CELL, 300.): continue
		_herd(q); look = .02; return # one square at a time
	for q: Vector2i in herds.keys():
		if maxi(absi(q.x - c.x), absi(q.y - c.y)) > 1:
			if herds[q]: for a in herds[q].all: kinds[herds[q].kind].who.erase(a)
			herds.erase(q)

const VOICE := {puff = "bleat", moorback = "low", fleet = "bark", frostelk = "bugle", dunehump = "groan", cinderhog = "grunt", lanternback = "chime"}
var quiet := 4.
func _say(k: String, a: Dictionary, db: float) -> void: Fx.sound(self, VOICE.get(k, "snort"), db + (6. if k in ["moorback", "frostelk"] else 0.), randf_range(.88, 1.12) / lerpf(1., a.size, .6), Vector3(a.x - land.org.x, a.y + 1., a.z - land.org.y))
func _ridden(k: String) -> void:
	var K: Dictionary = kinds[k]; var on: bool = mine.size() > 0 and mine[0] == k; K.mm[0].visible = on; K.mm[0].multimesh.visible_instance_count = int(on); K.mm[1].visible = false
	if on: K.mm[0].multimesh.set_instance_transform(0, mine[1]); K.mm[0].multimesh.set_instance_custom_data(0, Color(mine[2], mine[3], 0., mine[4])); K.mm[0].custom_aabb = AABB(mine[1].origin, Vector3.ZERO).grow(20.)
func update(d: float, eye: Vector3, who: Vector3, fast: float, afoot := true) -> void:
	if kinds.is_empty(): return
	if land.wilds == null: # nothing is planted, or grazes, until the wide world is near: only what carries you
		for k in kinds: if k != "hillwalker" or mine.size(): _ridden(k)
		return
	clock += d; look -= d; tick += 1; var o := land.org; var tx := eye.x + o.x; var tz := eye.z + o.y; alarm = maxf(alarm - d, 0.)
	if look < 0.: look = .25; _find(tx, tz)
	calm = calm + d if fast < .7 and afoot and who.y < 9000. else maxf(calm - d * 4., 0.)
	var px := who.x + o.x; var pz := who.z + o.y; var best := 1e9
	for c in herds:
		var H = herds[c]; if H == null: continue
		var k: String = H.kind; var dist := Vector2(H.x - px, H.z - pz).length(); H.fear = maxf(H.fear - d, 0.); H.next -= d; H.trust = maxf(H.get("trust", 0.) - d, 0.)
		if calm > (3. if not Letters.gifts.has("choir") else 1.5) / (1. + .03 * Skills.up("friend")) and dist < 75. and H.fear <= 0. and H.all.size(): # you have stood quite still; the boldest comes to look
			H.trust = 14.; if not H.all.any(func(a): return a.st == 3):
				var b = null; for a in H.all: if a.size > .8 and not a.get("shy", false) and (b == null or Vector2(a.x - px, a.z - pz).length() < Vector2(b.x - px, b.z - pz).length()): b = a
				if b != null: b.st = 3; b.t = 26.; _say(k, b, 0.)
		if H.next < 0.: # they drift on together
			H.next = randf_range(25., 70.); var an := randf() * TAU; var nx: float = H.x + cos(an) * 30.; var nz: float = H.z + sin(an) * 30.
			if _good(nx, nz) and absf(nx - (c.x + .5) * CELL) < CELL * .5 and absf(nz - (c.y + .5) * CELL) < CELL * .5: H.x = nx; H.z = nz
		var i := 0; var out := 14. + clampf(fast, 0., 24.) * .8
		for a in H.all:
			i += 1; var away := Vector2(a.x - tx, a.z - tz).length(); a.late += d; if away > 90. and (tick + i) % (3 if away < 220. else 7): continue
			var dt: float = minf(a.late, .25); a.late = 0.; var to := Vector2(a.x - px, a.z - pz); var near := to.length(); if near < best: best = near; heard = k
			if near < out and H.trust <= 0. and who.y < a.y + 25. and RUN[k] > 2. and a.st != 2:
				if H.fear <= 0.: H.fear = 6.; alarm = 1.; _say(k, a, 4.); Fx.sound(self, "hoof", 2., .8, Vector3(a.x - o.x, a.y, a.z - o.y)); for b in H.all: b.t = minf(b.t, randf() * .7)
			if H.fear > 0. and a.st != 2 and a.t <= .7 and RUN[k] > 2.: a.st = 2; a.t = randf_range(3.5, 7.); var v := (to / maxf(near, .1) + Vector2(randf() - .5, randf() - .5) * .8).normalized(); a.tx = v.x; a.tz = v.y
			a.t -= dt; var want := 0.; var wy: float = a.yaw
			match int(a.st):
				0: if a.t < 0.: # what next?
					if randf() < .45: a.st = 1; var an := randf() * TAU; var q: float = sqrt(randf()) * (6. + H.all.size() * 1.3); a.tx = H.x + cos(an) * q; a.tz = H.z + sin(an) * q; a.t = 24.; a.gr = 0.
					else: a.t = randf_range(5., 16.); a.graze = randf() < .72
				1: var v := Vector2(a.tx - a.x, a.tz - a.z); want = WALK[k]; wy = atan2(-v.x, -v.y); if v.length() < 1.2 or a.t < 0.: a.st = 0; a.t = randf_range(4., 14.); a.graze = randf() < .8
				3:
					var v := Vector2(px - a.x, pz - a.z); wy = atan2(-v.x, -v.y); if v.length() > 2.3 + size_of(k): want = maxf(WALK[k] * 1.6, 2.)
					else: a.yaw = lerp_angle(a.yaw, wy, 1. - exp(-dt * 2.))
					if a.get("dodge", 0.) > 0.: a.dodge -= dt; wy += 1.25 if i & 1 else -1.25
					if H.trust <= 0.: a.st = 0; a.t = 1.
					elif a.t < 0. and want > 0.: a.st = 0; a.t = 4.; a.shy = true # no way over; let another try
				2: want = RUN[k] * a.size; wy = atan2(-a.tx, -a.tz); if a.t < 0.: a.st = 0; a.t = randf_range(2., 5.); a.graze = false; H.x = lerpf(H.x, a.x, .5); H.z = lerpf(H.z, a.z, .5)
			a.gr = move_toward(a.gr, 1. if a.st == 0 and a.get("graze", true) else 0., dt * (.7 if a.st == 0 else 3.)); a.sp = move_toward(a.sp, want, dt * (3. if a.st != 2 else 9.))
			if a.sp > .02:
				a.yaw = lerp_angle(a.yaw, wy, 1. - exp(-dt * (2.2 if a.st == 1 else 4.))); var nx: float = a.x - sin(a.yaw) * a.sp * dt; var nz: float = a.z - cos(a.yaw) * a.sp * dt; var y := land.height(nx - o.x, nz - o.y); var f := land.height(nx - sin(a.yaw) * 1.5 - o.x, nz - cos(a.yaw) * 1.5 - o.y)
				if f < 1.3 or absf(f - y) > 1.7: # water or a drop: round it
					a.yaw += (2.6 if i & 1 else -2.6) * dt; a.dodge = 1.4
					if a.st == 2: a.tx = -sin(a.yaw); a.tz = -cos(a.yaw)
				else: a.x = nx; a.z = nz
				a.y = land.height(a.x - o.x, a.z - o.y); a.tilt = lerpf(a.tilt, clampf(atan2(f - y, 1.5), -.6, .6), 1. - exp(-dt * 5.))
				var run := clampf((a.sp - WALK[k]) / (RUN[k] - WALK[k]), 0., 1.); a.go = minf(a.sp / WALK[k], 1.) + run; a.ph = fposmod(a.ph + a.sp * dt * TAU / (kinds[k].legs * a.size * lerpf(1.5, 3.7, run)), TAU)
			else: a.go = 0.; if a.y == 0.: a.y = land.height(a.x - o.x, a.z - o.y); var f := land.height(a.x - sin(a.yaw) * 1.5 - o.x, a.z - cos(a.yaw) * 1.5 - o.y); a.tilt = clampf(atan2(f - a.y, 1.5), -.6, .6)
	close = best; quiet -= d
	if quiet < 0. and best < 80.: # one of them has something to say
		quiet = randf_range(5., 15.); var H = herds.values().filter(func(q): return q != null and q.kind == heard and Vector2(q.x - px, q.z - pz).length() < 120.); if H.size(): var A: Array = H.pick_random().all; if A.size(): _say(heard, A.pick_random(), 0.)
	for k in kinds:
		if k == "hillwalker": continue
		var K: Dictionary = kinds[k]; var n := [0, 0]; var box := AABB(); var any := false
		if mine.size() and mine[0] == k: K.mm[0].multimesh.set_instance_transform(0, mine[1]); K.mm[0].multimesh.set_instance_custom_data(0, Color(mine[2], mine[3], 0., mine[4])); n[0] = 1; box = AABB(mine[1].origin, Vector3.ZERO); any = true
		for a in K.who:
			var p := Vector3(a.x - o.x, a.y, a.z - o.y); var e := p.distance_to(eye); if e > 620.: continue
			var x := Transform3D((Basis(Vector3.UP, a.yaw) * Basis(Vector3.RIGHT, a.tilt)).scaled(Vector3.ONE * a.size), p); var cd := Color(a.ph, a.go, a.gr, a.coat)
			for l in 2:
				if n[l] >= CAP or (e > NEAR + EDGE if l == 0 else e < NEAR - EDGE): continue
				var m: MultiMesh = K.mm[l].multimesh; m.set_instance_transform(n[l], x); m.set_instance_custom_data(n[l], cd); n[l] += 1
			box = AABB(p, Vector3.ZERO) if not any else box.expand(p); any = true
		for l in 2: K.mm[l].visible = n[l] > 0; K.mm[l].multimesh.visible_instance_count = n[l]; K.mm[l].custom_aabb = box.grow(6.)
	_giants(eye)
func _band(l: int, many: int) -> Vector4: # from where to where a shape is drawn; the giants have three
	if many == 2: return Vector4(-2, -1, NEAR - EDGE, NEAR + EDGE) if l == 0 else Vector4(NEAR - EDGE, NEAR + EDGE, REACH - 60., REACH - 5.)
	return [Vector4(-2, -1, 100, 118), Vector4(400, 440, 4600, 5200), Vector4(100, 118, 400, 440)][l]
func size_of(k: String) -> float: return {frostelk = .7, dunehump = .8, moorback = .9, lanternback = 1., cinderhog = .4, mirebuck = .9, ironhorn = 1., prismback = .5, duskmare = .5, sunstrider = .5}.get(k, .1)

## hillwalkers: a square of 6 km has two or three or none, going round and round it
func stride(c: Vector2i, i: int) -> Array: # true place, heading
	var h := Wilds.hs(c.x, c.y, 77); var cx := (c.x + .5) * 6144. + float(h >> 4 & 1023) - 512.; var cz := (c.y + .5) * 6144. + float(h >> 14 & 1023) - 512.; var R := 900. + i * 46.; var way := 1. if h & 8 else -1.; var an := way * (clock * WALK.hillwalker / R) + float(h & 255) * .1 - way * i * .085
	return [cx + cos(an) * R, cz + sin(an) * R, atan2(sin(an) * way, -cos(an) * way), clock * WALK.hillwalker + i * 5.]
func _giants(eye: Vector3) -> void:
	if not kinds.has("hillwalker"): return
	var K: Dictionary = kinds.hillwalker; var o := land.org; var tx := eye.x + o.x; var tz := eye.z + o.y; var c := Vector2i(floori(tx / 6144.), floori(tz / 6144.)); var n := [0, 0, 0]; var box := AABB(eye, Vector3.ZERO); var near := 1e9; var foot := 0; var big := 1.
	for i in range(-1, 2): for j in range(-1, 2):
		var q := c + Vector2i(i, j)
		if not giants.has(q): var h := Wilds.hs(q.x, q.y, 77); giants[q] = 0 if h % 10 > 5 or land.zones[w.land.wilds.zone_of((q.x + .5) * 6144., (q.y + .5) * 6144.)].name not in GIANTS else 2 + (h >> 24 & 1)
		for g in giants[q]:
			var s: Array = stride(q, g); var p := Vector3(s[0] - o.x, 0, s[1] - o.y); var e := Vector2(p.x - eye.x, p.z - eye.z).length(); if e > 5200.: continue
			var hs_ := 0.; for k in [[0, 0], [5, 0], [-5, 0], [0, 5], [0, -5]]: hs_ += land.height(p.x + k[0], p.z + k[1]) * .2
			if hs_ < -9.: continue # too deep to wade
			p.y = hs_ - .5; var size: float = 1. if g < 2 else .55; var x := Transform3D(Basis(Vector3.UP, s[2]).scaled(Vector3.ONE * size), p); var de := p.distance_to(eye); var cd := Color(fposmod(s[3] * TAU / (K.legs * size * 1.5), TAU), 1., 0., People.pack(COAT.hillwalker[(absi(q.x * 3 + q.y) + g) % 4]))
			for l in K.mm.size():
				var bd := _band(l, K.mm.size()); if n[l] >= CAP or de < bd.x or de > bd.w: continue
				var m: MultiMesh = K.mm[l].multimesh; m.set_instance_transform(n[l], x); m.set_instance_custom_data(n[l], cd); n[l] += 1
			box = box.expand(p); if e < near: near = e; foot = int(s[3] / (K.legs * size * 1.5) * 4.); big = size
	for l in K.mm.size(): K.mm[l].visible = n[l] > 0; K.mm[l].multimesh.visible_instance_count = n[l]; K.mm[l].custom_aabb = box.grow(40.)
	if near < 520. and foot != fell: # every footfall
		var g := clampf(1. - near / 520., 0., 1.); Fx.sound(self, "stomp", lerpf(-30., 6., sqrt(g)), .42 / sqrt(big)); if pl and near < 160.: pl.shake = maxf(pl.shake, .35 * (1. - near / 160.))
	fell = foot; boom -= get_process_delta_time()
	if boom < 0. and near < 1800.: boom = randf_range(22., 55.); Fx.sound(self, "giant", lerpf(-24., 3., clampf(1. - near / 1800., 0., 1.)), randf_range(.92, 1.08) / sqrt(big))
var fell := 0
var boom := 6.
var pl
