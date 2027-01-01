class_name Hold extends Node3D
## The Stillwatch, one great fortress in Thornwick, fought through from the ditch to the crown of its tower (models ck_*, tools/keep.py; the site and the track to it: tools/stronghold.py; its garrison: tools/kept.py).
## One way leads up through it, and twice a lever opens a shorter way back. The lamps are where one rests: the flask fills, and everybody who was put down stands up again, except the two masters. What has been opened stays open.
## The six parts share one origin. fray.gd asks this node, as its `pit`, where the floor is and what is in the way: there are several floors here, one above the other.
const PART := ["gate", "ward", "rise", "hall", "tower"]
const NEAR := 1300.
const SEEN := 34000.
const FOE := {guard = "warder pike warder pike warder bolt", shoot = "bolt", big = "maul", hound = "mastiff", cens = "censer"}
const TIER := 1.15
const READ := [["On the Lintel", "The keep stands down when the king comes back to say so."], ["A Roster", "Every name has been crossed out in the same hand, and written in again underneath, in the same hand."], ["In the Forge", "Four hundred swords ordered. Three hundred and ninety-nine made. The smith kept working on the last one, and kept working on it."],
	["In the Chapel", "We asked how long we should keep the watch. Nobody was able to tell us it was over. We took that for an answer."], ["Under the Kneeling King", "He came back once. Nobody knew him without the crown, and the order was to open to nobody."], ["Beside the Throne", "The keys are all there. He has tried every one of them on himself."]]
static var S := {gate = false, lift = false, gaunt = false, castellan = false, fire = false, rest = 0, chests = {}, reads = {}, been = false}
static var D := {} # keep.json
var main; var w: World; var pl: Player
static var within := false
var here := false # inside the walls, or on the way up to them
var root: Node3D
var org := Vector2.INF
var near: Node3D
var far: MeshInstance3D
var parts := {}
var marks := {} # name -> places, in the measure of the fortress
var port: Node3D; var lift: Node3D; var doors: Array[Node3D] = []; var lift_y := 0.; var lift_to := 0.
var levers := {}
var lamps := []
var lights := []
var flame: Node3D
var chests := []
var groups := [] # [name, middle, [[kind, place], ...], how far they go]
var gone := {} # groups put down since the last rest
var out := [] # what E would do: [what it says, what is done]
var busy := false
var t := 0.
var ref := 0. # height at which fray.gd is asking
var who := {} # which camp it is asking for
var asked := false

static func load_() -> Dictionary:
	if D.is_empty() and FileAccess.file_exists("res://world/keep.json"): D = JSON.parse_string(FileAccess.get_file_as_string("res://world/keep.json"))
	return D
func setup(m) -> void:
	main = m; w = m.world; pl = m.pl; load_(); var c := ConfigFile.new()
	if not Letters.quiet and c.load("user://hold.cfg") == OK: S.merge(c.get_value("h", "s", {}), true)
func save_() -> void:
	if Letters.quiet: return
	var c := ConfigFile.new(); c.set_value("h", "s", S); c.save("user://hold.cfg")
static func exists() -> bool: return not D.is_empty() and ResourceLoader.exists("res://models/ck_far.glb")
func model(n: String) -> Dictionary:
	var e := w.load_asset(n); if not Foe.skinned.has(n): Foe.skinned[n] = true; for q in [e.mesh, e.det, e.far]: if q: w.skin_mesh(q)
	return e
func _part(n: String, hold: Node3D, solid := true) -> Dictionary:
	var e := model(n); var m := MeshInstance3D.new(); m.mesh = e.mesh; hold.add_child(m)
	if e.det: var q := MeshInstance3D.new(); q.mesh = e.det; q.visibility_range_end = 60.; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; hold.add_child(q)
	if solid and e.shapes.size():
		var b := AnimatableBody3D.new() if n in ["ck_lift", "ck_port", "ck_door"] else StaticBody3D.new(); if b is AnimatableBody3D: b.sync_to_physics = false # or what is solid stays behind when its parent moves
		hold.add_child(b)
		for s in e.shapes: var c := CollisionShape3D.new(); if s is ConcavePolygonShape3D: s.backface_collision = true; c.shape = s; b.add_child(c)
	return e
func m1(n: String, i := 0) -> Vector3: return root.global_transform * (marks[n][i] as Vector3) if marks.has(n) and i < marks[n].size() else Vector3.INF
func inside(p: Vector3) -> Vector3: return root.global_transform.affine_inverse() * p

# ---- there and gone again
func update(d: float) -> void:
	if not exists() or w.land == null: return
	visible = main.env.beyond.is_empty()
	if not visible: _off(); return
	if root == null:
		if not asked: asked = true; for n in PART + ["far", "port", "lift", "door", "lever", "lamp", "chest", "chest_open"]: ResourceLoader.load_threaded_request("res://models/ck_%s.glb" % n)
		if ResourceLoader.load_threaded_get_status("res://models/ck_far.glb") == ResourceLoader.THREAD_LOAD_IN_PROGRESS: return
		root = Node3D.new(); add_child(root); far = MeshInstance3D.new(); var e := model("ck_far"); far.mesh = e.mesh; far.visibility_range_end = SEEN; far.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; root.add_child(far)
	if org != w.land.org: org = w.land.org; root.transform = Transform3D(Basis(Vector3.UP, D.yaw), Vector3(D.x - org.x, D.y, D.z - org.y)); _follow()
	var p: Vector3 = pl.cam.global_position if pl.cam_free else pl.global_position; var l := Vector2(p.x - root.position.x, p.z - root.position.z).length()
	if near == null and l < NEAR: _on()
	elif near and l > NEAR + 300.: _off_near()
	if near == null: _off(); return
	far.visible = false; var q := inside(pl.global_position); var was := here; here = not pl.cam_free and absf(q.x) < 84. and q.z > -146. and q.z < 152. and q.y > -4.
	within = here
	if here and not was: _enter()
	elif was and not here: _off()
	_move(d); t -= d; if t > 0.: return
	t = .15; out = []; if here: _look(q)
func _off() -> void:
	if not here and (main.fray == null or main.fray.pit != self): return
	here = false; within = false; if main.fray and main.fray.pit == self: main.fray.pit = null; _strike()
func _off_near() -> void: w.land.wilds._lamps(lights, false); lights = []; near.queue_free(); near = null; far.visible = true; port = null; lift = null; doors = []; levers = {}; lamps = []; chests = []; flame = null; marks = {}; _off()
func _follow() -> void: # everything was moved back towards the middle of the world
	if near == null: return
	w.land.wilds._lamps(lights, false); _light()
func _light() -> void:
	lights = []; for q: Vector3 in marks.get("warm", []): lights.append([root.transform * q, "warm"])
	w.land.wilds._lamps(lights, true)
func _on() -> void:
	near = Node3D.new(); root.add_child(near); marks = {}
	for n: String in PART: for a in _part("ck_" + n, near).anchors: (marks.get_or_add(a[0], []) as Array).append(a[1])
	port = Node3D.new(); near.add_child(port); _part("ck_port", port); port.position = Vector3(0, 9. if S.gate else 0., 76)
	lift = Node3D.new(); near.add_child(lift); _part("ck_lift", lift); lift_y = 0. if S.lift else 16.; lift_to = lift_y; lift.position = Vector3(30, lift_y, -9)
	for s in [-1., 1.]: var h := Node3D.new(); near.add_child(h); h.position = Vector3(3.5 * s, 16, -51); var k := Node3D.new(); h.add_child(k); k.rotation.y = PI * float(s > 0.); _part("ck_door", k); doors.append(h); if S.castellan or S.gaunt or not Play.game: h.rotation.y = -1.6 * s
	for n in ["gate", "lift"]: if marks.has("lever_" + n): var v := Node3D.new(); near.add_child(v); v.position = marks["lever_" + n][0]; _part("ck_lever", v); levers[n] = v; if S[n]: v.rotation.x = .35
	for q: Vector3 in marks.get("rest", []): var v := Node3D.new(); near.add_child(v); v.position = q; _part("ck_lamp", v); var o := OmniLight3D.new(); o.position.y = 2.1; o.light_color = Color(1., .80, .50); o.omni_range = 9.; o.light_energy = 1.6; v.add_child(o); lamps.append(v)
	for i in marks.get("chest", []).size(): var v := Node3D.new(); near.add_child(v); v.position = marks.chest[i]; _part("ck_chest_open" if S.chests.has(i) else "ck_chest", v); chests.append(v)
	_light(); if S.fire: _burn()
	groups = []
	var L := []
	for k: String in FOE:
		var kinds: PackedStringArray = String(FOE[k]).split(" "); var i := 0
		for q: Vector3 in marks.get(k, []): L.append([kinds[i % kinds.size()], q]); i += 1
	while L.size(): # those who stand near one another on one floor belong together
		var g := [L.pop_back()]; var j := 0
		while j < L.size():
			var by := false; for q in g: if (q[1] as Vector3).distance_to(L[j][1]) < 15. and absf(q[1].y - L[j][1].y) < 3.: by = true
			if by and g.size() < 5: g.append(L.pop_at(j)); j = 0
			else: j += 1
		var c := Vector3.ZERO; for q in g: c += q[1] / g.size()
		groups.append(["", c, g])
	if marks.has("boss"): groups.append(["castellan", marks.boss[0], [["castellan", marks.boss[0]]]])
	if marks.has("rest") and marks.rest.size() > 1: var c: Vector3 = Vector3(0, 16, -19); groups.append(["gaunt", c, [["gaunt", c]]])

# ---- who is in it
func key_(i: int) -> Vector2i: return Vector2i(1 << 25, i)
func _enter() -> void:
	if main.fray: main.fray.pit = self
	if pl.mount != "": pl.set_mount("")
	_stand(); S.been = true
func _strike() -> void:
	for i in groups.size(): if main.fray.camps.has(key_(i)): main.fray.strike_camp(key_(i))
func _stand() -> void: # all who are not lying down
	if main.fray == null or not main.fray.hard: return
	for i in groups.size():
		var g: Array = groups[i]; if gone.has(i) or main.fray.camps.has(key_(i)) or g[0] != "" and S[g[0]]: continue
		if not Foe.KIND.has(g[2][0][0]) or not Play.game and g[0] == "": continue
		var F: Fray = main.fray; var c0: Vector3 = root.transform * (g[1] as Vector3); var c := {mid = Vector2(c0.x + org.x, c0.z + org.y), foes = [], node = Node3D.new(), lit = false, key = key_(i), zone = "The Stillwatch", woke = false, y = c0.y, pit = i}; F.add_child(c.node); F.camps[key_(i)] = c
		var j := 0
		for q in g[2]: var v: Vector3 = root.transform * (q[1] as Vector3); var f := Foe.new(); F.add_child(f); f.setup(F, q[0], Vector3(v.x - c0.x, v.y, v.z - c0.z), i * 977 + j * 7919 + 5, TIER * (1. + .3 * float(g[1].y > 8.))); c.foes.append(f); j += 1
		F._put(c)
func cleared(i: int) -> void:
	gone[i] = true; var g: Array = groups[i]; if g[0] == "": return
	S[g[0]] = true; save_(); main.fray.hp = 100.; main.fray.sips = Fray.SIPS; await get_tree().create_timer(1.2).timeout; if near == null: return
	if g[0] == "gaunt": main.ui.announce("Ser Nobody Stands Down", "the great doors were never locked. He was", 62); _swing()
	else: main.ui.announce("The Castellan Stands Down", "four hundred years, and nobody had come to say that it was over", 62); Fx.sound(self, "relit", 0., .7); Trade.coin += 500; Skills.gain("blade", 1500.); for k in ["c_warden", "g_warden", "l_warden"]: if not Wear.own.has(k): main.wear.give(k); break
	main.ui.look_t = 8.; pl.shake = .8
func _swing() -> void:
	Fx.sound(self, "stomp", 0., .5, doors[0].global_position)
	for i in 2: create_tween().tween_property(doors[i], "rotation:y", 1.6 * [1., -1.][i], 3.2).set_trans(Tween.TRANS_QUAD)

# ---- what fray.gd wants to know
func _cast(a: Vector3, b: Vector3) -> Dictionary: var q := PhysicsRayQueryParameters3D.create(a, b); q.exclude = [pl.get_rid()]; q.hit_back_faces = false; return get_world_3d().direct_space_state.intersect_ray(q)
func ask(c: Dictionary, f: Foe) -> void: who = c; ref = f.at.y - f.lift - (f.hover() if f.fam == "glare" else 0.) # before anything is asked about somebody
func ground(x: float, z: float, y := NAN) -> float:
	var r := ref if is_nan(y) else y; var h := _cast(Vector3(x, r + 1.5, z), Vector3(x, r - 7., z)); return h.position.y if h.size() else r # not ready yet, or over an edge: stay where you are
func wall(a: Vector3, b: Vector3, r: float) -> bool:
	var v := b - a; v.y = 0.; if v.length() < .0001: return false
	if _cast(a + Vector3.UP * 1.1, a + Vector3.UP * 1.1 + v + v.normalized() * r).size(): return true
	var e := a + v + v.normalized() * r * .6; return _cast(Vector3(e.x, ref + 1.5, e.z), Vector3(e.x, ref - 1.3, e.z)).is_empty() # nor over an edge
func sees(a: Vector3, b: Vector3) -> bool: return absf(a.y - b.y) < 6. and _cast(a + Vector3.UP * 1.7, b + Vector3.UP * 1.3).is_empty()
func shut(a: Vector3, b: Vector3) -> bool: return a != Vector3.ZERO and a.distance_to(b) < 6. and a.distance_to(b) > .001 and _cast(a, b).size() > 0
func keep(f: Foe) -> void:
	var v := Vector2(f.at.x - f.home.x, f.at.z - f.home.z); var r := 24. if not f.D.has("boss") else 17.; if v.length() > r: v = v.limit_length(r); f.at.x = f.home.x + v.x; f.at.z = f.home.z + v.y
func again() -> void: rest(true)
func rest(fell := false) -> void: # everybody stands up again; so do you
	if near == null: return
	var i := clampi(S.rest, 0, maxi(lamps.size() - 1, 0)); _strike(); gone = {}; main.fray.hp = 100.; main.fray.sips = Fray.SIPS; main.fray.wind = 100.
	if fell and lamps.size(): var q: Vector3 = lamps[i].position + (Vector3(-2.2, .3, 0) if lamps[i].position.x > 30. else Vector3(0, .3, 2.2)); pl.warp(root.transform * q, D.yaw + (PI * .5 if i == 0 else 0.)); main.env.snap(pl.cam, pl.global_position)
	_stand()

# ---- what there is to do
func _near(p: Vector3, q: Vector3, r := 2.4) -> bool: return absf(p.y - q.y) < 2.5 and Vector2(p.x - q.x, p.z - q.z).length() < r
func _look(q: Vector3) -> void:
	for i in lamps.size(): if _near(q, lamps[i].position): out = ["Rest", _sit.bind(i)]; return
	for n: String in levers: if not S[n] and _near(q, levers[n].position): out = ["Pull it", _pull.bind(n)]; return
	if S.lift and absf(q.x - 30.) < 2.8 and absf(q.z + 9.) < 2.8 and absf(q.y - lift_y) < 1. and lift_y == lift_to: out = ["Up" if lift_y < 8. else "Down", func(): _ride(16. if lift_y < 8. else 0.)]; return
	if S.lift and lift_y == lift_to: for e in [[Vector3(30, 0, -3.4), 0.], [Vector3(30, 16, -14.6), 16.]]: if _near(q, e[0], 2.6) and absf(lift_y - e[1]) > 1.: out = ["Call the lift", func(): _ride(e[1])]; return
	for i in chests.size(): if Play.game and not S.chests.has(i) and _near(q, chests[i].position): out = ["Open", _open.bind(i)]; return
	var R: Array = marks.get("read", []); for i in R.size(): if _near(q, R[i], 2.2): out = ["Read", func(): S.reads[i] = true; save_(); main.ui.page(READ[i % READ.size()][0], READ[i % READ.size()][1])]; return
	if marks.has("fire") and not S.fire and (S.castellan or not Play.game) and _near(q, marks.fire[0], 5.): out = ["Light it", _kindle]; return
	if marks.has("fire") and not S.fire and _near(q, marks.fire[0], 5.): out = ["", Callable()]; main.ui.say("Somebody below still has the watch")
func seek(_p: Vector3) -> String: return out[0] if out.size() else ""
func act() -> void: if out.size() and out[1].is_valid() and not busy: out[1].call(); t = 0.
func _sit(i: int) -> void: S.rest = i; save_(); rest(); Fx.sound(self, "chime", -6.); main.ui.announce("Rested", "the flask is full, and everybody you put down has stood up again" if groups.size() else "", 50); main.ui.look_t = 5.; Fx.burst(self, lamps[i].global_position + Vector3.UP * 2.1, {n = 40, col = Color(4., 2.6, 1.), size = .08, speed = 2., spread = 180., life = 1.4, glow = true})
func _pull(n: String) -> void:
	S[n] = true; save_(); create_tween().tween_property(levers[n], "rotation:x", .35, .5); Fx.sound(self, "clang", 0., .5, levers[n].global_position); pl.shake = .6; await get_tree().create_timer(.6).timeout; if near == null: return
	if n == "gate": create_tween().tween_property(port, "position:y", 9., 5.).set_trans(Tween.TRANS_SINE); Fx.sound(self, "stomp", 2., .5, port.global_position); main.ui.announce("The Gate Is Open", "from the inside, which is the only side it opens from", 56)
	else: _ride(0.); main.ui.announce("The Lift Remembers", "it goes down to the first lamp", 56)
	main.ui.look_t = 6.
func _ride(to: float) -> void: lift_to = to; Fx.sound(self, "clang", -2., .45, lift.global_position); Fx.sound(self, "low", -2., .8, lift.global_position)
func _move(d: float) -> void:
	if lift and lift_y != lift_to: lift_y = move_toward(lift_y, lift_to, d * 4.); lift.position.y = lift_y; if lift_y == lift_to: Fx.sound(self, "clang", -4., .6, lift.global_position); pl.shake = maxf(pl.shake, .25)
func _open(i: int) -> void:
	S.chests[i] = true; save_(); for c in chests[i].get_children(): c.queue_free()
	_part("ck_chest_open", chests[i]); var n := 90 + 45 * i; Trade.coin += n; Skills.gain("find", 60.); Fx.sound(self, "discover", -8., 1.3); Fx.burst(self, chests[i].global_position + Vector3.UP * .7, {n = 40, col = Color(4., 2.8, .9), size = .08, speed = 3., spread = 40., life = 1., glow = true})
	var k: String = ["", "s_ash", "", "g_rime", "", "g_ash", "l_rime"][i % 7]; if k != "" and Wear.has(k) and not Wear.own.has(k): main.wear.give(k)
	else: main.ui.say("%d coins" % n)
func _burn() -> void:
	flame = Node3D.new(); near.add_child(flame); flame.position = marks.fire[0] + Vector3.UP * 1.6; var o := OmniLight3D.new(); o.light_color = Color(1., .70, .36); o.omni_range = 70.; o.light_energy = 14.; o.position.y = 4.; flame.add_child(o)
	Fx.burst(flame, flame.global_position, {n = 220, col = Color(5., 2.2, .5), col2 = Color(2., .3, .05, 0.), size = .9, speed = 5., spread = 14., grav = Vector3(0, 5., 0), life = 1.7, loop = true, glow = true, box = Vector3(1.8, .3, 1.8), grow = .2}); Fx.burst(flame, flame.global_position, {n = 90, col = Color(5., 2.6, .7), col2 = Color(3., .8, .1, 0.), size = .12, speed = 7., spread = 26., grav = Vector3(.8, 3., 0), life = 4.5, loop = true, glow = true, box = Vector3(2, .5, 2)})
func _kindle() -> void: # the watch is over, and everybody for thirty kilometres can see it
	S.fire = true; save_(); _burn(); Fx.sound(self, "relit", 3., .6); pl.shake = 1.2; var c: Vector3 = flame.global_position; for i in 6: get_tree().create_timer(i * .35).timeout.connect(func(): Fx.ring(self, c + Vector3.UP * i * 3., Color(3., 1.9, .8, .9), 14. + i * 14., 1.8))
	Fx.flash(self, c, Color(1., .8, .45), 30., 160., 2.4); var n := 0; for k in Finds.near(D.x, D.z, 30000.): if not Finds.seen.has(k) and not Trade.maps.has(k): Trade.maps[k] = true; n += 1
	main.ui.announce("The Watch Is Over", "you light the crown of the Stillwatch, and mark %d places that you can see from it" % n, 66); main.ui.look_t = 11.; Trade.coin += 500; Skills.gain("find", 1200.)
