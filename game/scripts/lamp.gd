class_name FirstLamp extends Node3D
## The First Lamp: what rises out of the sea between the islands when everything in the lamplight book is done, and stays (models fl1_*, tools/firstlamp.py).
## `up` 0 = on the sea bed, 1 = standing; `open` 0 = a bud, 1 = a flower; `fire` 0 = dark, 1 = lit. The film (tour.gd, chapters z_*) moves all three; afterwards they stay at 1.
const AT := Vector2(-3072, 300) # a true position
const DOWN := 520.
const RINGS := [["fl1_ring_a", Vector3(0, 0, 1), .052], ["fl1_ring_b", Vector3(.7320, .4695, .4937), -.087], ["fl1_ring_c", Vector3(-.1618, .5299, .8325), .14]]
const HEART := Vector3(0, 349, 0)
static var risen := false # kept in user://book.cfg with the end of the long evening
var main
var up := 0.
var open := 0.
var fire := 0.
var petals := []
var rings := []
var heart: Node3D
var light := OmniLight3D.new()
var body: StaticBody3D
var solid := false
var w := 0.
var made := false
var beam: MeshInstance3D
var runs := []
var wake: Array[GPUParticles3D] = []

func setup(m) -> void: main = m; visible = false
func _piece(n: String, at: Vector3, yaw := 0., reach := 60000.) -> Node3D:
	var e: Dictionary = main.world.load_asset(n); var o := Node3D.new(); add_child(o); o.position = at; o.rotation.y = yaw; var big: bool = n.ends_with("base") or n.ends_with("shaft") or n.ends_with("petal") or n.ends_with("heart") or n.contains("ring")
	var swap := 2600. if big else 1500.
	for q in [["mesh", 0., swap], ["det", 0., 700.], ["far", swap, reach]]:
		if e[q[0]] == null: continue
		if not Foe.skinned.has(n + q[0]): Foe.skinned[n + q[0]] = true; main.world.skin_mesh(e[q[0]])
		var mi := MeshInstance3D.new(); mi.mesh = e[q[0]]; mi.visibility_range_begin = q[1]; mi.visibility_range_end = q[2]; o.add_child(mi)
		if q[0] != "mesh": mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return o
func make() -> void:
	if made: return
	made = true; _piece("fl1_base", Vector3.ZERO); _piece("fl1_shaft", Vector3.ZERO); heart = _piece("fl1_heart", HEART)
	for i in 8: var a := deg_to_rad(45. * i); petals.append([_piece("fl1_petal", Vector3(36. * sin(a), 254., 36. * cos(a)), a), a])
	for r in RINGS: rings.append([_piece(r[0], HEART), r[1], r[2]])
	for i in 4: var a := deg_to_rad(45. + 90. * i); _piece("fl1_chain", Vector3(111. * sin(a), 56., 111. * cos(a)), a - PI / 2., 9000.)
	for i in 5: var a := deg_to_rad(72. * i); _piece("fl1_statue_" + "abcde"[i], Vector3(88. * sin(a), 62., 88. * cos(a)), a, 14000.)
	body = StaticBody3D.new(); add_child(body); for n in ["fl1_base", "fl1_shaft"]: for s in main.world.lib[n].shapes: var c := CollisionShape3D.new(); c.shape = s; c.disabled = true; body.add_child(c)
	light.position = HEART; light.omni_range = 900.; light.light_color = Color(1., .80, .50); light.light_energy = 0.; light.shadow_enabled = false; light.omni_attenuation = .7; add_child(light)
	beam = MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2(2, 1); q.center_offset = Vector3(0, .5, 0); beam.mesh = q; var mt := ShaderMaterial.new(); mt.shader = load("res://shaders/firstlight.gdshader"); beam.material_override = mt; beam.position = HEART; beam.custom_aabb = AABB(Vector3(-4000, -2000, -4000), Vector3(8000, 12000, 8000)); beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(beam)
func stand() -> void: # as it is ever after
	make(); up = 1.; open = 1.; fire = 1.; _wet(false)
func update(d: float) -> void:
	if (risen or not Play.game) and not made and not main.tour.on: stand()
	main.env.hush = 0.; if not made: return
	var o: Vector2 = main.world.land.org if main.world.land else Vector2.ZERO; visible = up > 0. and main.env.beyond.is_empty(); if not visible: return
	w += d; main.env.hush = 1. if main.tour.on else 0.; position = Vector3(AT.x - o.x, -DOWN * (1. - up), AT.y - o.y); var near: float = position.distance_to(main.pl.global_position if not main.pl.cam_free else main.pl.cam.global_position)
	if not main.tour.on: main.env.hush = smoothstep(2400., 1100., near)
	var on_ := up >= 1. and near < 1200.; if on_ != solid: solid = on_; for c in body.get_children(): c.set_deferred("disabled", not on_)
	for i in 8: var u := clampf(open * 1.7 - .1 * ((i * 3) % 8), 0., 1.); u = u * u * (3. - 2. * u); var a: float = petals[i][1]; petals[i][0].basis = Basis(Vector3.UP, a) * Basis(Vector3.RIGHT, deg_to_rad(-82.) * (1. - u) + .012 * sin(w * .35 + i) * u)
	for r in rings: r[0].basis = Basis((r[1] as Vector3).normalized(), w * float(r[2]) * (.4 + 1.6 * fire)); r[0].scale = Vector3.ONE * maxf(smoothstep(.45, .95, open), .001); r[0].visible = open > .45
	var beat := 1. + .035 * sin(w * 1.3) + .02 * sin(w * 3.1); heart.visible = fire > .001; heart.basis = Basis(Vector3.UP, w * .11); heart.scale = Vector3.ONE * maxf(fire, .001) * beat; var n: float = main.world.night; light.visible = fire > .01 and near < 4000.; light.light_energy = fire * beat * lerpf(3., 16., n)
	beam.visible = fire > .01; var bm: ShaderMaterial = beam.material_override; bm.set_shader_parameter("night", n); bm.set_shader_parameter("fire", fire)
	for p in wake:
		var y: float = p.get_meta("y") if p.has_meta("y") else position.y + p.get_meta("up"); p.global_position = Vector3(position.x + p.get_meta("x"), y, position.z + p.get_meta("z")); if p.has_meta("up"): p.emitting = y > 4.

## the sea as it comes through: white water in a ring, and what runs off it
func _wet(on: bool) -> void:
	if not on:
		for p in wake: p.emitting = false; get_tree().create_timer(8.).timeout.connect(p.queue_free)
		wake.clear(); return
	if wake.size(): return
	for i in 14:
		var a := i * TAU / 14.; var p := Fx.burst(self, Vector3.ZERO, {n = 70, loop = true, kind = "spray", col = Color(.86, .93, .96, .85), col2 = Color(.80, .90, .95, .5), size = 34., start = .3, grow = 1.5, speed = 30., slow = .3, spread = 38., grav = Vector3(0, -12, 0), life = 4.2, box = Vector3(38, 2, 38)}); p.set_meta("x", 128. * sin(a)); p.set_meta("z", 128. * cos(a)); p.set_meta("y", 2.); p.visibility_aabb = AABB(Vector3(-300, -100, -300), Vector3(600, 400, 600)); wake.append(p)
	for k in 2: for i in 9:
		var a := i * TAU / 9. + k * .35; var r: float = [52., 150.][k]; var p := Fx.burst(self, Vector3.ZERO, {n = 90, loop = true, kind = "spray", col = Color(.88, .95, 1., .8), col2 = Color(.78, .90, .97, .35), size = [15., 24.][k], start = .4, grow = 1.7, speed = 7., spread = 50., grav = Vector3(0, -20, 0), life = [5.2, 3.6][k], box = Vector3(13, 5, 13)}); p.set_meta("x", r * sin(a)); p.set_meta("z", r * cos(a)); p.set_meta("up", [300., 66.][k]); p.visibility_aabb = AABB(Vector3(-300, -500, -300), Vector3(600, 900, 600)); wake.append(p)

## the film of it: what happens at t seconds of a chapter, and where the eye is. [eye from the lamp, what it looks at], both in metres
const SHOTS := {z_stir = [[Vector3(330, 7, 620), Vector3(0, 10, 0)], [Vector3(250, 12, 520), Vector3(0, 46, 0)]], z_rise = [[Vector3(-560, 22, 420), Vector3(0, 40, 0)], [Vector3(-700, 120, 640), Vector3(0, 230, 0)]],
	z_open = [[Vector3(330, 330, 420), Vector3(0, 290, 0)], [Vector3(-430, 400, 470), Vector3(0, 318, 0)]], z_far = [[Vector3(900, 420, 1500), Vector3(-200, 330, 0)], [Vector3(1500, 780, 2600), Vector3(-500, 330, 0)]], z_home = [[Vector3(7, 71.6, 128), Vector3(0, 150, 0)], [Vector3(3, 73.2, 139), Vector3(0, 235, 0)]]}
var did := {}
func act(id: String, t: float, T: float) -> void:
	make(); var u := clampf(t / T, 0., 1.); if t <= 0.: did = {}
	match id:
		"z_stir": up = .02 + .16 * smoothstep(.35, 1., u); open = 0.; fire = 0.; _wet(true); _once("rumble", t > .5, "groan", 0., .5); _once("r2", t > 5., "giant", 0., .45); _once("r3", t > 9., "wake", 2., .5)
		"z_rise":
			up = .18 + .82 * smoothstep(0., .93, u); open = 0.; fire = 0.; _wet(true); 
			for i in 5: _once("s%d" % i, t > .4 + i * 3.4, "falls", 3., .6 + .06 * i)
			_once("stand", u > .92, "stomp", 5., .4)
		"z_open":
			up = 1.; _wet(false); open = smoothstep(.05, .62, u); fire = smoothstep(.60, .72, u) * (1. + .35 * exp(-absf(u - .72) * 26.)); _once("bell", t > .6, "chime", 2., .4); _once("lit", u > .62, "relit", 6., .55); _once("holy", u > .60, "holy", 3., .7)
			if u > .62 and not did.has("fl"): did.fl = true; for i in 3: Fx.ring(main, position + HEART, Color(1.5, 1.1, .6, .28), 210. + i * 110., 2.2 + i * 1.2)
		_: up = 1.; open = 1.; fire = 1.; _wet(false)
	update(0.); var S: Array = SHOTS[id]; var e := u * u * (3. - 2. * u); var eye: Vector3 = (S[0][0] as Vector3).lerp(S[1][0], e); var at: Vector3 = (S[0][1] as Vector3).lerp(S[1][1], e); var c := Vector3(position.x, 0., position.z)
	if id == "z_open": var r := lerpf(530., 640., e); var a := lerpf(.65, -.75, e); eye = Vector3(sin(a) * r, lerpf(330., 400., e), cos(a) * r)
	var sh := (.9 * smoothstep(0., .2, u) * (1. - smoothstep(.8, 1., u)) if id in ["z_stir", "z_rise"] else 0.); var cam: Camera3D = main.pl.cam; cam.global_position = c + eye; cam.look_at(c + at + Vector3(sin(t * 31.), sin(t * 37.), 0) * sh, Vector3.UP); main.pl.global_position = c + eye + Vector3.DOWN * 400.
	if id == "z_home": # and there you are, between two of them, in the first morning there has been for a long time
		var dir := Vector3(sin(deg_to_rad(252.)), 0, cos(deg_to_rad(252.))); var y := 62.; var q := PhysicsRayQueryParameters3D.create(c + dir * 92. + Vector3.UP * 78., c + dir * 92. + Vector3.UP * 40.); q.exclude = [main.pl.get_rid()]; var hit: Dictionary = get_world_3d().direct_space_state.intersect_ray(q); if hit: y = hit.position.y
		var p: Vector3 = c + dir * 92. + Vector3.UP * y; main.pl.global_position = p; main.pl.body.rotation = Vector3(0, deg_to_rad(252.), 0); main.pl.visible = true; main.pl.body.visible = true; main.pl.hero.visible = true; main.pl.hero.hero(get_process_delta_time(), {speed = 0., vel = Vector3.ZERO, vy = 0., ground = true, mount = "", glide = false, swim = false, dive = 0., turn = 0., tool = "", tp = 0.}); main.pl.hero.position = Vector3.ZERO; if not did.has("said") and t > 1. and OS.has_environment("SNAP"): did.said = true; print("film stands at ", y, " ", hit.get("collider"), " ", hit.get("normal"), " ", position, " ", body.global_position)
		var side := Vector3(dir.z, 0, -dir.x); var k := smoothstep(.30, 1., u); k = k * k; cam.global_position = p + dir * (lerpf(3.6, 4.8, minf(u * 3., 1.)) + 390. * k) + side * (1.1 + 150. * k) + Vector3.UP * (1.15 + 34. * sqrt(k)); var to := c + Vector3.UP * 205. - cam.global_position; var el := lerpf(deg_to_rad(14.), atan2(to.y, Vector2(to.x, to.z).length()), smoothstep(0., .25, k)); el = minf(el, deg_to_rad(14. + 26. * smoothstep(.12, .5, u))); cam.rotation = Vector3(el, atan2(-to.x, -to.z), 0.)
func _once(k: String, now: bool, s: String, db: float, pitch: float) -> void:
	if now and not did.has(k): did[k] = true; Fx.sound(main, s, db, pitch)
