class_name Home extends Node3D
## Every house in the towns of the wide world can be entered. Twenty-eight homes (models in_WAY_a to _d, tools/homes.py, homes2.py), four for each way of building; which one is behind a door, who is in and what the light is doing depends on the house and the hour.
## Like the places behind the lone doors (elsewhere.gd) a home hangs three kilometres above its own doorstep. Kept in user://homes.cfg: what has been looked at on whose shelf.
const HIGH := 3200.
const KEYS := {down = ["ffe2b0", "ffb060"], north = ["d8e6ff", "ff9c50"], sand = ["ffe8c0", "ffb868"], steppe = ["ffe4bc", "ffa858"], lamp = ["f0e0ff", "ffc070"], glow = ["c8e8ff", "b0a0ff"], kiln = ["ffd8b0", "ff8a48"]} # daylight, lamplight
const BIDE := ["Somebody has gone to the trouble of a fire", "The door was only on the latch"]
static var looked := {} # shelves
var main
var w: World
var pl: Player
var said := {} # tools/homes.py: what is said of each home, and of what lies on its shelf
var at := "" # which home we are in
var door := {} # the door we stand before: {id, way, x, z, yaw}
var room: Node3D
var spin: Node3D
var marks := {}
var goods := [] # in a shop: [what, where, for how much, its node]
var from := Vector3.ZERO
var from_yaw := 0.
var busy := false
var look := 0.
var asked := ""
var visits := 0
static func any() -> bool: return ResourceLoader.exists("res://models/in_down_a.glb")

func setup(m) -> void:
	main = m; w = m.world; pl = m.pl
	if FileAccess.file_exists("res://world/homes.json"): said = JSON.parse_string(FileAccess.get_file_as_string("res://world/homes.json"))
	var c := ConfigFile.new(); if not Letters.quiet and c.load("user://homes.cfg") == OK: looked = c.get_value("h", "looked", {})
func save_() -> void:
	if Letters.quiet: return
	var c := ConfigFile.new(); c.set_value("h", "looked", looked); c.save("user://homes.cfg")

# ---- the doors
static func lived(n: String) -> bool: return n.begins_with("hs_") or n.ends_with("_ta") or n.ends_with("_tb") or n.begins_with("hm_") and (n.ends_with("00") or n.ends_with("01"))
func _find(p: Vector3) -> Dictionary: # the house whose front we are standing at
	var T: Towns = w.land.wilds.towns if w.land.wilds else null; if T == null: return {}
	var best := {}; var bd := 1e9
	for k: String in T.up:
		var u: Dictionary = T.up[k]
		if u.has("quarter") and u.done: # one of the many round the old town
			var me := Vector2(p.x + w.land.org.x, p.z + w.land.org.y); if absf(u.x - me.x) > 110. or absf(u.z - me.y) > 110.: continue
			for q: Array in u.items:
				var c := Vector2(q[1], q[2]); if c.distance_squared_to(me) > 200. or not lived(q[0]): continue
				var v := me - c; var s: float = q[4]; var lx := v.x * cos(q[3]) - v.y * sin(q[3]); var lz := v.x * sin(q[3]) + v.y * cos(q[3]); var b: AABB = T.size[q[0]]; var e := lz - b.end.z * s
				if absf(lx - b.get_center().x * s) < b.size.x * s * .36 and e > -2.6 and e < 2.2 and v.length() < bd: bd = v.length(); best = {id = "c%d_%d" % [roundi(c.x), roundi(c.y)], way = String(q[0]).get_slice("_", 1), x = c.x, z = c.y, yaw = q[3], seed = absi(roundi(c.x) * 131 + roundi(c.y) * 7919), shop = false}
			continue
		if not u.has("town") or not u.done or u.has("desk"): continue
		var t: Dictionary = u.town; var me := Vector2(p.x + w.land.org.x, p.z + w.land.org.y); if Vector2(u.x, u.z).distance_to(me) > t.r + 60.: continue
		for i in u.plan.size():
			var q: Array = u.plan[i]; if not lived(q[0]): continue
			var c := T.where_(t, q[1], q[2]); if c.distance_squared_to(me) > 400.: continue
			var a: float = t.a + q[3]; var v := me - c; var s: float = q[4]; var lx := v.x * cos(a) - v.y * sin(a); var lz := v.x * sin(a) + v.y * cos(a); var b: AABB = T.size[q[0]]; var e := lz - b.end.z * s
			if absf(lx - b.get_center().x * s) < b.size.x * s * .36 and e > -2.6 and e < 2.2 and v.length() < bd: bd = v.length(); best = {id = "%d_%d" % [t.i, i], way = t.way, x = c.x, z = c.y, yaw = a, seed = int(t.i) * 7919 + i * 131, shop = i == Shop.house(u) and ResourceLoader.exists("res://models/in_%s_s.glb" % t.way)}
	return best
func which(d: Dictionary) -> String: return "%s_%s" % [d.way, "s" if d.get("shop", false) else "abcd"[(int(d.seed) >> 1) & 3]]
func seek(p: Vector3) -> String:
	if busy: return ""
	if at != "":
		var q := p - room.position
		if marks.has("door") and Vector2(q.x - marks.door[0].x, q.z - marks.door[0].z).length() < 1.3: return "Go out"
		for i in goods.size(): if Vector2(q.x - goods[i][1].x, q.z - goods[i][1].z).length() < 1.7 and absf(q.y - goods[i][1].y) < 2.5 and not Wear.own.has(goods[i][0]): return "Buy %s, %d coins" % [Wear.ALL[goods[i][0]][0], goods[i][2]] if Play.game else "Try on %s" % Wear.ALL[goods[i][0]][0]
		if Play.game and goods.size() and marks.has("host") and q.distance_to(marks.host[0]) < 2.6: return "Speak to " + Shop.KEEPER[at.get_slice("_", 0)]
		if marks.has("find") and q.distance_to(marks.find[0]) < 2.4 and not looked.has(at): return "Look at " + String(said.get(at, {}).get("find", "the thing on the shelf")).to_lower()
		if marks.has("bed") and marks.bed.any(func(b_): return Vector2(q.x - b_.x, q.z - b_.z).length() < 1.6): return "Sleep until morning"
		if Play.game and marks.has("hearth") and q.distance_to(marks.hearth[0]) < 1.5: return "Cook something"
		return ""
	return "" if door.is_empty() else "Go in" if not door.get("shop", false) else "Go in to " + Shop.KEEPER[door.way]
func act() -> void:
	var s := seek(pl.global_position)
	if s.begins_with("Go in"): enter(door)
	elif s == "Go out": leave()
	elif s.begins_with("Buy") or s.begins_with("Try"): _buy()
	elif s.begins_with("Speak"): var way := at.get_slice("_", 0); main.trade.open("merchant", [said.get(at, {}).get("name", "The shop"), Shop.SAYS[way][visits % 2]])
	elif s.begins_with("Look"): _look()
	elif s.begins_with("Sleep"): _sleep()
	elif s != "": main.trade.open("maid", ["The hearth", "The pan is still warm. Nobody will mind."])

func update(d: float) -> void:
	var p := pl.global_position
	if at == "":
		look -= d; if look > 0. or busy: return
		look = .3; door = {}
		if not w.land.away(p.x, p.z) or main.env.beyond.size() or not any() or pl.mount != "" or p.y > w.height(p.x, p.z) + 6.: return
		door = _find(p); if door.size() and asked != which(door): asked = which(door); ResourceLoader.load_threaded_request("res://models/in_%s.glb" % asked)
		return
	var q := p - room.position
	if q.length() > 300. and not pl.cam_free: _clear(); return # gone by the map
	if spin: spin.get_child(0).rotate_object_local(Vector3.BACK if at == "lamp_c" else Vector3.UP, d * .12)
	for g in goods: g[3].get_child(0).rotate_y(d * .45); g[3].visible = not Wear.own.has(g[0])
	_light()
	if not busy and not pl.cam_free and (q.y < -5. or Vector2(q.x, q.z).length() > 30.): pl.warp(room.position + marks.door[0] + Vector3(0, .3, -1.6), 0.)

func keep(p: Vector3) -> Vector3: # the camera stays on this side of the curtain by the door
	var q := p - room.position; var z: float = marks.door[0].z - .45
	if at.begins_with("steppe") or at.begins_with("glow"): var l := Vector2(q.x, q.z).length(); if l > z: q.x *= z / l; q.z *= z / l
	q.z = minf(q.z, z); return room.position + q
func enter(d: Dictionary, quick := false) -> void:
	if at != "" or d.is_empty(): return
	busy = true; pl.busy = true; Fx.sound(self, "door", -4.)
	if not quick: await main.behind._dim(1., .4)
	from = pl.global_position + Vector3(w.land.org.x, 0, w.land.org.y); from_yaw = d.yaw + PI; door = d; build(which(d), Vector3(d.x - w.land.org.x, HIGH, d.z - w.land.org.y), int(d.seed)); visits += 1
	pl.busy = false; pl.warp(room.position + marks.door[0] + Vector3(0, .15, -1.7), 0.); pl.cpitch = -.12; pl.zoom_t = minf(pl.zoom_t, 3.4); main.env.snap(pl.cam, pl.global_position); main.ui.seen = main.env.beyond.name
	main.ui.announce(said.get(at, {}).get("name", "Somebody's house"), said.get(at, {}).get("line", BIDE[int(d.seed) % 2]), 50); if not Skills.known.has("home " + at): Skills.known["home " + at] = true; Skills.gain("wander", 100.)
	if not quick: await get_tree().process_frame; await get_tree().process_frame; await main.behind._dim(0., .6)
	main.behind.shut.color.a = 0.; busy = false
func leave(quick := false) -> void:
	if at == "": return
	busy = true; pl.busy = true; Fx.sound(self, "door", -5., .92)
	if not quick: await main.behind._dim(1., .4)
	_clear(); pl.busy = false; var p := Vector3(from.x - w.land.org.x, from.y + .3, from.z - w.land.org.y); pl.warp(p, from_yaw); pl.cpitch = -.12; main.env.snap(pl.cam, p); main.ui.seen = main.env.region
	if not quick: await get_tree().process_frame; await main.behind._dim(0., .6)
	main.behind.shut.color.a = 0.; busy = false

# ---- the room
func _piece(n: String, on: Node3D) -> Node3D:
	var m: Node3D = (load("res://models/%s.glb" % n) as PackedScene).instantiate()
	for c in m.get_children(): if c is MeshInstance3D and c.name in ["mesh", "det"]: var mi := MeshInstance3D.new(); mi.mesh = c.mesh; w.skin_mesh(mi.mesh); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED if c.name == "mesh" else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; on.add_child(mi)
	if m.has_meta("shape"): var b := StaticBody3D.new(); var cs := CollisionShape3D.new(); cs.shape = m.get_meta("shape"); b.add_child(cs); on.add_child(b)
	return m
var ball: ShaderMaterial
var lamps := []
func build(k: String, pos: Vector3, seed_ := 0) -> void:
	_clear(); at = k; asked = ""; room = Node3D.new(); add_child(room); room.position = pos; marks = {}; lamps = []; var m := _piece("in_" + k, room); var way := k.get_slice("_", 0)
	for c in m.get_children():
		var n := String(c.name); if not n.begins_with("at_"): continue
		n = n.substr(3).get_slice("_", 0).get_slice("#", 0).rstrip("0123456789"); (marks.get_or_add(n, []) as Array).append(c.position)
		if n in ["warm", "cool"]: var l := OmniLight3D.new(); l.light_color = Color(KEYS[way][1 if n == "warm" else 0]); l.omni_range = 7.5; l.light_energy = 1.5 if n == "warm" else .7; l.position = c.position; room.add_child(l); lamps.append([l, l.light_energy, n == "warm"])
	if main.env.quality >= 2 and not main.env.plain: # the two strongest lamps throw shadows; nothing moves in here that would make them be drawn again
		var warm_ := lamps.filter(func(l_): return l_[2]); for i in mini(2, warm_.size()): var l: OmniLight3D = warm_[i][0]; l.shadow_enabled = true; l.omni_shadow_mode = OmniLight3D.SHADOW_CUBE; l.shadow_bias = .04; l.shadow_blur = 1.6; l.light_size = 0.; l.omni_range = 9.
	m.free(); if marks.has("spin") and ResourceLoader.exists("res://models/in_%s_spin.glb" % k): spin = Node3D.new(); room.add_child(spin); spin.position = marks.spin[0]; var h := Node3D.new(); spin.add_child(h); _piece("in_%s_spin" % k, h).free()
	goods = []
	if k.ends_with("_s"):
		var S := Shop.stock(way, seed_); var W: Array = marks.get("ware", [])
		for i in mini(3, W.size()): if Wear.has(S[i]): var g := Shop.piece(w, S[i], .72); g.position = W[i]; room.add_child(g); goods.append([S[i], W[i], Shop.price(S[i], way), g])
	if not marks.has("door"): marks.door = [Vector3(0, 0, 4)]
	var b := MeshInstance3D.new(); var sm := SphereMesh.new(); sm.radius = 420.; sm.height = 840.; b.mesh = sm; ball = ShaderMaterial.new(); ball.shader = load("res://shaders/elsewhere.gdshader"); ball.set_shader_parameter("nt", load("res://textures/noise.png")); b.material_override = ball; b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; b.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; room.add_child(b)
	var air := Fx.burst(room, pos + Vector3(0, 2, 0), {n = 36, col = Color(2.2, 1.9, 1.4, .5), col2 = Color(1.5, 1.3, 1., 0.), size = .018, speed = .08, spread = 180., grav = Vector3(0, .012, 0), life = 9., loop = true, glow = true, box = Vector3(4, 1.6, 3.4)}); air.visibility_aabb = AABB(Vector3(-9, -4, -9), Vector3(18, 12, 18)) # dust in the light
	pl.cam.far = 900.; _light(); _people(way, seed_)
func _light() -> void: # what the hour outside sends in through the windows
	var h: float = fposmod(main.env.hour, 24.); var day: float = clampf(minf(h - 5.2, 20.4 - h) / 1.8, 0., 1.); var low: float = clampf(1. - minf(absf(h - 6.6), absf(h - 19.)) / 1.9, 0., 1.); var way := at.get_slice("_", 0)
	var key := Color(KEYS[way][0]).lerp(Color(1., .62, .36), low * .7).lerp(Color(.42, .54, .95), 1. - day); var sky := Color(.50, .70, .92).lerp(Color(.98, .62, .42), low * .7).lerp(Color(.02, .03, .09), 1. - day)
	ball.set_shader_parameter("low", sky.lightened(.35 * day)); ball.set_shader_parameter("high", sky); ball.set_shader_parameter("veil", Color(.10, .10, .10) * day); ball.set_shader_parameter("veil2", Color.BLACK); ball.set_shader_parameter("st", 1. - day)
	main.env.beyond = {name = "Indoors", key = key, e = lerpf(.35, 2.3, day), fill = Color(.42, .37, .36).lerp(Color(.24, .21, .30), 1. - day), home = true}; RenderingServer.global_shader_parameter_set("roof_v", Vector4(room.position.x, room.position.z, 0., HIGH + 60. + 1000. * day)) # no weather in here
	for i in lamps.size(): var l: Array = lamps[i]; l[0].light_energy = l[1] * (lerpf(1.35, .85, day) if l[2] else 1.) * (1. + (.07 * sin(Time.get_ticks_msec() * .011 + i * 2.) + .05 * sin(Time.get_ticks_msec() * .023 + i) if l[2] else 0.))
func _people(way: String, seed_: int) -> void: # who is in
	if main.people == null: return
	var r := RandomNumberGenerator.new(); r.seed = seed_; var who: Array = Towns.OWN.get(way, Towns.WHO); var L: Array = Towns.LOOKS[way]; var out := []
	for q in [["host", "face"], ["seat", "seatface"], ["guest", "guestface"]]:
		var A: Array = marks.get(q[0], []); var F: Array = marks.get(q[1], [])
		for i in A.size():
			if q[0] == "seat" and r.randf() < .55 or q[0] == "host" and i and r.randf() < .4: continue
			var v: Vector3 = room.position + A[i]; var f: Vector3 = F[mini(i, F.size() - 1)] - A[i] if F.size() else Vector3(0, 0, 1); var k: int = who[r.randi() % mini(6, who.size())]
			out.append([k, v.x, v.z, .6, -1., 0., 3. if q[0] == "seat" else [1., 4., 0.][r.randi() % 3], v.x, 1., 0., atan2(-f.x, -f.z), v.y, 0., r.randf_range(.94, 1.04), 0., v.z, People.pack(L[0][r.randi() % 4]), People.pack(L[1][r.randi() % 3]), People.pack(Towns.HAIR[r.randi() % 8]), People.pack(Towns.SKIN[r.randi() % 8]), 0., v.y, 0., 0., 0.])
	_lodge(true); main.people.guests(3, [], out, Vector3(room.position.x, 0, room.position.z))
func _lodge(on: bool) -> void: # the seats we borrow belong to the nearest harbour
	if w.land == null or w.land.wilds == null: return
	var T: Towns = w.land.wilds.towns; T.lodged = on
	if not on: for k in T.up: if T.up[k].has("desk"): T.up[k].people = -1
func _clear() -> void:
	if room: room.queue_free()
	room = null; spin = null; lamps = []; goods = []
	if at != "":
		pl.cam.far = 60000.; RenderingServer.global_shader_parameter_set("roof_v", Vector4.ZERO); main.env.beyond = {}; main.env.env.glow_intensity = .55; main.env.env.glow_bloom = .03
		if main.people: main.people.guests(3, [], [], Vector3.ZERO)
		_lodge(false)
	at = ""

# ---- what one does there
func _look() -> void:
	var s: Dictionary = said.get(at, {}); looked[at] = true; save_(); Fx.sound(self, "chime", -6., 1.2); Skills.gain("wander", 150.); main.ui.announce(s.get("find", "A small thing on a shelf"), s.get("about", "somebody dusts it every morning"), 54); main.ui.look_t = 6.
	Fx.burst(room, room.position + marks.find[0], {n = 24, col = Color(4., 3., 1.6, .9), size = .05, speed = 1.2, spread = 180., grav = Vector3(0, .3, 0), life = 1.4, glow = true})
	if looked.size() == said.size(): Trade.coin += 1000; main.ui.say("Every shelf there is. Somebody has slipped 1000 coins into your pocket")
func _buy() -> void:
	var q := pl.global_position - room.position
	for g in goods:
		if Wear.own.has(g[0]) or Vector2(q.x - g[1].x, q.z - g[1].z).length() >= 1.7: continue
		if not Play.game: main.wear.give(g[0]); return
		if Trade.coin < g[2]: main.ui.say("That is %d coins, and you have %d. Merchants, and %s, buy what you gather" % [g[2], Trade.coin, Shop.KEEPER[at.get_slice("_", 0)]]); return
		Trade.coin -= g[2]; main.trade.save_(); main.wear.give(g[0]); return
func _sleep() -> void:
	busy = true; pl.busy = true; await main.behind._dim(1., 1.1); main.env.hour = 6.9; main.fray.hp = 100.; main.fray.fill(); Skills.rested = 600.; await get_tree().create_timer(.9).timeout
	_light(); main.env.snap(pl.cam, pl.global_position); Fx.sound(self, "chime", -10., .8); await main.behind._dim(0., 1.4); pl.busy = false; busy = false; main.ui.say("Rested. For ten minutes everything you do teaches you a third more" if Play.game else "Morning")
