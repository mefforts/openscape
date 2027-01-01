class_name Deep extends Node3D
## The places under the ground: five chambers in a row, each shut until the one before is quiet, something large in the last, and a thing to wear at the end of it.
## Models dp_* (tools/deeps.py, tools/deeps2.py). A stair (Finds, kind "deep") leads down; the place itself is hung three kilometres above it, like those behind the lone doors (elsewhere.gd).
const UP := 3000.
const PLACES := [
	{id = "lampworks", name = "The Drowned Lampworks", line = "every lamp there ever was began here", lines = ["The lamps on the line are still warm.", "Something very large is asleep on the other side of the glass.", "They kept making them after the orders stopped.", "Mind your voice. It turns over when it hears singing.", "Ten thousand lamps, and nobody to light them for."],
		who = ["husk husk husk", "husk glare husk hound", "mason husk glare husk", "glare mason glare husk hound"], help = "husk husk", tier = .7, boss = "foreman", said = ["The Foreman Has Clocked Off", "you can hear the lamps ticking as they warm"], turn = [Vector3.BACK, 9.], gate = [0., 0., 0., 0.],
		low = "04222c", high = "020a12", veil = "0c5a66", veil2 = "2a8a7a", key = "bfe8ff", e = .55, fill = "3a7484", warm = "ffb060", cool = "7ce0e8", lit = "ffcc88"},
	{id = "rootcellar", name = "The Cellar of the World", line = "under the oldest tree, everything is put by for later", lines = ["Rain, in jars. Labelled by year.", "This shelf is evenings. The good ones are at the back.", "Somebody has been at the thunder.", "The roots have learned to use the larder.", "It is the tree's heart. Tread as you would in church."],
		who = ["husk reed husk", "hound hound reed hound", "reed mason reed hound", "hound reed mason hound reed"], help = "hound reed", tier = 1.35, boss = "digger", said = ["Old Digger Lies Down", "good dog; nobody had told it that in a hundred years"], turn = [Vector3.UP, 0.], gate = [0., 0., 0., 0.],
		low = "1c0f1a", high = "0a060c", veil = "5a2a4a", veil2 = "7a5a24", key = "ffe6c0", e = .6, fill = "7a5a5c", warm = "ffb86a", cool = "b8f0a0", lit = "ffd8a0"},
	{id = "kiln", name = "The Kiln Beneath", line = "the masons were not born; they were fired", lines = ["Rows of them, waiting for their faces.", "The bellows have not stopped breathing. There is nobody at the handles.", "That river is glaze. It has been cooling for nine hundred years.", "The last ones they made look a little like you.", "There is a hole in the roof, so that the finished ones could see what they were for."],
		who = ["mason husk husk", "husk mason hound husk", "mason glare mason husk", "mason husk glare hound husk"], help = "husk husk hound", tier = 2.2, boss = "first", said = ["The First One Goes Out", "it was cracked from the start, and it stood up anyway"], turn = [Vector3.BACK, -14.], gate = [0., 0., 0., 0.],
		low = "2c0a08", high = "080306", veil = "a02a10", veil2 = "2a6a70", key = "ffd0b0", e = .5, fill = "7a4c50", warm = "ff8a48", cool = "6ce0d8", lit = "ffe0b8"},
	{id = "icehall", name = "The Hall That Froze Mid-Song", line = "the ice came in by the window, and nobody liked to stop the music", lines = ["The door was never shut. The ice was let in, like a guest.", "They were dancing. You can see where.", "The fire has not gone out. It has only stopped.", "Listen. It is one note, and it has been going on for four hundred years.", "It started to fall during the second verse."],
		who = ["rime rime rime", "rime skate rime skate", "drift skate rime rime", "drift rime skate rime skate"], help = "rime rime skate", tier = 1.05, boss = "cantor", said = ["The Cantor Breathes Out", "the note stops, and four hundred years later somebody claps"], turn = [Vector3.UP, 7.], gate = [0., 0., 0., 0.],
		low = "0a1c3a", high = "040814", veil = "1c5a7a", veil2 = "1f7a62", key = "cfe6ff", e = .6, fill = "4a6c90", warm = "ff9a4c", cool = "8cd4ff", lit = "ffd9a0"},
	{id = "sundial", name = "The Court of Buried Hours", line = "they kept their time in sand, and then the sand kept them", lines = ["It is always a quarter to noon in here.", "That is last Tuesday, running through the floor.", "Mind the glass. There is an hour in it, and it bites.", "The laps of kings are very good for growing things.", "Nobody sat down at noon. It would have been rude to be first."],
		who = ["usher usher usher", "usher scarab mirage scarab", "plinth usher scarab usher", "plinth mirage scarab usher scarab"], help = "scarab scarab", tier = 1.3, boss = "hours", said = ["The Keeper Runs Out", "and for the first time in an age it is five past"], turn = [Vector3.BACK, -5.], gate = [0., 0., 0., 0.],
		low = "2a1c10", high = "0c0a14", veil = "8a6030", veil2 = "2c4a8a", key = "fff0cc", e = .8, fill = "8a7458", warm = "ffcc78", cool = "ffe9b8", lit = "fff2d0"},
	{id = "glasshouse", name = "The Greenhouse That Kept Going", line = "it sank in a night, and the plants never noticed", lines = ["Please wipe your feet. Please do not feed the feet of others to anything.", "Seedlings. They turn to look at you, as they would at the sun.", "Do not wake the one over the door. It has only just gone off.", "Every seed there is, in drawers. Some of the drawers are breathing.", "It has been about to open for ninety years."],
		who = ["bramble bramble bramble", "bramble wisp bramble wisp", "bogback bramble wisp bramble", "bogback wisp bramble bramble bramble"], help = "bramble", tier = 1.6, boss = "gardener", said = ["The Head Gardener Puts Down Tools", "and in the middle of the room, without any hurry, something opens"], turn = [Vector3.BACK, 12.], gate = [0., 0., 0., 0.],
		low = "06201c", high = "05060f", veil = "1c6a4c", veil2 = "5a2c7a", key = "d8f0e0", e = .8, fill = "5e8c7a", warm = "ffb0c8", cool = "a0f0b0", lit = "ffd8e0"}]
var main
var w: World
var pl: Player
var at := -1 # which place, by which stair, and how many of its gates stand open
var stair := -1
var open := 0
var from := Vector3.ZERO
var from_yaw := 0.
var room: Node3D
var spin: Node3D
var body: StaticBody3D
var marks := {} # name -> its places
var gates := []
var lamps := []
var boss: Foe
var helped := 0
var prize: Node3D
var won := false
var asked := {}
var busy := false
var look := 0.
var told := -1

func setup(m) -> void: main = m; w = m.world; pl = m.pl
func _file(k: int, s := "") -> String: return "res://models/dp_%s%s.glb" % [PLACES[k].id, s]
func _load(k: int, s: String) -> PackedScene: var f := _file(k, s); return ResourceLoader.load_threaded_get(f) if asked.has(k) and ResourceLoader.load_threaded_get_status(f) != ResourceLoader.THREAD_LOAD_INVALID_RESOURCE else load(f)
func seek(p: Vector3) -> String:
	if busy: return ""
	if at >= 0:
		var q := p - room.position
		if prize and won and q.distance_to(marks.prize[0]) < 3.6: return "Take it"
		return "Go up" if Vector2(q.x, q.z - 2.).length() < 2.4 or won and prize == null and q.distance_to(marks.prize[0]) < 4. else ""
	if stair < 0 or p.y > w.height(p.x, p.z) + 6.: return ""
	var D: Array = Finds.all[stair]; var o := Vector2(p.x + w.land.org.x - D[2], p.z + w.land.org.y - D[3]).rotated(D[4]); return "Go down" if absf(o.x) < 3.6 and o.y > 1. and o.y < 11. else ""
func act() -> void:
	match seek(pl.global_position):
		"Take it": _take()
		"Go up": leave()
		"Go down": enter(stair)

func update(d: float) -> void:
	var p := pl.global_position
	if at < 0:
		look -= d; if look > 0. or busy: return
		look = .4; stair = -1; if not w.land.away(p.x, p.z): return
		for i: int in Finds.near(p.x + w.land.org.x, p.z + w.land.org.y, 160.):
			if Finds.all[i][0] != "deep": continue
			stair = i; var k := int(Finds.all[i][1]) % PLACES.size(); if not asked.has(k): asked[k] = true; for s in ["", "_gate", "_spin"]: ResourceLoader.load_threaded_request(_file(k, s))
		return
	var q := p - room.position; if q.length() > 600.: _clear(); return
	var T: Array = PLACES[at].turn
	if T[1] != 0.: spin.rotate_object_local(T[0], deg_to_rad(T[1]) * d)
	else: spin.scale = Vector3.ONE * (1. + .035 * pow(maxf(sin(Time.get_ticks_msec() * .0021), 0.), 3.)) # a wheel, or a heart
	if prize: prize.rotation.y += d * .7; prize.position.y = marks.prize[0].y + 1.79 + .1 * sin(Time.get_ticks_msec() * .0016)
	for i in range(told + 1, open + 1): if (not Play.game or i == open) and told < i and q.distance_to(mid(i)) < 19.: told = i; main.ui.say(PLACES[at].lines[i])
	if boss and is_instance_valid(boss) and boss.alive() and boss.hp / boss.full < [.62, .30, -1.][helped]: helped += 1; _help()
	if not busy and q.y < -30. and not pl.cam_free: again()

# ---- the place
func mid(i: int) -> Vector3: # the middle of a chamber, on its floor
	if i == 4: return marks.boss[0]
	var s := Vector3.ZERO; var m: Array = marks["foe%d" % (i + 1)]; for v: Vector3 in m: s += v / m.size()
	return s
func enter(i: int, quick := false) -> void:
	if at >= 0 or i < 0: return
	busy = true; pl.set_mount(""); pl.busy = true; Fx.sound(self, "low", -3., .6)
	if not quick: await main.behind._dim(1., .6)
	var D: Array = Finds.all[i]; from = pl.global_position + Vector3(w.land.org.x, 0, w.land.org.y); from_yaw = pl.yaw; stair = i; build(int(D[1]) % PLACES.size(), Vector3(D[2] - w.land.org.x, UP, D[3] - w.land.org.y)); var P: Dictionary = PLACES[at]
	pl.busy = false; pl.warp(room.position + Vector3(0, .4, 0), 0.); pl.cpitch = -.10; pl.zoom_t = minf(pl.zoom_t, 5.5); main.env.snap(pl.cam, pl.global_position); main.ui.seen = P.name; main.ui.announce(P.name, P.line, 62); main.ui.look_t = 7.; Fx.sound(self, "discover", -5., .6)
	if not quick: await get_tree().process_frame; await get_tree().process_frame; await main.behind._dim(0., 1.)
	main.behind.shut.color.a = 0.; busy = false
func _piece(ps: PackedScene, hold: Node3D) -> Node: # the meshes and the walls of a model, under `hold`; gives back the model for its marks
	var m := ps.instantiate()
	for c in m.get_children(): if c is MeshInstance3D and c.name in ["mesh", "det"]: var mi := MeshInstance3D.new(); mi.mesh = c.mesh; hold.add_child(mi); w.skin_mesh(mi.mesh); if c.name == "det": mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if m.has_meta("shape"): var b := StaticBody3D.new(); var cs := CollisionShape3D.new(); cs.shape = m.get_meta("shape"); if cs.shape is ConcavePolygonShape3D: cs.shape.backface_collision = true; b.add_child(cs); hold.add_child(b)
	return m
func build(k: int, pos: Vector3) -> void:
	_clear(); at = k; var P: Dictionary = PLACES[k]; room = Node3D.new(); add_child(room); room.position = pos; marks = {}; gates = []; lamps = []; open = 0; helped = 0; won = false; told = -1
	var m := _piece(_load(k, ""), room)
	for c in m.get_children():
		var n := String(c.name); if not n.begins_with("at_"): continue
		n = n.substr(3).get_slice("_", 0).get_slice("#", 0); (marks.get_or_add(n, []) as Array).append(c.position)
		if n in ["warm", "cool"]: var l := OmniLight3D.new(); l.light_color = Color(P[n]); l.omni_range = 17.; l.light_energy = 3.4; l.position = c.position; l.distance_fade_enabled = true; l.distance_fade_begin = 55.; l.distance_fade_length = 15.; room.add_child(l); lamps.append(l)
	m.free(); spin = Node3D.new(); room.add_child(spin); spin.position = marks.spin[0] if marks.has("spin") else Vector3.ZERO; _piece(_load(k, "_spin"), spin).free()
	var g := _load(k, "_gate"); for i in 4: var h := Node3D.new(); room.add_child(h); h.position = marks["gate%d" % (i + 1)][0]; h.rotation.y = deg_to_rad(P.gate[i]); _piece(g, h).free(); gates.append(h)
	asked.erase(k); var ball := MeshInstance3D.new(); var sm := SphereMesh.new(); sm.radius = 420.; sm.height = 840.; ball.mesh = sm; var mt := ShaderMaterial.new(); mt.shader = load("res://shaders/elsewhere.gdshader"); mt.set_shader_parameter("nt", load("res://textures/noise.png")); for q in ["low", "high", "veil", "veil2"]: mt.set_shader_parameter(q, Color(P[q]))
	ball.material_override = mt; ball.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; ball.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; ball.position = mid(2); room.add_child(ball)
	for i in 5: var c1 := Color(P.warm if i % 2 else P.cool) * 2.; c1.a = .7; var air := Fx.burst(room, room.position + mid(i) + Vector3(0, 4.5, 0), {n = 46, col = c1, col2 = Color(c1.r, c1.g, c1.b, 0.), size = .06, speed = .25, spread = 180., grav = Vector3(0, .04, 0), life = 10., loop = true, glow = true, box = Vector3(13, 4, 13)}); air.visibility_aabb = AABB(Vector3(-24, -10, -24), Vector3(48, 28, 48))
	_pedestal(); main.env.beyond = {name = P.name, key = Color(P.key), e = P.e, fill = Color(P.fill), deep = true}; pl.cam.far = 900.
	if main.fray: main.fray.pit = self
	if Play.game: chamber(0); return
	open = 4; won = true; for g_ in gates: g_.queue_free() # nobody bars the way, and every lamp is lit; what lives at the heart of it stays where it was
	gates = []; for l in lamps: l.light_energy = 6.; l.light_color = Color(P.lit).lerp(l.light_color, .35)
	main.env.beyond.fill = Color(P.fill).lerp(Color(P.lit), .35); main.env.beyond.e = P.e * 1.5; if main.fray: chamber(4)
func _pedestal() -> void: # what is waiting at the end, dark until it is earned
	prize = Node3D.new(); room.add_child(prize); prize.position = marks.prize[0] + Vector3(0, 1.79, 0); var id := prize_id()
	if Wear.has(id): _piece(load("res://models/wr_%s.glb" % id), prize).free(); prize.scale = Vector3.ONE * 1.7
	var l := OmniLight3D.new(); l.light_color = Color(PLACES[at].warm); l.omni_range = 7.; l.light_energy = 2.; prize.add_child(l)
func prize_id() -> String: return {lampworks = "h_diver", rootcellar = "h_antler", kiln = "h_mason", icehall = "h_note", sundial = "h_glass", glasshouse = "h_bloom"}[PLACES[at].id]
func _take() -> void:
	var g := prize.global_position; prize.queue_free(); prize = null; var id := prize_id(); var c := Color(PLACES[at].warm); Trade.coin += 120; Skills.gain("blade", 400.); Skills.gain("dream", 200.)
	Fx.burst(room, g, {n = 70, col = Color(c.r * 4., c.g * 4., c.b * 4., .9), size = .10, speed = 4.5, spread = 180., grav = Vector3(0, -.6, 0), life = 1.8, glow = true}); Fx.ring(room, g, Color(c.r, c.g, c.b, .9), 5., .9); Fx.sound(self, "discover", -3., 1.25)
	Wear.deeps[PLACES[at].id] = true; if randf() < .34 and not Letters.quiet and Pets.me: var who: String = Pets.DEEP[PLACES[at].id]; get_tree().create_timer(9.).timeout.connect(func(): Pets.me.give(who))
	if Wear.has(id) and not Wear.own.has(id): main.wear.give(id)
	else: main.ui.say("120 coins, and the way up is open here" if Play.game else "The way up is open here")

# ---- the fighting
func key_(i: int) -> Vector2i: return Vector2i(1 << 24, i)
func chamber(i: int) -> void: # the ones who wait in it
	var F: Fray = main.fray; var P: Dictionary = PLACES[at]; if F.camps.has(key_(i)): F.strike_camp(key_(i))
	var c0 := mid(i); var c := {mid = Vector2(room.position.x + c0.x + w.land.org.x, room.position.z + c0.z + w.land.org.y), foes = [], node = Node3D.new(), lit = false, key = key_(i), zone = P.name, woke = false, y = room.position.y + c0.y, pit = i}; F.add_child(c.node); F.camps[key_(i)] = c
	if i == 4: boss = _put(c, P.boss, c0, 40, P.tier); helped = 0
	else: var who: PackedStringArray = P.who[i].split(" "); var M: Array = marks["foe%d" % (i + 1)]; for j in M.size(): _put(c, who[j % who.size()], M[j], i * 9 + j, P.tier * (.72 + .07 * i)) # the first rooms teach, the last one asks
	F._put(c)
func _put(c: Dictionary, kind: String, q: Vector3, seed_: int, tier: float) -> Foe: var f := Foe.new(); main.fray.add_child(f); var c0 := mid(c.pit); f.setup(main.fray, kind, Vector3(q.x - c0.x, room.position.y + q.y, q.z - c0.z), seed_ * 7919 + 13, tier); c.foes.append(f); return f
func _help() -> void: # it calls, and some of them come
	var c: Dictionary = main.fray.camps[key_(4)]; var who: PackedStringArray = PLACES[at].help.split(" "); var c0 := mid(4); Fx.sound(self, "wake", 0., .6); pl.shake = 1.
	for j in who.size(): var a := j * TAU / who.size() + helped; var f := _put(c, who[j], c0 + Vector3(cos(a), 0, sin(a)) * 11., 60 + j + helped * 7, PLACES[at].tier * .6); f.state = "hunt"; f.seen = 5.; f.wait = 1.2 + j * .5; Fx.burst(self, room.position + c0 + Vector3(cos(a), 0, sin(a)) * 11. + Vector3.UP, {n = 30, col = Color(1.3, 2.2, 3.2), size = .12, speed = 3., spread = 180., life = 1., glow = true})
func cleared(i: int) -> void: # called by fray.gd when the last of a chamber has gone out
	if at < 0 or i != open: return
	main.fray.hp = 100.; main.fray.sips = Fray.SIPS
	if i == 4: _end(); return
	open = i + 1; chamber(open); await get_tree().create_timer(.8).timeout; if at < 0: return
	var g: Node3D = gates[i]; Fx.sound(self, "stomp", 0., .6, g.global_position); pl.shake = .6; Fx.burst(room, g.global_position, {n = 40, col = Color(.55, .49, .44, .5), size = 1.4, speed = 2.5, spread = 80., grav = Vector3(0, .3, 0), life = 1.6, grow = 1.7, box = Vector3(2.6, .2, .6)})
	var t := create_tween(); t.tween_property(g, "position:y", g.position.y - 6.5, 2.4).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN); t.tween_callback(func(): if is_instance_valid(g): g.visible = false)
func _end() -> void: # every lamp in the place comes on
	won = true; boss = null; var P: Dictionary = PLACES[at]; await get_tree().create_timer(1.2).timeout; if at < 0: return
	Fx.sound(self, "relit", 0., .8); pl.shake = .8; main.ui.announce(P.said[0], P.said[1], 62); main.ui.look_t = 8.; var t := create_tween().set_parallel(); for l in lamps: t.tween_property(l, "light_energy", 6., 2.5); t.tween_property(l, "light_color", Color(P.lit), 2.5)
	var a: Color = main.env.beyond.fill; var b := Color(P.fill).lerp(Color(P.lit), .55); t.tween_method(func(u: float): if at >= 0 and main.env.beyond.size(): main.env.beyond.fill = a.lerp(b, u); main.env.beyond.e = lerpf(P.e, P.e * 1.8, u), 0., 1., 3.); var c := room.position + mid(4)
	for i in 5: get_tree().create_timer(i * .28).timeout.connect(func(): if at >= 0: Fx.ring(room, c + Vector3.UP * (.3 + i * 1.6), Color(3., 2., .9, .85), 8. + i * 4., 1.6))
	Fx.burst(room, c + Vector3.UP * 3., {n = 200, col = Color(4., 2.6, 1.), size = .15, speed = 6., spread = 180., grav = Vector3(0, .8, 0), life = 3.4, glow = true, box = Vector3(8, 2, 8), grow = .2}); Trade.coin += 60; Skills.gain("blade", 300.)
func again() -> void: # set down where the last gate opened; that chamber is as it was
	if at < 0: return
	var p := Vector3(0, .4, 0) if open == 0 or not Play.game else (marks["gate%d" % open][0] as Vector3) + Vector3(0, .4, 0); var to := mid(open if Play.game else 0) - p; pl.warp(room.position + p, atan2(-to.x, -to.z)); if not won: chamber(open)

func _cast(a: Vector3, b: Vector3) -> Dictionary: var q := PhysicsRayQueryParameters3D.create(a, b); q.exclude = [pl.get_rid()]; q.hit_back_faces = false; return get_world_3d().direct_space_state.intersect_ray(q)
func keep(f: Foe) -> void: # on the open floor of its chamber, wherever it has been knocked to
	var c: Dictionary = main.fray.camps.get(key_(open), {}); if c.is_empty(): return
	var r := 16. if open == 4 else 4.; if open < 4: for v: Vector3 in marks["foe%d" % (open + 1)]: r = maxf(r, v.distance_to(mid(open)) + 2.5)
	var l := Vector2(f.at.x, f.at.z); if l.length() > r: l = l.limit_length(r); f.at.x = l.x; f.at.z = l.y
func ground(x: float, z: float, _y := 0.) -> float: # the floor of the chamber we have come to; far below nought where there is none to stand on
	var y := room.position.y + mid(open).y; var h := _cast(Vector3(x, y + 2.6, z), Vector3(x, y - 5., z)); return h.position.y if h.size() else -1000.
func wall(a: Vector3, b: Vector3, r: float) -> bool: var v := b - a; v.y = 0.; return v.length() > .0001 and _cast(a + Vector3.UP * 1.1, a + Vector3.UP * 1.1 + v + v.normalized() * r).size() > 0

func leave(quick := false) -> void:
	if at < 0: return
	busy = true; pl.busy = true; Fx.sound(self, "blink", -6., .7)
	if not quick: await main.behind._dim(1., .5)
	_clear(); pl.busy = false; var p := Vector3(from.x - w.land.org.x, from.y + .3, from.z - w.land.org.y); pl.warp(p, from_yaw + PI); pl.cpitch = -.12; main.env.snap(pl.cam, p); main.ui.seen = main.env.region
	if not quick: await get_tree().process_frame; await main.behind._dim(0., .8)
	main.behind.shut.color.a = 0.; busy = false
func _clear() -> void:
	if room: room.queue_free()
	room = null; spin = null; prize = null; boss = null; gates = []; lamps = []
	if main.fray: main.fray.pit = null; for i in 5: if main.fray.camps.has(key_(i)): main.fray.strike_camp(key_(i))
	if at >= 0: pl.cam.far = 60000.; main.env.beyond = {}; main.env.env.glow_intensity = .55; main.env.env.glow_bloom = .03; main.env.sun.shadow_enabled = true
	at = -1
