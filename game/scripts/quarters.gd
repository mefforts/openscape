class_name Quarters extends Node3D
## Twelve places people remember by name, each one composition with rooms, levels and something in it to set going (models qa_*, qb_*, qc_*, qd_*: tools/quarters1.py to quarters4.py; where they stand: tools/places.py).
const NEAR := 900.
const SEEN := 26000.
## id: model, name, what is said of it, whose dress its people wear, [things that move: model, axis, radians a second or how far it swings and how long that takes]
const ALL := {
	white = {m = "qa_white", name = "The White Stair", sub = "somebody very large is under it", way = "sand", ask = "Drop a coin in"},
	water = {m = "qa_water", name = "Last Water", sub = "the line goes on. The train does not", way = "sand", ask = "Give it a coin"},
	fair = {m = "qa_fair", name = "Whitewall Square", sub = "everybody you know has stood about here", way = "down", ask = "Pull the lever"},
	college = {m = "qb_college", name = "The Lectern", sub = "it left the ground over a matter of principle", way = "lamp", ask = "Turn the rings"},
	evening = {m = "qb_evening", name = "The Evening Terraces", sub = "closed until dark, and discreet about it", way = "lamp", ask = "Turn the moons"},
	order = {m = "qb_order", name = "The Quiet Order", sub = "they are listening. They have been for some time", way = "north", ask = "Strike the gong"},
	exchange = {m = "qc_exchange", name = "The Long Counter", sub = "everything has been sold here once. Some of it twice", way = "down", ask = "Stand on the scale"},
	forge = {m = "qc_forge", name = "Hammerhalt", sub = "do not ask what the next casting is", way = "north", ask = "Pull the lever"},
	house = {m = "qc_house", name = "The House of Seven Winters", sub = "dinner is served. It has been for some time", way = "lamp", ask = "Ring for the curtain"},
	wrecks = {m = "qd_wrecks", name = "Keel", sub = "nine ships, one town, and no two accounts of how", way = "sand", ask = "Lean on the capstan"},
	temple = {m = "qd_temple", name = "The Drowned Sun", sub = "somebody still sweeps the steps", way = "sand", ask = "Turn a disc"},
	walker = {m = "qd_walker", name = "Old Forty", sub = "it is quite dead. Everybody says so", way = "sand", ask = "Turn the crank"}}
const PIT := {forge = [[0., 0., 33.2, 17.4]]} # where the ground is dug out for one of them: [x, z, how far round, how deep]
const READ := {white = ["The Dig, Day 212", "Second toe uncovered. Morale good. We now believe that the village is standing on the knee."], water = ["Chalked by the Door", "Trains today: the same one."], fair = ["On the Fountain", "He knelt to be polite, and they built the city round him."], college = ["Notice", "The tower with the bands round it is not on the tour. Anybody who hears it knocking should say firmly that the library is closed."],
	evening = ["A Card, Left on a Table", "The third moon always answers last. Do let it think that it was first."], order = ["The First Rule", "If you have understood this, please sit down again."],
	exchange = ["Rules of the Floor", "No running. No weeping below the second gallery. The scale is always right, and does not wish to be thanked."], forge = ["Chalked on the Crane", "Days without an incident: 0. Days without an incident that was not on purpose: 211."],
	house = ["The Place Cards", "There are nine chairs, and eight cards. The ninth has your name on the back of it, in an old hand, crossed out and written again more kindly."], wrecks = ["The Law of Keel, Entire", "One. What the tide leaves is yours. Two. What you leave is the tide's. Three. There is no three, and anybody quoting it is lying."],
	temple = ["A Digger's Notebook", "Day 40. The script is only notches and discs. Hollis says it is a calendar. Hollis says that it stops on a Thursday."], walker = ["Painted on the Shin", "NO WELDING ABOVE THE KNEE WHEN IT IS DREAMING"]}
static var D: Array = [] # places.json
static var done := {} # id -> how often it has been set going
static var seen := {}
var main; var w: World
var nodes := [] # [node, far shape, near things or null, lamps, marks, turning]
var org := Vector2.INF
var at := -1 # the one we are in
var t := 0.; var clock := 0.
var out := []
var busy := false
var moons := [0, 0, 0]
var papers := [] # what is coming down in the hall: [node, how it sways, worth]
var asked := {}

static func load_() -> Array:
	if D.is_empty() and FileAccess.file_exists("res://world/places.json"): D = JSON.parse_string(FileAccess.get_file_as_string("res://world/places.json"))
	return D
func setup(m) -> void:
	main = m; w = m.world; load_(); var c := ConfigFile.new()
	if not Letters.quiet and c.load("user://places.cfg") == OK: done = c.get_value("p", "done", {}); seen = c.get_value("p", "seen", {})
func save_() -> void:
	if Letters.quiet: return
	var c := ConfigFile.new(); c.set_value("p", "done", done); c.set_value("p", "seen", seen); c.save("user://places.cfg")
static func has(i: int) -> bool: return ResourceLoader.exists("res://models/%s.glb" % ALL[D[i].id].m)
static func on_map() -> Array: # [name, what the map says of it, x, z, which way it faces, how far off one arrives, been there]
	var L := []; for i in load_().size(): if has(i): var q: Dictionary = D[i]; L.append([ALL[q.id].name, ALL[q.id].sub, q.x, q.z, q.yaw, 104. if q.up <= 0. else 16., seen.has(q.id)])
	if Hold.exists(): var K := Hold.load_(); L.append(["The Stillwatch", "the watch is over" if Hold.S.fire else "nobody has told them that it is over", K.x, K.z, K.yaw, 196., Hold.S.been])
	return L
func model(n: String) -> Dictionary:
	var e := w.load_asset(n); if not Foe.skinned.has(n): Foe.skinned[n] = true; for q in [e.mesh, e.det, e.far]: if q: w.skin_mesh(q)
	return e
func _put(n: String, hold: Node3D, solid := true) -> Dictionary:
	var e := model(n); var m := MeshInstance3D.new(); m.mesh = e.mesh; hold.add_child(m)
	if e.det: var q := MeshInstance3D.new(); q.mesh = e.det; q.visibility_range_end = 70.; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; hold.add_child(q)
	if solid and e.shapes.size(): var b := StaticBody3D.new(); hold.add_child(b); for s in e.shapes: var c := CollisionShape3D.new(); c.shape = s; b.add_child(c)
	return e
func _tf(i: int) -> Transform3D: return Transform3D(Basis(Vector3.UP, D[i].yaw), Vector3(D[i].x - org.x, D[i].y + D[i].up, D[i].z - org.y))
func update(d: float) -> void:
	visible = w.land != null and main.env.beyond.is_empty(); if not visible or D.is_empty(): return
	clock += d; var pl: Player = main.pl; var p: Vector3 = pl.cam.global_position if pl.cam_free else pl.global_position
	if org != w.land.org or nodes.is_empty(): _place(w.land.org)
	_turn(d); _fall(d); t -= d; if t > 0.: return
	t = .2; out = []; at = -1
	for i in D.size():
		if nodes[i] == null: continue
		var l := Vector2(D[i].x - org.x - p.x, D[i].z - org.y - p.z).length()
		if nodes[i][2] == null and l < NEAR: _near(i)
		elif nodes[i][2] and l > NEAR + 250.: _dark(i)
		if nodes[i][2] == null: continue
		if l < 72. and absf(p.y - nodes[i][0].position.y) < 60.: at = i
		if not pl.cam_free: _look(i, p, l)
	if at >= 0 and not pl.cam_free and not seen.has(D[at].id): seen[D[at].id] = true; save_(); var A: Dictionary = ALL[D[at].id]; main.ui.announce(A.name, A.sub, 64); main.ui.look_t = 7.; Skills.gain("find", 200.)
func _place(o: Vector2) -> void:
	org = o
	for i in D.size():
		if nodes.size() <= i:
			if not has(i): nodes.append(null); continue
			var n := Node3D.new(); add_child(n); var f := MeshInstance3D.new(); f.mesh = model(ALL[D[i].id].m).far; f.visibility_range_end = SEEN; f.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.add_child(f); nodes.append([n, f, null, [], {}, []])
		if nodes[i] == null: continue
		_dark(i); nodes[i][0].transform = _tf(i)
func _dark(i: int) -> void:
	if nodes[i][2] == null: return
	w.land.wilds._lamps(nodes[i][3], false); nodes[i][3] = []; nodes[i][2].queue_free(); nodes[i][2] = null; nodes[i][1].visible = true; nodes[i][4] = {}; nodes[i][5] = []; papers = []
	main.people.guests(4, [], [], Vector3.ZERO)
func _near(i: int) -> void:
	var id: String = D[i].id; var m: String = ALL[id].m; var n := Node3D.new(); nodes[i][0].add_child(n); nodes[i][2] = n; nodes[i][1].visible = false; var e := _put(m, n); var M := {}
	for a in e.anchors: (M.get_or_add(a[0], []) as Array).append(a[1])
	nodes[i][4] = M; var tf: Transform3D = nodes[i][0].transform; var L := []; for q: Vector3 in M.get("warm", []): L.append([tf * q, "warm"])
	w.land.wilds._lamps(L, true); nodes[i][3] = L
	for q: Array in MOVE.get(id, []):
		if not ResourceLoader.exists("res://models/%s.glb" % q[0]): continue
		for v: Vector3 in (M.get(q[4], []) if q.size() > 4 else [q[1]]): var h := Node3D.new(); n.add_child(h); h.position = v; _put(q[0], h, false); nodes[i][5].append([h, q[2], q[3], v])
	if id == "fair": _net(n, false)
	hung = {} # they stand miles apart
	for q: String in HANG.get(id, []):
		var g := q.trim_suffix("a").trim_suffix("b") if q.begins_with("qc_") else q; if not ResourceLoader.exists("res://models/%s.glb" % g): continue
		var h := Node3D.new(); n.add_child(h); _put(g, h, q in STAND); hung[q] = h; var mk := q.get_slice("_", 2) + ("_" + q.get_slice("_", 3) if q.get_slice_count("_") > 3 else "")
		if AT.has(q): h.position = AT[q][0]; h.rotation.y = AT[q][1]
		else: h.position = (M.get(mk, [Vector3.ZERO]) as Array)[0]
		if g == "qc_house_curtain": h.scale.x = 1.64
	for q: Array in GLOW.get(id, []): var o := OmniLight3D.new(); o.position = q[0]; o.light_color = q[1]; o.omni_range = q[2]; o.light_energy = q[3]; o.omni_attenuation = 1.1; o.light_specular = .25; o.shadow_enabled = false; n.add_child(o)
	if id == "temple": suns = [0, 0, 0]; for k in 3: _sun(k, false)
	if hung.has("qd_temple_falls"): hung.qd_temple_falls.visible = false
	if D[i].up > 0. and ResourceLoader.exists("res://models/%s_dais.glb" % m): var h := Node3D.new(); n.add_child(h); h.position = LOW + Vector3.DOWN * D[i].up; _put(m + "_dais", h)
	if id == "evening": lock = []; for k in 3: var h := Node3D.new(); n.add_child(h); h.position = Vector3(17, 17.18, -24.18 + .036 * k); _put("qb_evening_moon_%d" % (k + 1), h, false); lock.append(h)
	_folk(i)
## what turns: model, where, about which axis (small letter: swings), how fast or [how far, how long]; then the mark it hangs at, if many
const MOVE := {white = [["qa_white_sails", Vector3.ZERO, "z", .31, "sails"]], water = [["qa_water_vane", Vector3.ZERO, "y", [.5, 9.], "vane"], ["qa_water_fan", Vector3.ZERO, "y", -.95, "fan"]], fair = [["qa_fair_vane", Vector3.ZERO, "y", [.7, 11.], "vane"]],
	college = [["qb_college_ring_a", Vector3(0, 6.5, 0), "y", .16], ["qb_college_ring_b", Vector3(0, 6.5, 0), "y", -.24], ["qb_college_rocks", Vector3.ZERO, "y", .014]], evening = [["qb_evening_boat", Vector3(0, 6.61, -2), "t", [1.4, 26.]], ["qb_evening_mobile", Vector3(34, 14.25, 10), "y", .10]], exchange = [["qc_exchange_car", Vector3(0, 16.7, -5), "x!", [24., 34.]]], forge = [["qc_forge_wheel", Vector3(4.91, -5.82, 3.38), "z", 2.5], ["qc_forge_crucible", Vector3(12.226, 70, 4.491), "z", [.035, 11.]]],
	house = [["qc_house_top_a", Vector3(-11, 76, -10), "y", .014], ["qc_house_top_b", Vector3(-13, 90, -10), "y", -.019], ["qc_house_top_c", Vector3(-15, 104, -10), "y", .011], ["qc_house_light", Vector3(21, 38, -3), "z", [.07, 7.]]],
	wrecks = [["qd_wrecks_sail", Vector3.ZERO, "x", [.10, 9.], "sail"]], walker = [["qd_walker_wheel", Vector3.ZERO, "z", .5, "wheel"]], order = [["qb_order_drum", Vector3.ZERO, "y", .35, "drum"], ["qb_order_spheres", Vector3(-15, 48.4, -42), "y", -.14]]}
const LOW := Vector3(-10, 0, 47) # where the lower dais of the floating town stands, below its landing
var lock := [] # the three moons on the door
var haste := 1.
const GLOW := {forge = [[Vector3(12, -10, 13), Color(1., .42, .16), 34., 10.], [Vector3(-14, -9, -11), Color(1., .42, .16), 34., 9.], [Vector3(1, -1, 12), Color(1., .6, .32), 40., 5.]], house = [[Vector3(21, 35, -3), Color(1., .72, .42), 26., 7.], [Vector3(-26, 31, -9), Color(1., .7, .42), 20., 6.], [Vector3(-13, 31, 4), Color(.72, .62, 1.), 24., 5.]],
	exchange = [[Vector3(0, 10, -26), Color(1., .74, .44), 28., 1.8], [Vector3(-26, 9, 4), Color(1., .74, .44), 24., 1.6], [Vector3(26, 9, 4), Color(1., .74, .44), 24., 1.6]], temple = [[Vector3(0, 13, -8), Color(1., .74, .36), 20., 3.2]], walker = [[Vector3(0, 15, 6), Color(1., .66, .36), 28., 2.4], [Vector3(-20, 14, 8), Color(1., .5, .22), 20., 2.6]], wrecks = [[Vector3(-14, 8, 30), Color(1., .7, .4), 20., 2.4]]} # large soft lights for the halls, none with shadows: where, colour, reach, strength
var tip := 0. # which way the great scale leans
var knock := false
func _turn(d: float) -> void:
	haste = lerpf(haste, 1., 1. - exp(-d * .5))
	var bm = hung.get("qc_exchange_beam"); if bm and is_instance_valid(bm): # the great scale is never quite still, and its pans hang straight
		bm.rotation.z = tip + .05 * sin(clock * TAU / 14.); for k in 2: var pn = hung.get("qc_exchange_pan" + "ab"[k]); if pn and is_instance_valid(pn): pn.position = bm.transform * Vector3(-19. if k == 0 else 19., -.3, 0); pn.rotation.z = .018 * sin(clock * TAU / 5. + k)
	var ey = hung.get("qd_walker_eye"); if ey and is_instance_valid(ey) and not busy: ey.rotation.y = lerp_angle(ey.rotation.y, .26 * sin(clock * .4), 1. - exp(-d))
	var hm = hung.get("qc_forge_hammer"); if hm and is_instance_valid(hm) and not busy: # it goes on by itself, all day
		var c := fmod(clock, 5.2); var y := -2.62 * ((c / .36) * (c / .36) if c < .36 else clampf(1. - (c - .5) / 2.14, 0., 1.)); if c >= .36 and knock: knock = false; if at >= 0: Fx.sound(self, "clang", -9., .42, hm.global_position); Fx.burst(self, hm.global_position + Vector3.DOWN * 3., {n = 26, col = Color(6., 2.4, .5), size = .08, speed = 8., spread = 90., life = .9, glow = true})
		if c < .3: knock = true
		hm.position.y = AT.qc_forge_hammer[0].y + y
	for q in nodes: if q != null and q[2] != null: for v in q[5]:
		if v[1] == "t": var tw: float = clock * TAU / float(v[2][1]); v[0].position = v[3] + Vector3(0, .05 * sin(tw * 5.), float(v[2][0]) * sin(tw)); v[0].rotation = Vector3(0, 0, .02 * sin(tw * 4.)); continue
		if v[1] == "x!": v[0].position = v[3] + Vector3.RIGHT * float(v[2][0]) * sin(clock * TAU / float(v[2][1])); continue
		var ax: Vector3 = {x = Vector3.RIGHT, y = Vector3.UP, z = Vector3.BACK}[v[1]]
		if v[2] is Array: v[0].rotation = ax * float(v[2][0]) * sin(clock * TAU / float(v[2][1]))
		else: v[0].rotate_object_local(ax, float(v[2]) * d * haste)

## what is not always turning, by the place it belongs to: it hangs at the mark that has the last part of its name, and is moved by what one does there
const HANG := {exchange = ["qc_exchange_beam", "qc_exchange_pana", "qc_exchange_panb"], forge = ["qc_forge_hammer"], house = ["qc_house_curtaina", "qc_house_curtainb"], wrecks = ["qd_wrecks_capstan", "qd_wrecks_raise"], temple = ["qd_temple_disc_a", "qd_temple_disc_b", "qd_temple_disc_c", "qd_temple_door", "qd_temple_falls"], walker = ["qd_walker_eye", "qd_walker_claw", "qd_walker_lift"]}
const AT := {qc_exchange_beam = [Vector3(0, 34, 0), 0.], qc_forge_hammer = [Vector3(1, -10.9, 0), 0.], qc_house_curtaina = [Vector3(12, 33.84, -30), 0.], qc_house_curtainb = [Vector3(30, 33.84, -30), PI]} # those with no mark of their own; a and b at the end: two of the same
const STAND := ["qd_temple_door", "qd_wrecks_raise", "qd_walker_claw", "qd_walker_lift"] # of these, what one can bump into
var hung := {}
var suns := [0, 0, 0]
func _to(n: String, what: String, v: Variant, s: float, ease_ := Tween.TRANS_SINE) -> Tween:
	var h = hung.get(n); if h == null or not is_instance_valid(h): return null
	var tw := create_tween(); tw.tween_property(h, what, v, s).set_trans(ease_).set_ease(Tween.EASE_IN_OUT); return tw

# ---- the people
func _folk(i: int) -> void:
	var M: Dictionary = nodes[i][4]; var S: Array = M.get("stand", []); var tf: Transform3D = nodes[i][0].transform; var r := RandomNumberGenerator.new(); r.seed = 91 + i * 7; var way: String = ALL[D[i].id].way; var who_: Array = Towns.OWN.get(way, Towns.WHO); var rows := []; var mid := tf.origin
	var one := func(v: Vector3, face: float, pose: float) -> void:
		var Q: Array = Towns.LOOKS[way]; var k: int = who_[r.randi() % who_.size()]
		rows.append([k, v.x, v.z, .6, -1., 0., pose, v.x, 1., 0., face, v.y, 0., r.randf_range(.9, 1.05), r.randf() * .7, v.z, People.pack(Q[0][r.randi() % 4]), People.pack(Q[1][r.randi() % 3]), People.pack(Towns.HAIR[r.randi() % 8]), People.pack(Towns.SKIN[r.randi() % 8]), 0., v.y, 0., 0., 0.])
	for q: Vector3 in S:
		var n := r.randi_range(2, 3); var a := r.randf() * TAU
		for j in n: var b := a + j * TAU / n; one.call(tf * (q + Vector3(cos(b), 0, sin(b)) * .66), D[i].yaw + atan2(cos(b), sin(b)), 2. if j else 1.)
	for q: Vector3 in M.get("trade", []): one.call(tf * q, D[i].yaw + PI, 2.)
	main.people.guests(4, [], rows, mid)

# ---- what there is to do
func _low(i: int) -> Vector2: var v: Vector3 = nodes[i][0].transform * LOW; return Vector2(v.x, v.z)
func _close(p: Vector3, i: int, n: String, r := 2.6) -> bool:
	for q: Vector3 in nodes[i][4].get(n, []): var v: Vector3 = nodes[i][0].transform * q; if absf(v.y - p.y) < 2.4 and Vector2(v.x - p.x, v.z - p.z).length() < r: return true
	return false
func _look(i: int, p: Vector3, l: float) -> void:
	var id: String = D[i].id
	if D[i].up > 0. and absf(p.y - D[i].y) < 5. and Vector2(p.x, p.z).distance_to(_low(i)) < 4.2: out = ["Step up", _lift.bind(i, true)]; return
	if D[i].up > 0. and _close(p, i, "entry", 3.) and at == i: out = ["Step down", _lift.bind(i, false)]; return
	for a: String in ["lift_low", "lift_high"]: if _close(p, i, a, 2.4): out = ["Take the cage " + ("up" if a == "lift_low" else "down"), _ride.bind(i, "lift_high" if a == "lift_low" else "lift_low")]; return
	if _close(p, i, "act", 3.): out = [ALL[id].ask, Callable(self, "_do_" + id).bind(i)]; return
	if _close(p, i, "read"): out = ["Read", func(): main.ui.page(READ[id][0], READ[id][1])]; return
	if _close(p, i, "secret", 2.2) and not done.has(id + "?"): out = ["Pick it up", func(): done[id + "?"] = 1; save_(); Trade.coin += 150; Skills.gain("find", 250.); Fx.sound(self, "discover", -4., 1.2); main.ui.say("150 coins, and the feeling that somebody meant you to look here")]
func seek(_p: Vector3) -> String: return out[0] if out.size() and not busy else ""
func act() -> void: if out.size() and not busy: out[1].call(); out = []; t = .3
func _mark(i: int, n: String) -> Vector3: return nodes[i][0].transform * (nodes[i][4][n][0] as Vector3)
func _count(id: String) -> int:
	done[id] = int(done.get(id, 0)) + 1; save_()
	if done[id] == 1: Skills.gain("find", 300.)
	return done[id]
func _lift(i: int, up: bool) -> void:
	busy = true; Fx.sound(self, "discover", -8., 1.5); await main.behind._dim(1., .35); var q: Vector3 = _mark(i, "entry") + Vector3.UP * .3 if up else Vector3(_low(i).x, D[i].y + .9, _low(i).y)
	main.pl.warp(q, D[i].yaw + (0. if up else PI)); main.env.snap(main.pl.cam, q); Fx.ring(self, q, Color(1.8, 1.4, 3.2, .9), 6., .8); await main.behind._dim(0., .5); busy = false
func _do_white(_i: int) -> void:
	if Trade.coin < 1: main.ui.say("You would need a coin"); return
	Trade.coin -= 1; var n := _count("white"); Fx.sound(self, "chime", -10., 1.5); busy = true; main.ui.say("..."); await get_tree().create_timer(6.5).timeout; busy = false
	Fx.sound(self, "chime", -20., .5); main.pl.shake = .25 if n % 3 == 0 else 0.; main.ui.say(["You hear it land. It does not sound like water.", "It lands on something. The something sighs.", "A long way down, somebody says thank you."][(n - 1) % 3])
	if n == 3: Trade.coin += 200; Skills.gain("find", 300.); main.ui.announce("Change", "two hundred coins come up the well, warm", 56); main.ui.look_t = 6.
func _do_water(i: int) -> void:
	if Trade.coin < 1: main.ui.say("It wants a coin"); return
	Trade.coin -= 1; _count("water"); var p := _mark(i, "act"); busy = true; Fx.sound(self, "clang", -14., 1.6, p); var bar := [0, 7, 10, 12, 10, 7, 3, 5]; haste = 6.
	for k in 48: # twelve bars of something slow
		var b: int = [0, 0, 5, 0, 7, 0][k / 8]; Fx.sound(self, "chime", -9., .5 * pow(2., (b + bar[k % 8]) / 12.), p); if k % 4 == 0: Fx.sound(self, "low", -10., 1.2 * pow(2., b / 12.), p); Fx.flash(self, p + Vector3.UP * 1.4, Color.from_hsv(fmod(k * .13, 1.), .8, 1.), 5., 9., .3)
		await get_tree().create_timer(.21 if k % 2 else .33).timeout
		if at != i: break
	busy = false; if at == i: main.ui.say("Somebody at the back taps a glass, twice, which is applause here")
func _do_college(i: int) -> void: # the rings run, and show which way everything strange lies
	var n := _count("college"); haste = 26.; var p := _mark(i, "act"); Fx.sound(self, "relit", -4., 1.6, p); for k in 4: get_tree().create_timer(k * .5).timeout.connect(func(): Fx.ring(self, p + Vector3.UP * (1. + k), Color(1.8, 1.4, 3.2, .9), 8. + k * 7., 1.4))
	var got := 0; for k in Finds.near(D[i].x, D[i].z, 40000.): if got < 6 and not Finds.seen.has(k) and not Trade.maps.has(k): Trade.maps[k] = true; got += 1
	main.ui.say("The rings settle. You mark %d places on your map" % got if got else "The rings settle. They have nothing to add" if n > 1 else "The rings settle, all pointing at you")
func _do_evening(i: int) -> void:
	if w.night < .5: main.ui.say("The moons will not turn. A small sign says: after dark"); return
	var k := moons.find(0) if moons.has(0) else 0; if moons.min() > 0: moons = [0, 0, 0]
	var ok: bool = k != 0 or fmod(clock, 4.) < 2.4; moons[k] = 1 if ok else 0; if lock.size() == 3 and is_instance_valid(lock[k]): create_tween().tween_property(lock[k], "rotation:z", [PI, -PI, PI][k] if ok else .4, 1.4 if ok else .3).set_trans(Tween.TRANS_BACK)
	Fx.sound(self, "clang", -10., [1.2, 1., .8][k], _mark(i, "act"))
	if not ok: moons = [0, 0, 0]; main.ui.say("It slips back, amused"); return
	main.ui.say(["The first moon turns. It says it was first.", "The second moon turns.", "The third moon turns, and lets the first believe it."][k])
	if moons.min() > 0 and _count("evening") == 1: Trade.coin += 250; Fx.ring(self, _mark(i, "act"), Color(2.2, 1.2, 3.4, .9), 12., 1.4); Fx.sound(self, "discover", -2., .8); main.ui.announce("The Shutters Open a Little", "somebody hands you 250 coins and asks you not to mention it", 56); main.ui.look_t = 7.
func _do_exchange(i: int) -> void: # it weighs whoever stands on it, and pays the difference
	var n := _count("exchange"); var p := _mark(i, "act"); busy = true; Fx.sound(self, "clang", -8., .6, p); create_tween().tween_property(self, "tip", .16 if n & 1 else -.16, 2.6).set_trans(Tween.TRANS_SINE); await get_tree().create_timer(3.).timeout; busy = false
	Fx.sound(self, "chime", -8., 1.2, p); main.ui.say(["You weigh four stone more than you did as a promise. Two hundred and fifty coins", "Exactly the same as last time, it says, which nobody ever is", "The scale thinks about it for longer than is polite", "It would like it noted that you have been eating well"][0 if n == 1 else 1 + n % 3])
	if n == 1: Trade.coin += 250
	await get_tree().create_timer(2.).timeout; create_tween().tween_property(self, "tip", 0., 4.).set_trans(Tween.TRANS_SINE)
func _do_forge(i: int) -> void: # the hammer comes down, and what one carries is the hotter for it
	_count("forge"); busy = true; var p := _mark(i, "act"); var h = hung.get("qc_forge_hammer"); Fx.sound(self, "whoosh", -4., .4, p); _to("qc_forge_hammer", "position:y", AT.qc_forge_hammer[0].y + .5, 1.8); await get_tree().create_timer(2.1).timeout
	var tw := _to("qc_forge_hammer", "position:y", AT.qc_forge_hammer[0].y - 2.62, .22, Tween.TRANS_EXPO); if tw: await tw.finished
	main.pl.shake = 2.2; Fx.sound(self, "clang", 4., .32, p); Fx.sound(self, "low", 2., .5, p); var at_: Vector3 = h.global_position if h and is_instance_valid(h) else p; Fx.ring(self, at_, Color(4., 1.7, .4, .9), 26., 1.1); Fx.burst(self, at_, {n = 90, col = Color(6., 2.4, .5), size = .12, speed = 13., spread = 180., life = 1.4, glow = true})
	if main.fray: main.fray.glow = 100.; main.fray.hp = 100.
	busy = false; main.ui.say("It goes through the floor, and through you. Your blade is singing")
const PLAYS := [["A KING.  I have forgotten my line.", "A GHOST.  You are dead, sire. I have your line.", "A KING.  Then who has been ruling?", "(The audience is looked at.)"], ["A MAID.  There is somebody in the ninth chair.", "A BUTLER.  There is always somebody in the ninth chair.", "A MAID.  It is applauding.", "(It is.)"], ["A WIDOW.  Seven winters I have waited for the door.", "THE DOOR.  You might have pushed.", "(Snow. Curtain.)"]]
func _do_house(i: int) -> void: # a short play, by nobody
	var n := _count("house"); busy = true; Fx.sound(self, "chime", -6., 1.8, _mark(i, "act")); await get_tree().create_timer(1.2).timeout
	for c in "ab": _to("qc_house_curtain" + c, "scale:x", 1., 2.6)
	Fx.sound(self, "whoosh", -10., .5); await get_tree().create_timer(2.8).timeout
	for q: String in PLAYS[(n - 1) % 3]:
		if at != i: break
		main.ui.say(q); Fx.flash(self, _mark(i, "act") + Vector3(0, 3, 0), Color(.7, .6, 1.), 2., 9., 2.4); await get_tree().create_timer(3.4).timeout
	for c in "ab": _to("qc_house_curtain" + c, "scale:x", 1.64, 2.)
	Fx.sound(self, "whoosh", -10., .4); busy = false
	if n == 3: Trade.coin += 300; Skills.gain("find", 400.); main.ui.announce("The Whole Season", "three hundred coins have been left on your seat", 56); main.ui.look_t = 6.
func _do_wrecks(i: int) -> void: # what lies in the dock comes up a little, and drips
	var n := _count("wrecks"); busy = true; var p := _mark(i, "act"); _to("qd_wrecks_capstan", "rotation:y", TAU * 2.5, 7.); var h = hung.get("qd_wrecks_raise"); var y0: float = h.position.y if h else 0.
	for k in 7: get_tree().create_timer(k).timeout.connect(func(): Fx.sound(self, "clang", -14., .7 + .04 * k, p))
	_to("qd_wrecks_raise", "position:y", y0 + 6., 7.); await get_tree().create_timer(7.4).timeout; busy = false; if hung.has("qd_wrecks_capstan") and is_instance_valid(hung.qd_wrecks_capstan): hung.qd_wrecks_capstan.rotation.y = 0.
	if n == 1: Trade.coin += 300; Fx.sound(self, "discover", -3.); main.ui.announce("Salvage", "three hundred coins, one boot, and a cat that will not discuss it", 56); main.ui.look_t = 6.
	else: main.ui.say(["The cat is still on board. It does not want rescuing", "Up she comes. Down she will go. It is steady work", "More mud than last time. Somebody is adding mud"][n % 3])
	await get_tree().create_timer(14.).timeout; if at == i or at < 0: _to("qd_wrecks_raise", "position:y", y0, 9.)
func _sun(k: int, soft := true) -> void:
	var n: String = "qd_temple_disc_" + "abc"[k]; if not hung.has(n) or not is_instance_valid(hung[n]): return
	var a: float = 0. if suns[k] else [1.9, -2.5, 1.2][k]
	if soft: _to(n, "rotation:z", a, 2.4)
	else: hung[n].rotation.z = a
func _do_temple(i: int) -> void: # three discs; when they stand in one another the water remembers its way down
	var k := suns.find(0); if k < 0: main.ui.say("They stand as they should. You can hear the water all the way up"); return
	suns[k] = 1; busy = true; var p := _mark(i, "act"); Fx.sound(self, "low", -2., .6 + .1 * k, p); main.pl.shake = .4; _sun(k); await get_tree().create_timer(2.5).timeout; busy = false; Fx.sound(self, "clang", -8., .5 + .12 * k, p)
	if k < 2: main.ui.say(["The outer disc finds its notch.", "The second. Something under the floor lets go of something else."][k]); return
	var n := _count("temple"); if hung.has("qd_temple_falls") and is_instance_valid(hung.qd_temple_falls): hung.qd_temple_falls.visible = true
	Fx.sound(self, "relit", 0., .5, p); Fx.ring(self, p + Vector3.UP, Color(3.4, 2.5, .8, .9), 60., 3.); var d_ = hung.get("qd_temple_door"); if d_ and is_instance_valid(d_): _to("qd_temple_door", "position:y", d_.position.y - 5., 5.); main.pl.shake = .9
	main.ui.announce("The Water Comes Down", "every edge of the temple runs, and a door has gone into the floor", 56); main.ui.look_t = 7.
	if n == 1: Trade.coin += 250; Skills.gain("find", 300.)
func _do_walker(i: int) -> void: # it is quite dead
	var n := _count("walker"); busy = true; var p := _mark(i, "act"); for k in 5: get_tree().create_timer(k * .45).timeout.connect(func(): Fx.sound(self, "clang", -10., .5 + .08 * k, p))
	await get_tree().create_timer(2.6).timeout; Fx.sound(self, "low", 4., .32, p); Fx.sound(self, "relit", 0., .3, p); main.pl.shake = 1.6; haste = 12.; var e = hung.get("qd_walker_eye")
	if e and is_instance_valid(e): _to("qd_walker_eye", "rotation:y", .7 if n & 1 else -.7, 3.); Fx.flash(self, e.global_position, Color(1., .62, .25), 40., 90., 5.)
	_to("qd_walker_claw", "rotation:x", -.56, 3.); await get_tree().create_timer(3.6).timeout; var tw := _to("qd_walker_claw", "rotation:x", 0., .4, Tween.TRANS_EXPO); if tw: await tw.finished
	main.pl.shake = 2.4; Fx.sound(self, "low", 4., .5, p); busy = false; main.ui.say(["Nobody looks up. Nobody ever looks up", "Somebody straightens a picture, without comment", "A child waves at it. A hand comes down and lowers the child's"][(n - 1) % 3]); _to("qd_walker_eye", "rotation:y", 0., 5.)
	if n == 2: Trade.coin += 200; main.ui.announce("Hush Money", "two hundred coins, and nobody saw anything", 56); main.ui.look_t = 6.
func _ride(i: int, a: String) -> void: # the cage of Old Forty
	busy = true; Fx.sound(self, "clang", -8., .8); await main.behind._dim(1., .35); await get_tree().create_timer(.6).timeout; var cg = hung.get("qd_walker_lift"); if cg and is_instance_valid(cg): cg.position = nodes[i][4][a][0]
	main.pl.warp(_mark(i, a) + Vector3.UP * .4, D[i].yaw); main.env.snap(main.pl.cam, _mark(i, a)); Fx.sound(self, "clang", -8., 1.); await main.behind._dim(0., .5); busy = false
func _do_order(i: int) -> void: # it goes through you, and through the weather
	_count("order"); var p := _mark(i, "act"); main.pl.shake = 1.6; Fx.sound(self, "relit", 3., .35, p); Fx.sound(self, "low", 0., .5, p); haste = 9.
	for k in 7: get_tree().create_timer(k * .5).timeout.connect(func(): Fx.ring(self, p + Vector3.UP * 2., Color(3., 2.1, .9, .8), 12. + k * 22., 2.2))
	main.env.weather = "Clear"; main.env.next_w = 260.; if main.fray: main.fray.hp = 100.; main.fray.sips = Fray.SIPS; main.fray.glow = 100.
	await get_tree().create_timer(3.).timeout; main.ui.say("Nobody looks round. The clouds do")
var net: Node3D
func _net(n: Node3D, open: bool) -> void:
	if net and is_instance_valid(net): net.queue_free()
	var f := "qa_fair_net_open" if open else "qa_fair_net"; net = null; if not ResourceLoader.exists("res://models/%s.glb" % f): return
	net = Node3D.new(); n.add_child(net); _put(f, net, false); for q in nodes: if q != null and q[2] == n: net.position = q[4].get("net", [Vector3.ZERO])[0]
var full := 0. # when the net will have been filled again
func _do_fair(i: int) -> void: # everything the city has folded in a year comes down at once
	if clock < full: main.ui.say("They are still folding. Try again in %d seconds" % int(full - clock)); return
	full = clock + 240.; _count("fair"); Fx.sound(self, "clang", -4., .8, _mark(i, "act")); await get_tree().create_timer(.5).timeout; if at != i or nodes[i][2] == null: return
	_net(nodes[i][2], true); Fx.sound(self, "whoosh", 0., .5); Fx.sound(self, "discover", -4.); var c: Vector3 = nodes[i][4].act[0]; var top: AABB = AABB(net.position + net.get_child(0).get_aabb().position, net.get_child(0).get_aabb().size) if net and net.get_child_count() else AABB(c + Vector3(-6, 11, -6), Vector3(12, 1, 12)); if papers.size(): return
	var pm: Mesh = model("qa_fair_paper").mesh if ResourceLoader.exists("res://models/qa_fair_paper.glb") else null
	for k in 110:
		var v := MeshInstance3D.new(); v.mesh = pm; v.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; nodes[i][2].add_child(v); v.position = top.position + Vector3(randf() * top.size.x, randf() * top.size.y + randf() * 7., randf() * top.size.z); v.scale = Vector3.ONE * randf_range(.8, 1.4); papers.append([v, randf() * TAU, randi_range(2, 9) if k % 25 else 60, c.y + .22, 0.])
func _fall(d: float) -> void:
	if papers.is_empty(): return
	var p: Vector3 = main.pl.global_position
	for q in papers.duplicate():
		var v: MeshInstance3D = q[0]; if not is_instance_valid(v): papers.erase(q); continue
		q[4] += d
		if v.position.y > q[3]: v.position += Vector3(sin(clock * 1.7 + q[1]) * .9, -1.7 - .5 * sin(clock * 2.3 + q[1]), cos(clock * 1.3 + q[1]) * .9) * d; v.rotation = Vector3(sin(clock + q[1]) * .4, clock * .6 + q[1], cos(clock * 1.2 + q[1]) * .4); if v.position.y < q[3]: v.position.y = q[3]
		if v.global_position.distance_to(p + Vector3.UP * .8) < 1.35: Trade.coin += q[2]; Fx.sound(self, "chime", -14., randf_range(1.4, 2.1), v.global_position); Fx.burst(self, v.global_position, {n = 8, col = Color(4., 2.6, .8), size = .06, speed = 2., spread = 180., life = .5, glow = true}); v.queue_free(); papers.erase(q)
		elif q[4] > 95.: v.queue_free(); papers.erase(q)
