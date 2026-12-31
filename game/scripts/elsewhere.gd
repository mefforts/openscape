class_name Elsewhere extends Node3D
## What is behind the doors that stand about alone in the wide world: eight small places under a sky of their own (models: tools/hidden.py), each with something to take home.
## A place is hung three kilometres above its door, inside a ball painted with stars, and nothing beyond the ball is drawn.
const UP := 3000.
const PLACES := [ # model, name, what is said, the gift, what it is, what it does; then low sky, high sky, two veils, key light, its strength, fill, and what drifts in the air
	["library", "The Chair by the Fire", "somebody has only just got up", "The Unfinished Page", "It stops in the middle of a", "People press twice as much on you for a letter", "120b1e", "05040c", "6a2c50", "8a4a20", "ffd0a0", 1.5, "5a4068", "ffc070"],
	["tide", "The Harbour in the Bottle", "the gulls are real, the rest was made by hand", "A Bottled Tide", "Hold it to your ear, and it holds you to its", "You swim twice as fast", "062236", "030a18", "1c6a8a", "2a8a7a", "c8e8ff", 1.7, "2c5c7c", "a0e8ff"],
	["orchard", "The Orchard, Upside Down", "every tree remembers being a root", "The Contrary Seed", "It is already falling, very slowly, upwards", "You gather one more of everything", "14102c", "060414", "8a3060", "3a2c8a", "ffd8c0", 3.4, "7a6cb0", "ffa0b8"],
	["clockwork", "Tea for Forty", "it is four o'clock; it has been for some time", "Four O'Clock", "All of it, in a small tin", "The Blink Stone is ready twice as soon", "0c1a26", "04080e", "2a6a64", "8a5a24", "ffe0b0", 1.6, "3c5468", "ffd890"],
	["snow", "The Halt at the End of the Line", "the last train has not left yet", "A Ticket, Both Ways", "The hole is punched where your name would be", "Your horse and your friends run a quarter faster", "14243c", "060c1a", "3a6a9a", "6a5aa0", "d0e4ff", 1.6, "4a6088", "ffffff"],
	["forge", "The Bench Where Moons Are Mended", "do not touch the wet side", "A Chip of the Moon", "It weighs almost nothing, and pulls", "You jump half as high again", "100c20", "04030a", "4a3a8a", "a05a20", "ffe8c8", 1.6, "443c6c", "ffc880"],
	["garden", "The Sunken Glasshouse", "it is asleep; it is only pretending to be asleep", "A Pane of Wing", "You can see tomorrow's weather through it, but it is only weather", "The Featherfall Mantle carries you twice as far", "041c1c", "020a0c", "1c7a60", "2a5a8a", "d0ffe8", 1.5, "285c54", "a0ffc8"],
	["choir", "The Stone Choir", "they are waiting for you to breathe in", "The Held Note", "It was begun before you were born", "Animals come to you twice as soon", "120e2c", "05040e", "5a3aa0", "3a7aa0", "e8d8ff", 1.5, "4c4480", "c8b0ff"]]
const SPIN := {library = [Vector3.UP, 10.], tide = [Vector3.UP, -6.], orchard = [Vector3.UP, 3.], clockwork = [Vector3.BACK, -6.], snow = [Vector3.UP, 4.], forge = [Vector3.UP, -3.], garden = [Vector3.UP, 8.], choir = [Vector3.UP, -5.]}
var main
var w: World
var pl: Player
var at := -1 # which place we are in, and by which door
var door := -1
var from := Vector3.ZERO # which side of the door we came from (true place), and how we were turned
var from_yaw := 0.
var room: Node3D
var spin: Node3D
var gift: Node3D
var gift_at := Vector3.ZERO
var asked := {} # models being read in the background
var shut := ColorRect.new()
var busy := false
var look := 0.
static func at_door(i: int) -> int: return int(Finds.all[i][1]) % 8

func setup(m) -> void:
	main = m; w = m.world; pl = m.pl; var cl := CanvasLayer.new(); cl.layer = 6; add_child(cl); shut.set_anchors_preset(Control.PRESET_FULL_RECT); shut.color = Color(.015, .012, .03, 0.); shut.mouse_filter = Control.MOUSE_FILTER_IGNORE; cl.add_child(shut)

func _file(k: int, s := "") -> String: return "res://models/hp_%s%s.glb" % [PLACES[k][0], s]
func seek(p: Vector3) -> String: # what E would do here
	if busy: return ""
	if at >= 0:
		var q := p - room.position
		if gift and q.distance_to(gift_at) < 3.2: return "Take it"
		return "Go home" if Vector2(q.x, q.z - 29.).length() < 2.8 else ""
	if door < 0 or p.y > w.height(p.x, p.z) + 9.: return ""
	var D: Array = Finds.all[door]; var o := Vector2(p.x + w.land.org.x - D[2], p.z + w.land.org.y - D[3]).rotated(D[4]); return "Go through" if absf(o.x) < 5.6 and absf(o.y) < 4.2 else ""
func act() -> void:
	var s := seek(pl.global_position)
	if s == "Take it": _take()
	elif s == "Go home": leave()
	elif s != "": enter(door)

func update(d: float) -> void:
	var p := pl.global_position
	if at < 0:
		look -= d
		if look > 0. or busy: return
		look = .4; door = -1
		if not w.land.away(p.x, p.z): return
		for i: int in Finds.near(p.x + w.land.org.x, p.z + w.land.org.y, 220.):
			if Finds.all[i][0] != "door": continue
			door = i; var k := at_door(i)
			if not asked.has(k): asked[k] = true; for s in ["", "_spin"]: ResourceLoader.load_threaded_request(_file(k, s))
		return
	var q := p - room.position
	if q.length() > 400.: _clear(); return # gone by the map, or the tour
	if spin: spin.rotate_object_local(SPIN[PLACES[at][0]][0], deg_to_rad(SPIN[PLACES[at][0]][1]) * d)
	if gift: gift.rotation.y += d * .8; gift.position.y = gift_at.y + .12 * sin(Time.get_ticks_msec() * .0016)
	if not busy and (q.y < -14. or Vector2(q.x, q.z).length() > 40.): busy = true; await _dim(1., .25); if at >= 0: pl.warp(room.position + Vector3(0, .5, 26), 0.); main.ui.say("The dark sets you down again, quite gently"); await _dim(0., .5); busy = false

func _dim(a: float, secs: float) -> void: var t := create_tween(); t.tween_property(shut, "color:a", a, secs); await t.finished

func enter(i: int, quick := false) -> void:
	if at >= 0 or i < 0: return
	busy = true; pl.set_mount(""); pl.busy = true; Fx.sound(self, "blink", -6., .5)
	if not quick: await _dim(1., .55)
	var k := at_door(i); var D: Array = Finds.all[i]; from = pl.global_position + Vector3(w.land.org.x, 0, w.land.org.y); from_yaw = pl.yaw; door = i; build(k, Vector3(D[2] - w.land.org.x, UP, D[3] - w.land.org.y))
	pl.busy = false; pl.warp(room.position + Vector3(0, .5, 26), 0.); pl.cpitch = -.10; pl.zoom_t = minf(pl.zoom_t, 5.); main.env.snap(pl.cam, pl.global_position); main.ui.seen = PLACES[k][1]; main.ui.announce(PLACES[k][1], PLACES[k][2], 60); main.ui.look_t = 7.; Fx.sound(self, "discover", -5., .75)
	if not quick: await get_tree().process_frame; await get_tree().process_frame; await _dim(0., .9)
	shut.color.a = 0.; busy = false; if not Skills.known.has("d " + PLACES[k][0]): Skills.known["d " + PLACES[k][0]] = true; Skills.gain("dream", 200.)

func build(k: int, pos: Vector3) -> void:
	_clear(); at = k; var P: Array = PLACES[k]; room = Node3D.new(); add_child(room); room.position = pos
	for s in ["", "_spin"]:
		var ps: PackedScene = ResourceLoader.load_threaded_get(_file(k, s)) if asked.has(k) and ResourceLoader.load_threaded_get_status(_file(k, s)) != ResourceLoader.THREAD_LOAD_INVALID_RESOURCE else load(_file(k, s))
		var m := ps.instantiate(); var hold := Node3D.new(); room.add_child(hold)
		if s != "": spin = hold; hold.position = gift_at # set below, by the first of the two
		for c in m.get_children():
			if c is MeshInstance3D and c.name in ["mesh", "det"]: var mi := MeshInstance3D.new(); mi.mesh = c.mesh; hold.add_child(mi); w.skin_mesh(mi.mesh)
			elif String(c.name).begins_with("at_warm"): var l := OmniLight3D.new(); l.light_color = Color(P[13]).lerp(Color(1., .66, .36), .55); l.omni_range = 11.; l.light_energy = 2.4; l.position = c.position; hold.add_child(l)
			elif String(c.name).begins_with("at_gift"): room.set_meta("gift", c.position)
			elif String(c.name).begins_with("at_spin"): gift_at = c.position
		if m.has_meta("shape"): var b := StaticBody3D.new(); var cs := CollisionShape3D.new(); cs.shape = m.get_meta("shape"); b.add_child(cs); hold.add_child(b)
		m.free()
	asked.erase(k); gift_at = room.get_meta("gift"); var ball := MeshInstance3D.new(); var sm := SphereMesh.new(); sm.radius = 420.; sm.height = 840.; ball.mesh = sm; var mt := ShaderMaterial.new(); mt.shader = load("res://shaders/elsewhere.gdshader"); mt.set_shader_parameter("nt", load("res://textures/noise.png"))
	for q in [["low", 6], ["high", 7], ["veil", 8], ["veil2", 9]]: mt.set_shader_parameter(q[0], Color(P[q[1]]))
	ball.material_override = mt; ball.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; ball.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; room.add_child(ball)
	var c1 := Color(P[13]) * 2.2; c1.a = .8; var air := Fx.burst(room, room.global_position + Vector3(0, 7, 4), {n = 130, col = c1, col2 = Color(c1.r, c1.g, c1.b, 0.), size = .09, speed = .35, spread = 180., grav = Vector3(0, .05, 0), life = 11., loop = true, glow = true, box = Vector3(24, 8, 24)}); air.visibility_aabb = AABB(Vector3(-40, -20, -40), Vector3(80, 50, 80))
	if not Letters.gifts.has(P[0]): _pedestal(Color(P[13]))
	main.env.beyond = {name = P[1], key = Color(P[10]), e = P[11], fill = Color(P[12])}; pl.cam.far = 900.

func _pedestal(c: Color) -> void: # until you take it
	gift = Node3D.new(); room.add_child(gift); gift.position = gift_at; var k := "res://models/kp_%s.glb" % PLACES[at][0]
	if ResourceLoader.exists(k):
		var m := (load(k) as PackedScene).instantiate()
		for q in m.get_children(): if q is MeshInstance3D and q.name in ["mesh", "det"]: var mi := MeshInstance3D.new(); mi.mesh = q.mesh; gift.add_child(mi); w.skin_mesh(mi.mesh)
		m.free()
	else:
		var mi := MeshInstance3D.new(); var s := SphereMesh.new(); s.radius = .26; s.height = .62; s.radial_segments = 6; s.rings = 1; mi.mesh = s; var mt := StandardMaterial3D.new(); mt.albedo_color = c; mt.emission_enabled = true; mt.emission = c; mt.emission_energy_multiplier = 1.6; mt.roughness = .2; mi.material_override = mt; gift.add_child(mi)
	var l := OmniLight3D.new(); l.light_color = c; l.omni_range = 7.; l.light_energy = 3.; gift.add_child(l)
	var up := Fx.burst(gift, gift.global_position - Vector3.UP * .3, {n = 26, col = Color(c.r * 3., c.g * 3., c.b * 3., .8), size = .05, speed = .5, spread = 40., grav = Vector3(0, .35, 0), life = 2.2, loop = true, glow = true, box = Vector3(.5, .1, .5)}); up.visibility_aabb = AABB(Vector3(-3, -2, -3), Vector3(6, 8, 6))

func _take() -> void:
	var P: Array = PLACES[at]; Letters.gifts[P[0]] = true; Letters.save_(); Skills.gain("dream", 300.); var g := room.position + gift_at; gift.queue_free(); gift = null; var c := Color(P[13])
	Fx.burst(room, g, {n = 70, col = Color(c.r * 4., c.g * 4., c.b * 4., .9), size = .10, speed = 4.5, spread = 180., grav = Vector3(0, -.6, 0), life = 1.8, glow = true}); Fx.ring(room, g, Color(c.r, c.g, c.b, .9), 5., .9); Fx.sound(self, "discover", -3., 1.25); main.ui.announce(P[3], "%s. %s." % [P[4], P[5]], 58); main.ui.look_t = 7.

func leave(quick := false) -> void:
	if at < 0: return
	busy = true; pl.busy = true; Fx.sound(self, "blink", -6., .7)
	if not quick: await _dim(1., .5)
	_clear(); pl.busy = false; var p := Vector3(from.x - w.land.org.x, from.y + .3, from.z - w.land.org.y); pl.warp(p, from_yaw + PI); pl.cpitch = -.12; main.env.snap(pl.cam, p); main.ui.seen = main.env.region
	if not quick: await get_tree().process_frame; await _dim(0., .8)
	shut.color.a = 0.; busy = false

func _clear() -> void:
	if room: room.queue_free()
	room = null; spin = null; gift = null
	if at >= 0: pl.cam.far = 60000.; main.env.beyond = {}; main.env.env.glow_intensity = .55; main.env.env.glow_bloom = .03
	at = -1
