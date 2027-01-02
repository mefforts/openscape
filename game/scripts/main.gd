extends Node3D
var motion: Motion
var people: People
var fiends: Fiends
var world := World.new()
var env := Env.new()
var pl := Player.new()
var ga := Gather.new()
var ui := UI.new()
var life := Life.new()
var ready_ := false
var reads: Array = []
var arcade := Arcade.new()
var mending := Mending.new()
var who := -1 # the townsperson in reach, as a place in people.folk
var tales: Array = [] # [key, x, z] of the stones on the second island
var tale := ""
var near_book := false
var flyers: Array = []
var train: MeshInstance3D
var koi: Array = []
var falls: Node3D
var ind_t := 0.
var shot_mode := false
var benching := false
var tour: Tour
var wtime := 0.

## Full screen is not only for looks: in a window Windows lays every frame into the desktop itself, which on a laptop with two graphics chips cost 8 ms of a 19 ms frame
func fill_screen(on: bool, mode := DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN) -> void:
	DisplayServer.window_set_mode(mode if on else DisplayServer.WINDOW_MODE_WINDOWED); if ready_: ui._save()
func _ready() -> void:
	var said := OS.get_cmdline_user_args(); var first := ConfigFile.new()
	if DisplayServer.get_name() != "headless" and (said.is_empty() or said[0].begins_with("--tour")) and not (first.load("user://settings.cfg") == OK and first.get_value("g", "window", false)): fill_screen(true)
	if DisplayServer.get_name() != "headless" and said.size() and (said[0] in ["--selftest"] or said[0].begins_with("--shots") or OS.get_environment("SNAP") != ""): DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS, true); get_window().title = "Openscape, playing by itself" # somebody may be watching, or typing somewhere else
	if "--selftest" in said and "--screen=3" in said: get_window().set_disable_input.call_deferred(true) # a play-through: clicks into it do nothing
	for a in said: if a.begins_with("--screen="): fill_screen(true, int(a.substr(9)))
	var load_l := CanvasLayer.new(); var c := ColorRect.new(); c.color = Color(.03, .04, .07); c.set_anchors_preset(Control.PRESET_FULL_RECT); var l := Label.new(); l.text = "OPENSCAPE\n\nraising the land..."; l.set_anchors_preset(Control.PRESET_FULL_RECT); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; l.add_theme_font_size_override("font_size", 30); c.add_child(l); load_l.add_child(c); add_child(load_l)
	await get_tree().process_frame; await get_tree().process_frame
	var t0 := Time.get_ticks_msec(); RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	add_child(world); env.world = world; add_child(env); var cf := ConfigFile.new(); env.set_quality(cf.get_value("g", "q", 2) if cf.load("user://settings.cfg") == OK else 2)
	for a in said: if a.begins_with("--quality="): env.set_quality(clampi(int(a.substr(10)), 0, 3)) # 0 low, 1 medium, 2 high, 3 ultra, for this run only
	pl.world = world; pl.process_mode = Node.PROCESS_MODE_INHERIT; add_child(pl); pl.set_process(false); ga.world = world; ga.pl = pl; add_child(ga); ui.pl = pl; ui.env = env; ui.world = world; ui.ga = ga; add_child(ui); env.struck.connect(_struck); _life(); _reads(); add_child(arcade); arcade.setup(self); add_child(mending); mending.setup(self); life.env = env; add_child(life)
	print("  systems    %d ms" % (Time.get_ticks_msec() - t0)); pl.warp(Vector3(-190, world.height(-190, 150) + .1, 150), 1.05); print("  warp    %d ms" % (Time.get_ticks_msec() - t0)); env.snap(pl.cam, pl.global_position); pl.set_process(true); world.update(pl.global_position, 0.); ready_ = true; print("loaded in %d ms" % (Time.get_ticks_msec() - t0))
	tour = Tour.new(self); add_child(tour)
	for i in 8: await get_tree().process_frame
	load_l.queue_free()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shots="): _shots(a.substr(8))
		if a == "--bench": tour.bench()
		if a.begins_with("--bench="): tour.bench(2., false, a.substr(8).split(",")) # only these chapters, with their slowest moments
		if a.begins_with("--costs="): tour.costs(a.substr(8).split(","))
		if a == "--tour": tour.play()
		if a.begins_with("--tour="): tour.play(a.substr(7).split(","))
		if a == "--selftest": SelfTest.new().run(self)
	if not shot_mode and not benching and DisplayServer.get_name() != "headless": ui.open("help")

func _reads() -> void:
	tales = JSON.parse_string(FileAccess.get_file_as_string("res://world/tales.json"))
	for gi in world.groups.size(): var g: Array = world.groups[gi]; for an in world.lib[world.assets[int(g[0])].name].anchors: if an[0] == "read": for k in int(g[2]): reads.append(world.xform(int(g[1]) + k) * an[1])

var cars: Array = []
func _cars() -> void: # traffic on the north-south avenues; drivers brake for the player
	var r := RandomNumberGenerator.new(); r.seed = 8
	for i in 34:
		var kd: String = "car_" + "abcdefghij"[r.randi() % 10]; if i % 9 == 4: kd = "ck_tram"
		elif i % 6 == 1: kd = "ck_courier"
		var a: Dictionary = world.load_asset(kd); var n := MeshInstance3D.new(); n.mesh = a.mesh; add_child(n); var dn := 1. if i % 2 else -1.
		var ln := 880. + 100. * float(r.randi_range(0, 6)); cars.append([n, ln - 2.6 * dn, dn, r.randf() * 900., r.randf_range(8., 13.), 0., 7. if kd == "ck_tram" else 2.6]); n.rotation.y = 0. if dn > 0. else PI
		if a.far: n.visibility_range_end = 85.; var fr := MeshInstance3D.new(); fr.mesh = a.far; fr.visibility_range_begin = 85.; n.add_child(fr)
		if a.det: var dt := MeshInstance3D.new(); dt.mesh = a.det; dt.visibility_range_end = 45.; dt.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.add_child(dt)
func _drive(d: float, p: Vector3) -> void:
	for i in cars.size():
		var c: Array = cars[i]; var z: float = c[3]; var go: float = c[4]
		if absf(p.x - c[1]) < 2.4 and p.y < world.height(p.x, p.z) + 3.: var a: float = (p.z - (-120. + z if c[2] > 0. else 780. - z)) * c[2]; a -= c[6] - 2.6; if a > -c[6] * 2. and a < 17.: go = 0. if a < 8. else go * (a - 8.) / 9.
		for o in cars:
			if o[1] == c[1] and o != c: var g: float = fposmod(o[3] - z, 900.); g -= c[6] + o[6] - 5.2; if g < 14.: go = minf(go, maxf(0., (g - 6.5) * 1.4))
		c[5] = lerpf(c[5], go, 1. - exp(-d * 3.)); c[3] = fposmod(z + c[5] * d, 900.); var n: Node3D = c[0]; n.position = Vector3(c[1], 6.02, -120. + c[3] if c[2] > 0. else 780. - c[3])

var ships: Ships
var beasts: Beasts
var sweeps: Array = []
func _sweepers() -> void: # little robots that keep the canal walks clean, up one side and down again
	for i in 4:
		var h := Node3D.new(); add_child(h); var b := MeshInstance3D.new(); var a := world.load_asset("ck_sweeper"); b.mesh = a.mesh; b.visibility_range_end = 130.; h.add_child(b); var br := []
		for an in a.anchors:
			if an[0] == "brush": var m := MeshInstance3D.new(); m.mesh = world.load_asset("ck_brush").mesh; m.position = an[1]; m.visibility_range_end = 40.; h.add_child(m); br.append(m)
		sweeps.append([h, br, 1230. + (-24.6 if i % 2 else 24.6), 242. + 100. * (i / 2), i * 21., 0.])
func _sweep(d: float, p: Vector3) -> void:
	for s in sweeps:
		var h: Node3D = s[0]; if h.position.distance_squared_to(p) > 22500. and s[5] > 0.: s[4] += d; continue
		var stop := h.position.distance_to(p) < 1.7; if not stop: s[4] += d
		var L := 76.; var u := fposmod(s[4] * .9, L * 2.); var back := u > L; var z: float = s[3] + (L * 2. - u if back else u); var turn := clampf((u if not back else u - L) / 1.4, 0., 1.); s[5] = 1.
		h.position = Vector3(s[2] + sin(s[4] * .35) * .5, 6.12, z); h.rotation.y = (PI * turn if back else PI + PI * turn); for i in s[1].size(): s[1][i].rotation.y += (12.6 if i == 0 else -12.6) * d

var herd: Array = []
func _herd() -> void: # horses idling in the castle stable and grazing in the meadows
	for h in [[-546, -794.5, 1.2, 0], [-546, -789.6, 1.9, 0], [-546.5, -784.8, 1.4, 0], [-214, 176, .4, 1], [-222, 183, 2.2, 1], [-206, 187, 4.0, 1], [-120, -40, 5.1, 1], [-131, -47, 1.0, 1], [560, 560, 2.6, 1], [568, 552, .3, 1]]:
		var r := Rig.make("horse", world); add_child(r); r.position = Vector3(h[0], world.height(h[0], h[1]) if h[3] else 104.1, h[1]); r.rotation.y = h[2]; r.scale = Vector3.ONE * randf_range(.92, 1.06); r.phase = randf() * 9.; r.seed_t = randf() * 90.; herd.append([r, r.position, h[2], h[3], randf() * 20., 0.])
func _graze(d: float, eye: Vector3) -> void:
	for h in herd:
		var r: Rig = h[0]; var near := r.position.distance_squared_to(eye) < 130. * 130.; r.visible = near; if not near: continue
		h[4] += d; var sp := 0.; var cyc := fposmod(h[4], 26.)
		if h[3] == 1 and cyc > 17.: # stroll in a slow loop around home
			sp = 1.3 * smoothstep(17., 18., cyc) * (1. - smoothstep(25., 26., cyc)); var home: Vector3 = h[1] - r.position; var want := atan2(-home.x, -home.z) if home.length() > 7. else r.rotation.y + sin(h[4] * .1) * .3; r.rotation.y = lerp_angle(r.rotation.y, want, d * .8)
			var f := -r.global_basis.z.normalized() * sp * d; var q := r.position + f; q.y = world.height(q.x, q.z); r.position = q
		r.horse(d, {speed = sp, vel = Vector3(0, 0, -sp), vy = 0., ground = true, mount = "", glide = false, swim = false, turn = 0., tool = "", tp = 0., graze = (smoothstep(1., 3., cyc) * (1. - smoothstep(14., 16., cyc))) if h[3] == 1 else 0.})

func _life() -> void: # things that move: sky traffic, monorail, holographic koi, waterfall
	for i in 54: var m := MeshInstance3D.new(); m.mesh = world.load_asset("fly_a" if i % 3 else "fly_b").mesh; m.visibility_range_end = 700; m.scale = Vector3.ONE * 1.15; add_child(m); flyers.append([m, (i % 9 - 4) * 100 + 0., 30. + (i % 6) * 13. + randf() * 4., randf() * 1200., randf_range(17, 30) * (1 if i % 2 else -1), i % 2 == 0])
	train = MeshInstance3D.new(); train.mesh = world.load_asset("mono_train").mesh; add_child(train)
	for i in 3: var k := MeshInstance3D.new(); k.mesh = world.load_asset("koi").mesh; var mt := ShaderMaterial.new(); mt.shader = load("res://shaders/holo.gdshader"); mt.set_shader_parameter("swim", 3.2); k.material_override = mt; k.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; k.extra_cull_margin = 20; k.scale = Vector3.ONE * [1.5, 1., .8][i]; add_child(k); koi.append(k)
	falls = Node3D.new(); add_child(falls); var sh: Shader = load("res://shaders/falls.gdshader"); var smt := ShaderMaterial.new(); smt.shader = sh
	# the main curtain and four thinner strands that leave the lip at other heights: [x, half width at the lip, spread, start height share, throw]
	for q in [[-1180., 6.5, 3.4, 1., 7.], [-1191.5, 1.5, 1.2, .93, 4.5], [-1169.2, 2.1, 1.4, .90, 5.], [-1198., .9, .8, .80, 3.6], [-1161.5, 1.1, .9, .74, 3.8]]: _fall(q, smt)
	_brook(); _mist()
	fiends = Fiends.new(); add_child(fiends); fiends.setup(world); motion = Motion.new(); add_child(motion); motion.setup(world, env); small = Small.new(); add_child(small); small.setup(self); people = People.new(); add_child(people); people.setup(world); world.folk = people; _herd(); _cars(); _sweepers(); ships = Ships.new(); add_child(ships); ships.setup(world); beasts = Beasts.new(); add_child(beasts); beasts.setup(world, env); beasts.pl = pl; _halo(); _flames(); _fountain()

func _fountain() -> void: # still water in the basin, and a stream from every pair of stone hands
	if world.waters.is_empty(): return
	var pm := ShaderMaterial.new(); pm.shader = load("res://shaders/pool.gdshader"); var sm := ShaderMaterial.new(); sm.shader = load("res://shaders/falls.gdshader"); var hits: PackedVector2Array = []; var pool: MeshInstance3D
	for q in world.waters:
		if q[0] == "pool": pool = MeshInstance3D.new(); var pl_ := PlaneMesh.new(); pl_.size = Vector2(11.2, 11.2); pool.mesh = pl_; pool.material_override = pm; pool.position = q[1]; pool.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; pool.visibility_range_end = 220.; add_child(pool)
		elif q[0] == "pond":
			var dm := pm.duplicate() as ShaderMaterial; dm.set_shader_parameter("pond", 1.); dm.set_shader_parameter("hits", PackedVector2Array([Vector2(99, 99), Vector2(99, 99), Vector2(99, 99), Vector2(99, 99)])); var pd := MeshInstance3D.new(); var dp := PlaneMesh.new(); dp.size = Vector2(21, 21); pd.mesh = dp; pd.material_override = dm; pd.transform = Transform3D(q[2], q[1]); pd.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; pd.visibility_range_end = 260.; add_child(pd)
	for q in world.waters:
		if q[0] != "pour" or not pool: continue
		var o: Vector3 = q[1]; var dir := Vector3(q[2].x, 0, q[2].z).normalized(); var side := Vector3(dir.z, 0, -dir.x); var drop := o.y - pool.position.y; var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var N := 12; var foot := Vector3.ZERO
		for blade in 2:
			for i in N:
				for e in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]:
					var t := float(i + e[1]) / N; var w := .13 + .10 * t; var c := dir * t * .85 + Vector3.DOWN * drop * t * t; var s := side if blade == 0 else (dir * .8 + Vector3.UP * .1); foot = o + c
					st.set_uv(Vector2(e[0], t * .86)); st.set_uv2(Vector2(.9, o.x * .13 + blade * .4)); st.set_normal((dir + Vector3.UP * .4).normalized()); st.add_vertex(c + s * (e[0] * 2. - 1.) * w)
		var f := MeshInstance3D.new(); f.mesh = st.commit(); f.material_override = sm; f.position = o; f.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; f.visibility_range_end = 160.; add_child(f); hits.append(Vector2(o.x - pool.position.x, o.z - pool.position.z) + Vector2(dir.x, dir.z) * .85)
		var sp := Fx.burst(self, Vector3(pool.position.x + hits[-1].x, pool.position.y + .05, pool.position.z + hits[-1].y), {n = 30, col = Color(.9, .95, 1, .13), size = .11, speed = 1.7, spread = 50., grav = Vector3(0, -6., 0), life = .55, loop = true, grow = 1.6}); sp.visibility_range_end = 90.
	pm.set_shader_parameter("hits", hits)

func _flames() -> void: # every hearth, brazier and torch burns: one camera-facing sheet each, all in one draw
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; var qm := QuadMesh.new(); qm.size = Vector2(1, 1); qm.center_offset = Vector3(0, .5, 0); mm.mesh = qm; mm.instance_count = world.flames.size()
	for i in world.flames.size(): var f: Array = world.flames[i]; mm.set_instance_transform(i, Transform3D(Basis.IDENTITY, f[0])); mm.set_instance_custom_data(i, Color(f[1], f[2], fposmod(f[0].x * .37 + f[0].z * .71, 1.), 0.))
	var h := MultiMeshInstance3D.new(); h.multimesh = mm; h.material_override = ShaderMaterial.new(); h.material_override.shader = load("res://shaders/flame.gdshader"); world.flame_mat = h.material_override; h.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; h.custom_aabb = AABB(Vector3(-8750, -300, -2600), Vector3(11350, 2200, 5200)); add_child(h)

func _halo() -> void: # the ring as a beacon: air glowing round every span, embers falling from the broken end
	var at := []; var tip := Vector3.ZERO; var n := 0
	for g in world.groups:
		var nm: String = world.assets[int(g[0])].name
		if nm == "ring_seg" or nm == "ring_shard":
			for i in int(g[2]):
				var o := (int(g[1]) + i) * 8; var p := Vector3(world.inst[o], world.inst[o + 1], world.inst[o + 2])
				if nm == "ring_seg" and world.inst[o + 7] > .8: at.append(p)
				elif nm == "ring_shard" and p.y > 150.: tip += p; n += 1
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; var qm := QuadMesh.new(); qm.size = Vector2(2, 2); mm.mesh = qm; mm.instance_count = at.size() + 1
	for i in at.size(): mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * 330.), at[i])); mm.set_instance_color(i, Color(1., 0, 0))
	if n: tip /= n
	mm.set_instance_transform(at.size(), Transform3D(Basis.from_scale(Vector3.ONE * 620.), tip)); mm.set_instance_color(at.size(), Color(1.6 if n else 0., 0, 0))
	var h := MultiMeshInstance3D.new(); h.multimesh = mm; h.material_override = ShaderMaterial.new(); h.material_override.shader = load("res://shaders/halo.gdshader"); h.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; h.custom_aabb = AABB(Vector3(-8750, -300, -2600), Vector3(11350, 2200, 5200)); add_child(h)
	if n: var e := Fx.burst(self, tip, {n = 130, col = Color(4.2, 2.2, .7), col2 = Color(2.6, .7, .15), size = 3.4, speed = 5., spread = 180., grav = Vector3(1.2, -2.1, .6), life = 17., loop = true, glow = true, box = Vector3(75, 45, 75)}); e.visibility_aabb = AABB(Vector3(-500, -900, -500), Vector3(1000, 1100, 1000))

func _fall(q: Array, smt: ShaderMaterial) -> void:
	var x0: float = q[0]; var z := 500.; while z < 640. and world.height(x0, z) > 30.: z += .5
	# the river leaves the rock at its true edge
	var brim := z - 26.; var bed := world.height(x0, brim)
	while brim < z and world.height(x0, brim) > bed - 1.: brim += .5
	var top := (world.height(x0, brim - 1.) + .35 if q[3] >= 1. else (world.height(x0, z - 6.) + .6) * float(q[3])); var zs := brim + 1.5 if q[3] >= 1. else _cliff(top, z - 4.); var prof := [Vector2(zs - (9. if q[3] >= 1. else 1.), top), Vector2(zs - (2. if q[3] >= 1. else .3), top - .1)]; var n := 26
	for i in n: var u := float(i + 1) / n; var y := top * (1. - u * u); prof.append(Vector2(maxf((brim + 2.2 if q[3] >= 1. else z + 1.) + u * float(q[4]), _cliff(y, brim if q[3] >= 1. else z)), y))
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var C := 8 if q[1] > 3. else 3
	for i in prof.size() - 1:
		for c in C:
			for e in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]:
				var p: Vector2 = prof[i + e[1]]; var v := float(i + e[1]) / n; var u := float(c + e[0]) / C; var w: float = float(q[1]) + float(q[2]) * v; var bow := sin(u * PI) * float(q[1]) * .30 * smoothstep(0., .12, v)
				st.set_uv(Vector2(u, v)); st.set_uv2(Vector2(q[1], fposmod(x0 * .137, 1.))); st.set_normal(Vector3((u - .5) * .9, .35, 1).normalized()); st.add_vertex(Vector3(x0 + (u * 2. - 1.) * w, p.y, p.x + bow))
	var fm := MeshInstance3D.new(); fm.mesh = st.commit(); fm.material_override = smt; fm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; falls.add_child(fm); var fe: Vector2 = prof[-1]; falls.set_meta("foot", maxf(fe.x, falls.get_meta("foot", 0.)))

func _spring() -> void: for f in [[-1183.5, 62.8, 452.5, 0., 1.5, 1.1, 6.6, 3.2], [-1188.2, 60.4, 454., .2, .5, .5, 4.2, 1.8]]: caves._fall(f, falls, {org = [0., 0., 0.]})
const BROOK := [56.3, -1204., 450., -1160., 522.] # the level of the water above the falls in the Verdance (tools/settle.py dug its bed), and the box it lies in
func _brook() -> void:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var lip := 505.; while lip < 530. and world.height(-1180., lip) > BROOK[0] - 1.9: lip += .25
	for x in range(int(BROOK[1]), int(BROOK[3])): for z in range(int(BROOK[2]), int(BROOK[4])):
		if z + 1. > lip + 1. or z > 498 and absf(x + 1180.) > 11.: continue
		var lo := 1e9; for e in [[0, 0], [1, 0], [0, 1], [1, 1]]: lo = minf(lo, world.height(x + e[0], z + e[1]))
		if lo > BROOK[0] or lo < BROOK[0] - 3.4: continue
		for e in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]: st.set_normal(Vector3.UP); st.add_vertex(Vector3(x + e[0], BROOK[0], z + e[1]))
	var mi := MeshInstance3D.new(); mi.mesh = st.commit(); var mt := ShaderMaterial.new(); mt.shader = load("res://shaders/brook.gdshader"); mt.set_shader_parameter("spring", Vector2(-1183., 456.)); mt.set_shader_parameter("lip", lip); mi.material_override = mt; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.visibility_range_end = 900.; falls.add_child(mi)
func _mist() -> void: # spray thrown up where it lands, and a slow veil hanging in front of the cliff
	var z: float = falls.get_meta("foot"); var box := AABB(Vector3(-60, -10, -50), Vector3(120, 90, 110))
	Fx.burst(falls, Vector3(-1180, 1.2, z + 1.), {n = 120, col = Color(.92, .97, 1, .20), size = 10., speed = 6., spread = 75., grav = Vector3(0, -.5, 0), life = 4.5, loop = true, box = Vector3(11, 1, 2), grow = 1.7}).visibility_aabb = box
	Fx.burst(falls, Vector3(-1180, 14., z + 5.), {n = 26, col = Color(.90, .95, 1, .055), size = 30., speed = 1.2, spread = 180., grav = Vector3(.25, .12, 0), life = 14., loop = true, box = Vector3(22, 12, 5), grow = 1.5}).visibility_aabb = box
	Fx.burst(falls, Vector3(-1180, 30., z - 4.), {n = 90, col = Color(1, 1, 1, .4), size = .5, speed = 2.5, dir = Vector3(0, -1, .6), spread = 40., grav = Vector3(0, -9., 0), life = 2.4, loop = true, box = Vector3(9, 9, 2)}).visibility_aabb = box

func _cliff(y: float, z0: float) -> float:
	var z := z0; while z < z0 + 40 and world.height(-1180, z) > y - .5: z += .5
	return z + .8

var behind: Elsewhere
var home: Home
var errand: Errand
var loose: Loose
var greats: Greats
var realms: Realms
var tales_: Tales
var hold: Hold
var quarters: Quarters
var vistas: Vistas
var gates: Gates
var corners: Corners; var nooks: Corners; var caves: Caves
var drakes: Drakes
var deep: Deep
var skills: Skills
var trade: Trade
var fray: Fray
var book: Book
var lamp: FirstLamp
var small: Small
var armoury: Armoury
var pets: Pets
var wear: Wear
var abroad := false
var stowed := [] # [thing, its layers] while the islands are out of the picture
## far out, places are measured from a middle that has moved, so what stands on the islands would be drawn in the wrong country: it is taken out of the picture until we are home
func _abroad() -> void:
	abroad = world.land.org != Vector2.ZERO; world.abroad(abroad)
	if not abroad:
		for q in stowed: if is_instance_valid(q[0]): q[0].layers = q[1]
		stowed.clear(); return
	for c in get_children():
		if not c is Node3D or c == world or c == env or c == pl or c == people or c == ships or c == beasts or c == behind or c is Home or c is Errand or c is Loose or c is Greats or c is Realms or c is Hold or c is Quarters or c is Corners or c is Caves or c is Vistas or c is Drakes or c is Deep or c is Fray or c is Book or c is Pets: continue
		var all := c.find_children("*", "VisualInstance3D", true, false); if c is VisualInstance3D: all.append(c)
		for v in all: if not v is Light3D and v.layers != 0: stowed.append([v, v.layers]); v.layers = 0
func _process(d: float) -> void:
	if not ready_: return
	var w0 := Time.get_ticks_usec()
	if not pl.cam_free: _settle()
	if abroad != (world.land != null and world.land.org != Vector2.ZERO): _abroad()
	var p := pl.global_position; world.focus = p + (pl.velocity * .9 if pl.velocity.length() > 12. else Vector3.ZERO) if not pl.cam_free else pl.cam.global_position; # at speed, load what is ahead
	ind_t -= d
	if ind_t < 0:
		ind_t = .15; var o := pl.cam.global_position; var h := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(o, o + Vector3.UP * 26., 1, [pl.get_rid()])); set_meta("ind", 1. if h else 0.)
	env.indoor = lerpf(env.indoor, maxf(get_meta("ind", 0.), smoothstep(.3, .8, env.gloom)), 1. - exp(-d * 5.)) if not shot_mode else maxf(get_meta("ind", 0.), smoothstep(.3, .8, env.gloom))
	var z := Time.get_ticks_usec()
	env.update(d, pl.cam, p); z = world.slow(z, "all sky")
	arcade.update(d); _graze(d, pl.cam.global_position); z = world.slow(z, "all grazing")
	fiends.update(d, pl.cam.global_position, p if not pl.cam_free else pl.cam.global_position); z = world.slow(z, "all creatures")
	life.update(p if not pl.cam_free else pl.cam.global_position); small.update(d, p if not pl.cam_free else pl.cam.global_position); z = world.slow(z, "all small life")
	people.wet = env.cur[2]; env.din = people.din; people.update(d, pl.cam.global_position); z = world.slow(z, "townsfolk"); motion.update(d, pl.cam.global_position); z = world.slow(z, "motion"); ships.update(d, pl.cam.global_position); beasts.update(d, pl.cam.global_position, p if not pl.cam_free else Vector3(0, 9999, 0), pl.velocity.length(), pl.mount == "" and not pl.cam_free); z = world.slow(z, "beasts and ships"); mending.update(d, pl.cam.global_position); z = world.slow(z, "all great motion")
	if behind == null: behind = Elsewhere.new(); add_child(behind); behind.setup(self)
	if home == null: home = Home.new(); add_child(home); caves = Caves.new(); add_child(caves); caves.setup(self); _spring(); home.setup(self); errand = Errand.new(); add_child(errand); errand.setup(self); if loose == null: loose = Loose.new(); add_child(loose); loose.setup(self); greats = Greats.new(); add_child(greats); greats.setup(self); realms = Realms.new(); add_child(realms); realms.setup(self); tales_ = Tales.new(); add_child(tales_); tales_.setup(self); hold = Hold.new(); add_child(hold); hold.setup(self); quarters = Quarters.new(); add_child(quarters); quarters.setup(self); vistas = Vistas.new(); add_child(vistas); vistas.setup(self); gates = Gates.new(); add_child(gates); gates.setup(self); corners = Corners.new(); add_child(corners); corners.setup(self); nooks = Corners.new(); nooks.isle = true; add_child(nooks); nooks.setup(self); drakes = Drakes.new(); add_child(drakes); drakes.setup(self)
	if deep == null: deep = Deep.new(); add_child(deep); deep.setup(self)
	if skills == null:
		skills = Skills.new(); add_child(skills); skills.setup(self)
		ga.main_region = func() -> String: return env.region
	if trade == null: trade = Trade.new(); add_child(trade); trade.setup(self)
	if fray == null: fray = Fray.new(); add_child(fray); fray.setup(self)
	if wear == null: wear = Wear.new(); add_child(wear); wear.setup(self)
	if book == null: book = Book.new(); add_child(book); book.setup(self)
	if pets == null: pets = Pets.new(); add_child(pets); pets.setup(self)
	if armoury == null: armoury = Armoury.new(); add_child(armoury); armoury.setup(self)
	if lamp == null: lamp = FirstLamp.new(); add_child(lamp); lamp.setup(self)
	if pl.stable == null: pl.stable = Stable.new(); pl.body.add_child(pl.stable); pl.stable.setup(self); pl.stable.visible = false
	behind.update(d); z = world.slow(z, "behind"); home.update(d); z = world.slow(z, "home"); errand.update(d); loose.update(d); z = world.slow(z, "loose"); greats.update(d); z = world.slow(z, "greats"); realms.update(d); z = world.slow(z, "realms"); tales_.update(d); z = world.slow(z, "tales"); hold.update(d); z = world.slow(z, "hold"); quarters.update(d); z = world.slow(z, "quarters"); vistas.update(d); z = world.slow(z, "vistas"); gates.update(d); z = world.slow(z, "gates"); corners.update(d); z = world.slow(z, "corners"); nooks.update(d); z = world.slow(z, "nooks"); caves.update(d); z = world.slow(z, "caves"); drakes.update(d); z = world.slow(z, "drakes"); deep.update(d); skills.update(d); trade.update(d); z = world.slow(z, "all doors and trades"); fray.update(d); z = world.slow(z, "all fighting"); wear.update(d); book.update(d); pets.update(d); lamp.update(d); z = world.slow(z, "lamp"); armoury.update(d); pl.stable.update(d); z = world.slow(z, "all belongings")
	world.update(pl.cam.global_position, d); z = world.slow(z, "all world")
	ga.update(d); z = world.slow(z, "all gathering")
	ui.update(d); z = world.slow(z, "all screen")
	near_book = false
	if ga.state == "" and pl.mount == "":
		for r in reads: if p.distance_squared_to(r - Vector3.UP * 1.2) < 1.9: near_book = true; ui.prompt.text = "E   Take a book from the shelf"; tale = ""; break
		for r in tales: if Vector2(p.x - r[1], p.z - r[2]).length_squared() < 12.: near_book = true; tale = r[0]; ui.prompt.text = "E   Read the stone"; break
		var thr: String = behind.seek(p); if thr == "": thr = deep.seek(p)
		if thr == "" : thr = home.seek(p)
		if thr == "": thr = errand.seek(p)
		if thr == "": thr = greats.seek(p)
		if thr == "": thr = tales_.seek(p)
		if thr == "": thr = hold.seek(p)
		if thr == "": thr = quarters.seek(p)
		if thr == "": thr = vistas.seek(p)
		if thr != "": near_book = true; tale = "|"; ui.prompt.text = "E   " + thr
		var todo := mending.seek(p) if thr == "" else ""; if todo != "": near_book = true; tale = "~"; ui.prompt.text = todo
		elif Play.game and not arcade.playing and arcade.seek(p, pl.yaw): near_book = true; tale = "#"; ui.prompt.text = "E   Play  " + Arcade.NAMES[arcade.spots[arcade.near][1]]
		if not near_book and ga.target < 0 and not pl.ui_open:
			var pal := beasts.friend(p); var up_ := beasts.underfoot(p) if pal.is_empty() and pl.perch.is_empty() else []
			if pl.perch.size(): near_book = true; tale = "_"; ui.prompt.text = "Space   Jump down"
			elif pal.size(): near_book = true; tale = "%"; ui.prompt.text = "E   " + ("Ride the " + pal[0].kind if Beasts.STEEDS.has(pal[0].kind) else "Say hello")
			elif up_.size(): near_book = true; tale = "^"; ui.prompt.text = "E   Climb the hillwalker"
			elif pl.deck < 0 and pl.mount == "" and ships.seek(p) >= 0: near_book = true; tale = "s"; ui.prompt.text = "E   Climb aboard"
			elif Play.game:
				who = people.beside(p, pl.yaw); if who >= 0 and ui.hush < .2: near_book = true; tale = "@"; ui.prompt.text = "E   " + {"": "Speak", "smith": "Speak to the smith", "cook": "Ask what is cooking", "merchant": "See what is for sale"}[Trade.ROLE.get(people.names[int(people.folk[who])], "")]
	var t := Time.get_ticks_msec() * .001; var city := p.distance_squared_to(Vector3(1180, 0, 330)) < 1500. * 1500.
	for c in cars: (c[0] as Node3D).visible = city
	if city:
		_drive(d, p); _sweep(d, p)
		for f in flyers: var u := fposmod(f[3] + t * f[4], 1240.) - 620.; var y: float = f[2] + sin(t * .5 + f[3]) * .8; f[0].position = Vector3(1180 + f[1] + signf(f[4]) * 3., y, 330 + u) if f[5] else Vector3(1180 + u, y + 6., 330 + f[1] + signf(f[4]) * 3.); f[0].rotation.y = (0. if f[4] < 0 else PI) if f[5] else (PI / 2 if f[4] < 0 else -PI / 2)
		var s := fposmod(t * 24., 1600.); var e := int(s / 400.); var v := s - e * 400. - 200.; train.position = [Vector3(1180 + v, 20, 130), Vector3(1380, 20, 330 + v), Vector3(1180 - v, 20, 530), Vector3(980, 20, 330 - v)][e]; train.rotation.y = [0., -PI / 2, PI, PI / 2][e]
		for i in 3: var a: float = t * [.045, -.06, .07][i] + i * 2.1; var r: float = [118., 200., 290.][i]; koi[i].position = Vector3(1180 + cos(a) * r, [150., 96., 66.][i] + sin(t * .3 + i) * 7., 330 + sin(a) * r); koi[i].rotation.y = -a + (PI if i != 1 else 0.)
	for n in koi + [train]: n.visible = city
	wtime = (Time.get_ticks_usec() - w0) / 1000.

func _input(e: InputEvent) -> void:
	if ready_ and e is InputEventKey and e.pressed and not e.echo and e.physical_keycode == KEY_F11: fill_screen(DisplayServer.window_get_mode() < 3); get_viewport().set_input_as_handled(); return
	if ready_ and not benching and e is InputEventKey and e.pressed and not e.echo and e.physical_keycode == KEY_T: tour.play(); get_viewport().set_input_as_handled(); return
	if ready_ and e is InputEventKey and e.pressed and not e.echo and e.physical_keycode == KEY_E and near_book and not pl.ui_open:
		if tale == "~": mending.act()
		elif tale == "|" and behind.seek(pl.global_position) != "": behind.act()
		elif tale == "|" and deep.seek(pl.global_position) != "": deep.act()
		elif tale == "|" and home.seek(pl.global_position) != "": home.act()
		elif tale == "|" and errand.seek(pl.global_position) != "": errand.act()
		elif tale == "|" and greats.here >= 0: greats.act()
		elif tale == "|" and tales_.here != null: tales_.act()
		elif tale == "|" and hold.seek(pl.global_position) != "": hold.act()
		elif tale == "|" and quarters.seek(pl.global_position) != "": quarters.act()
		elif tale == "|": vistas.act()
		elif tale == "#": arcade.play()
		elif tale == "%": befriend()
		elif tale == "^": climb()
		elif tale == "s":
			var no := ships.seek(pl.global_position)
			if no >= 0 and pl.haul.is_empty(): pl.board(no)
		elif tale == "_": pl.jump()
		elif tale == "@":
			var fg := people.names[int(people.folk[who])]; var there: bool = not world.land.town.is_empty() and world.land.away(pl.global_position.x, pl.global_position.z); var l: Array
			posted_ = false
			if there: l = _abroad_talk(fg)
			else: l = Talk.line(fg, env.region, pl.global_position, ui.LAND, ui.found, world.night, env.cur[2])
			if Trade.ROLE.has(fg) and not posted_: trade.open(fg, l)
			ui.speak(l[0], l[1], (1.32 if fg in ["dress", "curl", "goodwife", "maid", "coat"] else .84) * (.93 + .14 * people.folk[who + 14]))
		else: ui.read(tale)
		get_viewport().set_input_as_handled()

var posted_ := false # a letter changed hands
func _abroad_talk(fg: String) -> Array: # in a town of the wide world: a letter delivered, or one to carry, or only talk
	var t: Dictionary = world.land.town; var ea := errand.asked(t); if ea.size(): posted_ = true; return ea
	var l = Letters.to_town(int(t.i))
	if l != null and Vector2(t.x - pl.global_position.x - world.land.org.x, t.q - pl.global_position.z - world.land.org.y).length() < t.r + 60.:
		posted_ = true; Trade.coin += 15; var r := Letters.take(l, t); Skills.gain("post", 80.); ga.bag[r[2]] = ga.bag.get(r[2], 0) + (2 if Letters.gifts.has("library") else 1); Fx.sound(self, "discover", -7., 1.12); ui.posted("%d letter%s carried. They call you %s." % [Letters.done, "" if Letters.done == 1 else "s", Letters.rank()]); return [r[0], r[1]]
	if randf() < (.75 if Letters.done == 0 and Letters.held.is_empty() else .30): var s := Letters.give(world.land, t); if s != "": posted_ = true; Fx.sound(self, "page", -4.); ui.posted(""); return [Talk.WHO.get(fg, "Stranger"), s]
	return Talk.country(fg, world.land, world.night, env.cur[2])

func befriend() -> void:
	var q := beasts.friend(pl.global_position); if q.is_empty(): return
	var k: String = q[0].kind; var a: Dictionary = q[1]; beasts._say(k, a, 4.); Fx.burst(self, Vector3(a.x - world.land.org.x, a.y + 1.4, a.z - world.land.org.y), {n = 16, col = Color(3., 1.7, .8, .9), size = .12, glow = true, speed = 1.6, spread = 180., grav = Vector3(0, .9, 0), life = 1.2, grow = 1.3})
	if not Beasts.STEEDS.has(k): a.st = 0; a.t = 3.; q[0].trust = 6.; Skills.gain("friend", 25.); ui.say({puff = "It is as soft as it looks", fleet = "It breathes on your hand, and is gone"}.get(k, "It thinks about you for a while")); return
	var first: bool = not Letters.friends.has(k); Skills.gain("friend", 200. if first else 25.); Letters.friends[k] = a.coat; Letters.steed = k; Letters.save_(); beasts.leave(q[0], a); pl.yaw = a.yaw; pl.set_mount("horse")
	if first: ui.announce(Beasts.STEEDS[k][5], "It %s. Press H and it will come." % Beasts.STEEDS[k][4], 58); ui.look_t = 7.; Fx.sound(self, "discover", -8., .9)
func climb() -> void:
	var q := beasts.underfoot(pl.global_position); if q.is_empty(): return
	pl.set_mount(""); pl.perch = [q[0], q[1], 0., -5.2, beasts.walker(q[0], q[1]).basis.get_euler().y]; Fx.sound(self, "whoosh", -8., .7); Fx.sound(self, "giant", -4.); Skills.gain("climb", 40.); ui.announce("The Hillwalker", "it has noticed, and does not mind", 58); ui.look_t = 7.

func _struck(q: Vector3) -> void: # lightning burns the ground, sets it alight; rain turns the fire to steam
	var g := world.height(q.x, q.z)
	if g < .2: Fx.burst(self, Vector3(q.x, .2, q.z), {n = 50, col = Color(.85, .95, 1, .8), size = .5, speed = 14., spread = 30., life = 1.4}); return
	var d := Decal.new(); d.size = Vector3(9, 6, 9); var im := Image.create(128, 128, true, Image.FORMAT_RGBA8); var n := FastNoiseLite.new(); n.frequency = .06; n.seed = randi()
	for y in 128: for x in 128: var v := Vector2(x - 64, y - 64) / 64.; var a := atan2(v.y, v.x); var r := v.length() + n.get_noise_2d(cos(a) * 60, sin(a) * 60) * .55 + n.get_noise_2d(x * 2, y * 2) * .15; im.set_pixel(x, y, Color(.015, .012, .012, clampf((.72 - r) * 2.4, 0, .95)))
	im.generate_mipmaps(); d.texture_albedo = ImageTexture.create_from_image(im); add_child(d); d.global_position = Vector3(q.x, g, q.z); env.scorch.append(d); if env.scorch.size() > 14: env.scorch.pop_front().queue_free()
	Fx.burst(self, Vector3(q.x, g + .3, q.z), {n = 60, col = Color(4, 2.4, .9), size = .06, speed = 15., spread = 60., life = 1.3, glow = true}); Fx.flash(self, Vector3(q.x, g + 3, q.z), Color(.8, .85, 1), 20., 60., .35)
	var f := Fx.burst(self, Vector3(q.x, g + .3, q.z), {n = 40, col = Color(3.2, 1.3, .35, .8), col2 = Color(1.4, .25, .05, .5), size = .9, speed = 2.2, spread = 18., grav = Vector3(0, 1.8, 0), life = .9, glow = true, loop = true, box = Vector3(1.2, .1, 1.2), grow = .1}); var l := OmniLight3D.new(); l.light_color = Color(1, .5, .2); l.light_energy = 3.; l.omni_range = 11; f.add_child(l); l.position.y = 1.
	var s := Fx.burst(self, Vector3(q.x, g + 1., q.z), {n = 26, col = Color(.32, .32, .34, .35), size = 2.6, speed = 2.2, spread = 20., grav = Vector3(.6, 1.2, .3), life = 4., loop = true, grow = 2.4}); var tm := 7. if env.cur[2] > .3 else 22.; get_tree().create_timer(tm).timeout.connect(func(): f.emitting = false; l.queue_free()); get_tree().create_timer(tm + 6.).timeout.connect(func(): f.queue_free(); s.queue_free())

func _settle() -> void: # far from the middle, everything near the traveller is moved back towards it, all at once and with nothing to see
	if env.beyond.size(): return # not while indoors: the room would stay behind
	var by: Vector3 = world.land.settle(pl.global_position)
	if by != Vector3.ZERO: pl.global_position -= by; pl.cam.global_position -= by; pl.moved(by); if loose: loose.moved(-by)

func journey(tx: float, tz: float, face := INF) -> void: # straight to a place given by its true position
	world.land.shift(world.land.want(tx, tz)); var x: float = tx - world.land.org.x; var z: float = tz - world.land.org.y; world.land.update(0., Vector3(x, 0, z), true); var y := world.height(x, z)
	pl.warp(Vector3(x, maxf(y, -1.) + .4, z)); world.last_cell = Vector2i(99999, 9); world.update(pl.global_position, .1); env.snap(pl.cam, pl.global_position)
	if face < INF: pl.yaw = face

func place(o: Dictionary) -> void:
	if pets == null: pets = Pets.new(); add_child(pets); pets.setup(self)
	if behind and behind.at >= 0: behind._clear()
	if home and home.at != "": home._clear()
	if deep and deep.at >= 0: deep._clear()
	if o.has("deep"): # [which, chamber 0 to 4, metres before its middle, aside, up]: under the ground
		if behind == null: behind = Elsewhere.new(); add_child(behind); behind.setup(self)
		if deep == null: deep = Deep.new(); add_child(deep); deep.setup(self)
		if fray == null: fray = Fray.new(); add_child(fray); fray.setup(self)
		var d0: Array = o.deep; pl.global_position = Vector3(0, Deep.UP, 0); deep.build(int(d0[0]), Vector3(0, Deep.UP, 0)); var ch := int(d0[1]); for i in ch: deep.gates[i].visible = false; deep.open = i + 1
		if ch: deep.chamber(ch)
		var dm := deep.mid(ch); o = o.duplicate(); o.pos = [dm.x + float(d0[3]), Deep.UP + dm.y + float(d0[4]), dm.z + float(d0[2])]; o.rel = false; pl.global_position = Vector3(o.pos[0], o.pos[1], o.pos[2])
	env.plain = o.has("plain"); env.sky_mat.set_shader_parameter("clean", 0. if env.plain else 1.); env.env.ssao_enabled = env.quality >= 3; env.touch.enabled = env.quality == 2 and not env.plain; if o.has("ao"): env.touch.enabled = o.ao == 1; env.env.ssao_enabled = o.ao == 2 # contact shading: 0 none, 1 ours, 2 the engine's
	if o.has("ao") and o.ao == 2: RenderingServer.environment_set_ssao_quality(RenderingServer.ENV_SSAO_QUALITY_VERY_LOW, true, .5, 2, 50., 300.)
	world.mat("surface").set_shader_parameter("fine", 0. if env.plain else 1.)
	if o.has("home"): # [which, x, z, up, seed]: inside a house; pos is not used
		if home == null: home = Home.new(); add_child(home); caves = Caves.new(); add_child(caves); caves.setup(self); _spring(); home.setup(self); errand = Errand.new(); add_child(errand); errand.setup(self); if loose == null: loose = Loose.new(); add_child(loose); loose.setup(self); greats = Greats.new(); add_child(greats); greats.setup(self); realms = Realms.new(); add_child(realms); realms.setup(self); tales_ = Tales.new(); add_child(tales_); tales_.setup(self); hold = Hold.new(); add_child(hold); hold.setup(self); quarters = Quarters.new(); add_child(quarters); quarters.setup(self); vistas = Vistas.new(); add_child(vistas); vistas.setup(self); gates = Gates.new(); add_child(gates); gates.setup(self); corners = Corners.new(); add_child(corners); corners.setup(self); nooks = Corners.new(); nooks.isle = true; add_child(nooks); nooks.setup(self); drakes = Drakes.new(); add_child(drakes); drakes.setup(self)
		var h0: Array = o.home; env.hour = o.get("h", 14.); home.build(h0[0], Vector3(0, Home.HIGH, 0), int(h0[4]) if h0.size() > 4 else 1); o = o.duplicate(); o.pos = [h0[1], Home.HIGH + float(h0[3]), h0[2]]; o.rel = false
	if o.has("beyond"): # [which place, x, z, up]: behind a door
		if behind == null: behind = Elsewhere.new(); add_child(behind); behind.setup(self)
		var b0: Array = o.beyond; behind.build(int(b0[0]), Vector3(0, Elsewhere.UP, 0)); o = o.duplicate(); o.pos = [b0[1], Elsewhere.UP + float(b0[3]), b0[2]]; o.rel = false
	if o.has("town"): # [its name, metres along its street, across it, up]: yaw nought looks back along the street to the middle
		for t in world.land.ways.towns: if t.n == o.town[0]: o = o.duplicate(); var al := Vector2(sin(t.a), cos(t.a)); var at: Vector2 = Vector2(t.x, t.q) + al * o.town[1] + Vector2(al.y, -al.x) * o.town[2]; o.wide = [at.x / 1000., at.y / 1000., o.town[3]]; o.yaw = rad_to_deg(t.a) + o.get("yaw", 0.)
	if o.has("wonder"): # [kind, which of them, how far off, how high]: yaw nought is face to face
		var L := Finds.all.filter(func(q): return q[0] == o.wonder[0]); var q: Array = L[int(o.wonder[1]) % L.size()]; o = o.duplicate(); var y1: float = q[4] + deg_to_rad(o.get("yaw", 0.)); o.wide = [(q[2] + sin(y1) * float(o.wonder[2])) / 1000., (q[3] + cos(y1) * float(o.wonder[2])) / 1000., float(o.wonder[3])]; o.yaw = rad_to_deg(y1)
	if o.has("herd"): # [kind, a zone, which herd of that kind near its middle, how far off, how high]
		var Z: Dictionary = world.land.zones.filter(func(q): return q.name == o.herd[1])[0]; var giant: bool = o.herd[0] == "hillwalker"; var S: float = 6144. if giant else Beasts.CELL; var c0 := Vector2i(floori(Z.at[0] / S), floori(Z.at[1] / S)); var left := int(o.herd[2]); var hit := Vector2(INF, 0)
		for ring in 40:
			for i in range(-ring, ring + 1): for j in range(-ring, ring + 1):
				if maxi(absi(i), absi(j)) != ring or hit.x < INF: continue
				var c := c0 + Vector2i(i, j)
				if giant:
					if Wilds.hs(c.x, c.y, 77) % 10 <= 5: left -= 1; if left < 0: var s := beasts.stride(c, 0); hit = Vector2(s[0], s[1])
				else:
					var h := Wilds.hs(c.x, c.y, 41); var x := (c.x + .2 + .6 * float(h >> 8 & 255) / 255.) * S; var z := (c.y + .2 + .6 * float(h >> 16 & 255) / 255.) * S
					if h % 100 < 38 and beasts._kind(world.land.wilds.zone_of(x, z), h >> 5) == o.herd[0]: left -= 1; if left < 0: hit = Vector2(x, z)
			if hit.x < INF: break
		var y0 := deg_to_rad(o.get("yaw", 0.)); o = o.duplicate(); o.wide = [(hit.x + sin(y0) * float(o.herd[3])) / 1000., (hit.y + cos(y0) * float(o.herd[3])) / 1000., float(o.herd[4])]; o.rel = true
		if not giant: # look for where they really are
			var g1: Vector2 = world.land.want(hit.x, hit.y); world.land.shift(g1); world.land.update(0., Vector3(hit.x - g1.x, 0, hit.y - g1.y), true); for i in 12: beasts._find(hit.x, hit.y)
			var H := beasts.herds.values().filter(func(q): return q != null and q.kind == o.herd[0]); H.sort_custom(func(a, b): return Vector2(a.x, a.z).distance_to(hit) < Vector2(b.x, b.z).distance_to(hit))
			if H.size(): var a0: Dictionary = H[0].all[0]; o.wide = [(a0.x + sin(y0) * float(o.herd[3])) / 1000., (a0.z + cos(y0) * float(o.herd[3])) / 1000., float(o.herd[4])]
	if o.has("ship"): # ["sea" ring, "air" line or "moor"ed, which, how far off, how high above it, metres back along its way]: yaw nought looks at its side
		var q: Array = [ships.sea.values()[int(o.ship[1])][0], null] if o.ship[0] == "sea" else ([2, ships.air[int(o.ship[1])], 0] if o.ship[0] == "air" else [3, ships.moor[int(o.ship[1])]])
		if o.ship[0] == "sea": q = [int(q[0][3]), q[0]]
		var s := ships.at(q); if s.size(): o = o.duplicate(); var y0 := deg_to_rad(o.get("yaw", 0.)); var sd := Vector2(s[4], -s[3]).rotated(-y0) * float(o.ship[2]); o.wide = [(s[0] + sd.x) / 1000., (s[2] + sd.y) / 1000., s[1] + float(o.ship[3])]; o.rel = false; o.yaw = rad_to_deg(atan2(sd.x, sd.y))
	if o.has("spot"): # [a thing by the road, start looking at this piece, how far off, how high]: yaw nought looks at its front
		for i in range(int(o.spot[1]), world.land.ways.piece.size() / 2):
			var S := world.land.ways.spots(i).filter(func(q): return q[0] == o.spot[0]); if S.is_empty(): continue
			var q: Array = S[0]; o = o.duplicate(); var yq: float = q[3] + deg_to_rad(o.get("yaw", 0.)); o.wide = [(q[1] + sin(yq) * o.spot[2]) / 1000., (q[2] + cos(yq) * o.spot[2]) / 1000., q[4] + o.spot[3]]; o.rel = false; o.yaw = rad_to_deg(yq); print("prof %s by piece %d" % [q[0], i]); break
	if o.has("road"): # [which point of ways.bin, metres along from it, to the side, above the road]: yaw nought looks along the road
		var P := world.land.ways.pts; var k := int(o.road[0]) * 4; o = o.duplicate(); var al := Vector2(P[k + 4] - P[k], P[k + 6] - P[k + 2]).normalized(); var at: Vector2 = Vector2(P[k], P[k + 2]) + al * o.road[1] + Vector2(-al.y, al.x) * o.road[2]; o.wide = [at.x / 1000., at.y / 1000., P[k + 1] + o.road[3]]; o.rel = false; o.yaw = rad_to_deg(atan2(-al.x, -al.y)) + o.get("yaw", 0.)
	if o.has("drake"): drakes.show_ = o.drake; o = o.duplicate(); o.wide = [132.45, .4, 330.]; o.rel = false # [m away, degrees round, m above or below]: the two in the sky, always in the middle
	else: drakes.show_ = []
	if o.has("six"): # [which of the six places, x, y, z in its own measure]: yaw nought looks in at its entrance
		var Q_: Dictionary = {}; for q_ in Quarters.load_(): if q_.id == o.six[0]: Q_ = q_
		o = o.duplicate(); var qv := Vector3(o.six[1], o.six[2], o.six[3]).rotated(Vector3.UP, Q_.yaw); o.wide = [(Q_.x + qv.x) / 1000., (Q_.z + qv.z) / 1000., Q_.y + Q_.up + qv.y]; o.rel = false; o.yaw = rad_to_deg(Q_.yaw) + o.get("yaw", 0.)
	if o.has("vista"): # [which kind, which of them, metres off, metres up]: a shape of the land, looked at from the side of its way up
		var va: Array = []; var vn := 0; for q_: Array in Vistas.load_(): if Vistas.KEY[int(q_[0])] == o.vista[0]: vn += 1; if vn == int(o.vista[1]) + 1: va = q_
		var vy: float = va[4] + deg_to_rad(o.get("yaw", 0.)); o = o.duplicate(); o.wide = [(va[1] + sin(vy) * o.vista[2]) / 1000., (va[2] + cos(vy) * o.vista[2]) / 1000., va[3] + o.vista[3]]; o.rel = false; o.yaw = rad_to_deg(vy)
	if o.has("hold"): # [x, y, z] in the measure of the great fortress; yaw nought looks along its length, from the causeway to the tower
		var H := Hold.load_(); o = o.duplicate(); var hv := Vector3(o.hold[0], o.hold[1], o.hold[2]).rotated(Vector3.UP, H.yaw); o.wide = [(H.x + hv.x) / 1000., (H.z + hv.z) / 1000., H.y + hv.y]; o.rel = false; o.yaw = rad_to_deg(H.yaw) + o.get("yaw", 0.)
	if o.has("wide"): # [km east, km south, metres up]: somewhere in the wide world
		var tx: float = o.wide[0] * 1000.; var tz: float = o.wide[1] * 1000.; var g: Vector2 = world.land.want(tx, tz); world.land.shift(g); o = o.duplicate(); o.pos = [tx - g.x, o.wide[2], tz - g.y]
	else: world.land.shift(Vector2.ZERO)
	world.land.update(0., Vector3(o.pos[0], 0, o.pos[2]), true)
	if o.has("crag"): # [zone, which of its great stones, metres off, metres up]
		var zf: Dictionary = world.land.zones[int(o.crag[0])]; var W_ := world.land.wilds; o = o.duplicate(); o.pos = [0, 0, 0]; world.land.shift(world.land.want(zf.at[0], zf.at[1])); var lf := world.land.org; world.land.update(0., Vector3(zf.at[0] - lf.x, 0, zf.at[1] - lf.y), true)
		var c0 := Vector2i(floori(zf.at[0] / 128.), floori(zf.at[1] / 128.)); var seen_ := 0
		for r in 14:
			for j in range(-r, r + 1): for i in range(-r, r + 1):
				if maxi(absi(i), absi(j)) != r or seen_ < 0: continue
				var c := c0 + Vector2i(i, j); if Wilds.hs(c.x, c.y, 57) % 11: continue
				world.land.update(0., Vector3(c.x * 128. + 64. - lf.x, 0, c.y * 128. + 64. - lf.y), true); var q := W_.crag(c, world.land.got, W_.zone_of(c.x * 128. + 64., c.y * 128. + 64.), world.land.ways.within(c.x * 128. + 64., c.y * 128. + 64., 100.))
				if q.is_empty(): continue
				if seen_ < int(o.crag[1]): seen_ += 1; continue
				seen_ = -1; var yf := deg_to_rad(o.get("yaw", 0.)); var px: float = c.x * 128. + q[1] - lf.x + sin(yf) * o.crag[2]; var pz: float = c.y * 128. + q[3] - lf.y + cos(yf) * o.crag[2]; world.land.update(0., Vector3(px, 0, pz), true); o.pos = [px, o.crag[3], pz]
	if o.has("find"): # [zone, which of the places near its middle, how far off, how high]
		var zf: Dictionary = world.land.zones[int(o.find[0])]; o = o.duplicate(); o.pos = [0, 0, 0]; world.land.shift(world.land.want(zf.at[0], zf.at[1])); var lf := world.land.org; world.land.update(0., Vector3(zf.at[0] - lf.x, 0, zf.at[1] - lf.y), true); var S: Array = world.land.wilds.sites.values().filter(func(q): return q.size() > 0); print("prof places: ", S.map(func(q): return q[5]))
		if S.size(): var q: Vector2 = S[int(o.find[1]) % S.size()][4]; var yf := deg_to_rad(o.get("yaw", 0.)); o.pos = [q.x - lf.x + sin(yf) * o.find[2], o.find[3], q.y - lf.y + cos(yf) * o.find[2]]; world.land.update(0., Vector3(o.pos[0], 0, o.pos[2]), true)
	if fray == null and (o.has("camp") or o.has("keeper") or o.has("old")): fray = Fray.new(); add_child(fray); fray.setup(self)
	if fray and fray.keeper: fray.keeper.queue_free(); fray.keeper = null
	if fray: fray.bot = 0.; fray.hard = o.has("camp"); fray.look = 0.; for k in fray.camps.keys(): if not fray.camps[k].has("pit"): fray.strike_camp(k)
	if o.has("old"): # [which of the lamps on the first islands, how far off the hero stands, blade, autopilot]
		o = o.duplicate(); fray.hard = false; var OL: Array = Fray.OLD[int(o.old[0])]; world.focus = Vector3(OL[0].x, 0, OL[0].y)
		if int(o.old[0]) > 11: world.land.shift(world.land.want(OL[0].x, OL[0].y)); world.land.update(0., Vector3(OL[0].x - world.land.org.x, 0, OL[0].y - world.land.org.y), true); world.focus -= Vector3(world.land.org.x, 0, world.land.org.y)
		var og: Vector2 = world.land.org if world.land else Vector2.ZERO; fray.pitch(Fray.old(int(o.old[0])), OL[0], OL[1], OL); var yc := deg_to_rad(o.get("yaw", 0.)); var q: Vector2 = OL[0] - og + Vector2(sin(yc), cos(yc)) * float(o.old[1]); var y := world.height(q.x, q.y); o.hero = [q.x, y + .2, q.y, 1]; o.n = o.get("n", 60); var bk: float = o.get("back", 5.); o.pos = [q.x + sin(yc) * bk + cos(yc) * bk * .3, y + float(o.get("up", 1.8)), q.y + cos(yc) * bk - sin(yc) * bk * .3]; o.rel = false; fray.draw_arm.call_deferred(int(o.old[2])); fray.show_ = 1.; fray.hp = 100.; fray.bot = float(o.old[3])
	if o.has("camp"): # [zone, how far off the hero stands, blade, fights for itself, lit]: at the first of its places where the Unlit stand
		var zc: Dictionary = world.land.zones[int(o.camp[0])]; o = o.duplicate(); var kc := Vector2i(floori(zc.at[0] / Wilds.CS), floori(zc.at[1] / Wilds.CS)); var got := {}
		for i in 60:
			var kk := kc + Vector2i((Vector2.from_angle(i * 2.39996) * sqrt(float(i))).round()); if not fray.stands(kk): continue
			var cx := (kk.x + .5) * Wilds.CS; var cz := (kk.y + .5) * Wilds.CS; world.land.shift(world.land.want(cx, cz)); world.land.update(0., Vector3(cx - world.land.org.x, 0, cz - world.land.org.y), true); var s: Array = world.land.wilds.sites.get(kk, [])
			if s.size() and world.land.zone_at(s[4].x - world.land.org.x, s[4].y - world.land.org.y) == int(o.camp[0]): fray.lit.erase(kk); if o.camp.size() > 4: fray.lit[kk] = true
			if s.size() and world.land.zone_at(s[4].x - world.land.org.x, s[4].y - world.land.org.y) == int(o.camp[0]): fray.pitch(kk, s[4], zc.name); got = fray.camps[kk]; break
		if got.size():
			var yc := deg_to_rad(o.get("yaw", 0.)); var q: Vector2 = got.mid + Vector2(sin(yc), cos(yc)) * float(o.camp[1]); var y := fray.ground(q, 0, 0); o.hero = [q.x - world.land.org.x, y + .2, q.y - world.land.org.y, 1]; o.n = o.get("n", 90); o.pos = o.hero.duplicate(); o.pos[1] = y + float(o.get("up", 1.8)); var bk: float = o.get("back", 5.); o.pos[0] += sin(yc) * bk + cos(yc) * bk * .3; o.pos[2] += cos(yc) * bk - sin(yc) * bk * .3; o.rel = false
			fray.draw_arm.call_deferred(int(o.camp[2]) if o.camp.size() > 2 else -1); fray.show_ = 1.; fray.hp = 100.; fray.bot = float(o.camp[3]) if o.camp.size() > 3 else 0.
	if o.has("keeper"): # [road point, how far in front of him, to the side, up; what he does; how far through it]: the lamplighter
		var P := world.land.ways.pts; var k := int(o.keeper[0]) * 4; world.land.shift(world.land.want(P[k], P[k + 2])); var lo := world.land.org; var c := Vector3(P[k] - lo.x, 0, P[k + 2] - lo.y); world.land.update(0., c, true); fray.walk(c, 0.); fray.hard = false
		if fray.keeper: var q := fray.keeper; q._along(.1); q._along(.1); q.told = true; q.yaw = atan2(P[k + 4] - P[k], P[k + 6] - P[k + 2]); o = o.duplicate(); var e := c + Basis(Vector3.UP, q.yaw) * Vector3(o.keeper[2], 0, o.keeper[1]); e.y = world.height(e.x, e.z) + float(o.keeper[3]); o.pos = [e.x, e.y, e.z]; o.rel = false; o.yaw = rad_to_deg(atan2(e.x - c.x, e.z - c.z)); o.n = o.get("n", 60); if o.keeper.size() > 4: q.mv = o.keeper[4]; q.state = o.keeper[5]; q.t = 0.; q.seen = 99.
	if o.has("grove"): # [which zone, how far back, how high]: at the edge of the nearest thick wood to its heart
		var z: Array = world.land.zones[int(o.grove[0])].at; var wl: Wilds = world.land.wilds; var c := Vector2(z[0], z[1]); var hit := c
		for i in 4000:
			var q := c + Vector2.from_angle(i * 2.39996) * sqrt(float(i)) * 130.; if wl.zone_of(q.x, q.y) != int(o.grove[0]) or world.land.broad(q.x, q.y)[0] < 6.: continue
			var thick := 0.; for k in 9: thick += wl.wooded(q.x + (k % 3 - 1) * 45., q.y + (k / 3 - 1) * 45.).x / 9.
			if thick > float(o.grove[3] if o.grove.size() > 3 else .30): hit = q; break
		o = o.duplicate(); world.land.shift(world.land.want(hit.x, hit.y)); var by := Vector2(-sin(deg_to_rad(float(o.yaw))), -cos(deg_to_rad(float(o.yaw)))) * float(o.grove[1]); var lp := hit - world.land.org - by; o.pos = [lp.x, float(o.grove[2]), lp.y]; o.erase("rel"); world.land.update(0., Vector3(lp.x, 0, lp.y), true)
	if o.has("zone"): # [which, how far off, how high]: looking at the landmark of a zone
		var st: Vector2 = world.land.wilds.seats[int(o.zone[0])]; o = o.duplicate(); o.pos = [0, 0, 0]; world.land.shift(world.land.want(st.x, st.y)); var lo := world.land.org; var yw := deg_to_rad(o.get("yaw", 0.)); o.pos = [st.x - lo.x + sin(yw) * o.zone[1], o.zone[2], st.y - lo.y + cos(yw) * o.zone[1]]; world.land.update(0., Vector3(o.pos[0], 0, o.pos[2]), true)
	if o.has("car"): # [which kind: tram, courier or sweeper; metres in front of it, metres to its side, up]
		var n: Node3D = cars.filter(func(c): return c[6] > 5.)[1][0] if o.car[0] == "tram" else sweeps[1][0]; _drive(.1, Vector3.ZERO); _sweep(.1, n.position); var q := n.position + n.global_basis * Vector3(o.car[2], o.car[3], o.car[1]); o = o.duplicate(); o.pos = [q.x, q.y, q.z]; o.rel = false; o.yaw = rad_to_deg(n.rotation.y + atan2(float(o.car[2]), float(o.car[1]))); pl.set_meta("car", true)
	var p: Array = o.pos; pl.set_process((o.has("camp") or o.has("old")) and fray.bot > 0.); pl.cam_free = true; var v := Vector3(p[0], p[1], p[2]); if o.get("rel", true): v.y += maxf(world.height(v.x, v.z), 0.)
	env.auto_weather = false; env.weather = o.get("w", "Clear"); env.hour = o.get("h", 17.); env.speed = 0; pl.cam.global_position = v; pl.cam.rotation = Vector3(deg_to_rad(o.get("pitch", 0.)), deg_to_rad(o.get("yaw", 0.)), 0); pl.cam.fov = o.get("fov", 58.)
	if o.has("glows"): # so many lamps lit, somewhere in the country round about
		if book == null: book = Book.new(); add_child(book); book.setup(self)
		var g0: Vector2 = world.land.org; var c0 := pl.cam.global_position; book.show_ = []
		for i in int(o.glows): var e := Vector2.from_angle(i * 2.4) * (400. + 15000. * pow(float(i) / float(o.glows), 1.4)); var gy: float = world.height(c0.x + e.x, c0.z + e.y); book.show_.append([c0.x + e.x + g0.x, c0.z + e.y + g0.y, maxf(gy, 0.)])
	if pets.has_meta("pose"): pets.remove_meta("pose"); Pets.with = ""
	if o.has("pet"): pets.set_meta("pose", true); Pets.with = o.pet; pets.made = "-"; pets.side = o.get("side", 1.)
	if o.has("wear"): # [head, back, shoulders]
		if wear == null: wear = Wear.new(); add_child(wear); wear.setup(self)
		Wear.on = Wear.BARE.duplicate(); for q: String in o.wear: Wear.on[q[0]] = q
		wear.dress()
	Stable.on = {horse = o.get("mt", ""), griffin = o.get("mt", "")}
	if o.has("steed"): Letters.friends[o.steed] = People.pack(Beasts.COAT[o.steed][0]); Letters.steed = o.steed; pl.steed = o.steed
	elif o.has("mount"): Letters.steed = ""; pl.steed = ""
	if o.has("hero"): var h: Array = o.hero; pl.set_mount(""); pl.set_mount(o.get("mount", "")); pl.on_g = not o.get("fly", false); var y: float = h[1] if h.size() > 3 else world.height(h[0], h[2]) + h[1]; pl.global_position = Vector3(h[0], y, h[2]); pl.body.rotation = Vector3(0, deg_to_rad(o.get("face", 0.)), 0)
	else: pl.global_position = v + Vector3(0, -400, 0)
	if o.has("all"): for q in UI.LAND: if not ui.found.has(q[0]): ui.found[q[0]] = true; ui._ink(q[0])
	ui.visible = o.get("ui", false); if o.get("ui", false): ui.open(""); ui.region.text = o.get("title", ""); ui.sub.text = UI.SUBT.get(ui.region.text, ""); ui.region.modulate.a = 1; ui.sub.modulate.a = 1; ui.seen = env.region_at(v)
	if o.has("xp"): Skills.xp = o.xp # for pictures
	if o.has("trade"): # [who, what is in the satchel, coins, the dye]
		if trade == null: trade = Trade.new(); add_child(trade); trade.setup(self)
		for k in o.trade[1]: Trade.bag[k] = int(o.trade[1][k])
		Trade.coin = int(o.trade[2]); if o.trade.size() > 3: Trade.dye = o.trade[3]; trade.wear()
		if o.trade[0] != "": ui.open(""); trade.open(o.trade[0], [Talk.WHO[o.trade[0]], Talk.KIND.get(o.trade[0], Talk.OF.down)[0]])
	if errand: errand._glad(false); errand.mark.visible = false
	if o.has("errand"): # [which country, is it done]: its keeper, and the lanterns if so
		if home == null: home = Home.new(); add_child(home); caves = Caves.new(); add_child(caves); caves.setup(self); _spring(); home.setup(self); errand = Errand.new(); add_child(errand); errand.setup(self); if loose == null: loose = Loose.new(); add_child(loose); loose.setup(self); greats = Greats.new(); add_child(greats); greats.setup(self); realms = Realms.new(); add_child(realms); realms.setup(self); tales_ = Tales.new(); add_child(tales_); tales_.setup(self); hold = Hold.new(); add_child(hold); hold.setup(self); quarters = Quarters.new(); add_child(quarters); quarters.setup(self); vistas = Vistas.new(); add_child(vistas); vistas.setup(self); gates = Gates.new(); add_child(gates); gates.setup(self); corners = Corners.new(); add_child(corners); corners.setup(self); nooks = Corners.new(); nooks.isle = true; add_child(nooks); nooks.setup(self); drakes = Drakes.new(); add_child(drakes); drakes.setup(self)
		errand.pose(int(o.errand[0]), o.errand.size() > 1 and o.errand[1])
	if o.has("lit") and o.lit is Array: for q_ in o.lit: Fray.lit[Vector2i(int(q_[0]), int(q_[1]))] = [q_[0] * 1000., q_[1] * 1000., 100.] # lamps that burn, in kilometres
	if o.has("done"): for e_ in o.done: Errand.got[int(e_)] = [Errand.END, 0]
	if o.has("gifts"): for g in o.gifts: Letters.gifts[g] = true
	if o.get("panel", "") == "result": ui.result(FileAccess.get_file_as_string("user://benchmark.txt"))
	elif o.has("panel"): ui.open(o.panel)
	if o.has("mapz"): ui.atlas.follow = false; ui.atlas._zoom(float(o.mapz), ui.atlas.clip.size * .5)
	if o.has("bolt"): _struck(Vector3(o.bolt[0], world.height(o.bolt[0], o.bolt[1]), o.bolt[1]))
	world.focus = v; world.stream(true); world.last_cell = Vector2i(99999, 9); env.snap(pl.cam, v)
	for i in 12: world.update(v, .3)
	for q in get_tree().get_nodes_in_group("row"): q.queue_free()
	if o.has("row"): # [how far off, how far apart, kinds...]: creatures stood in a line to be looked at
		if fray == null: fray = Fray.new(); add_child(fray); fray.setup(self)
		var side_ := pl.cam.global_basis.x * Vector3(1, 0, 1); var fw := -pl.cam.global_basis.z * Vector3(1, 0, 1); var nr: int = o.row.size() - 2
		for i in nr:
			var e := Foe.new(); add_child(e); e.add_to_group("row"); var q: Vector3 = v + fw.normalized() * float(o.row[0]) + side_.normalized() * (i - (nr - 1) * .5) * float(o.row[1]); q.y = world.height(q.x, q.z); e.setup(fray, o.row[i + 2], q, i + 3, 1.); e.position = q + Vector3.UP * e.hover() * .7; e.yaw = atan2(v.x - q.x, v.z - q.z) + .45 * (-1 if i % 2 else 1); e.rotation.y = e.yaw; e.pose(.1, v); e.set_process(false)
	if o.has("stand"): # [how far off, how far apart, models...]: the same for anything that has a model
		var side_ := pl.cam.global_basis.x * Vector3(1, 0, 1); var fw := -pl.cam.global_basis.z * Vector3(1, 0, 1); var nr: int = o.stand.size() - 2
		for i in nr:
			var e: Dictionary = world.load_asset(o.stand[i + 2]); var q: Vector3 = v + fw.normalized() * float(o.stand[0]) + side_.normalized() * (i - (nr - 1) * .5) * float(o.stand[1]); q.y = world.height(q.x, q.z)
			for m in [e.get("mesh"), e.get("det")]:
				if m: var mi := MeshInstance3D.new(); mi.mesh = m; add_child(mi); mi.add_to_group("row"); mi.position = q; mi.rotation.y = i * 1.3
	if o.has("small"): small.now = 100.; small.bare = false; small.show_(o.small[0], v, o.small[1]) # [who, startled how long ago (-1 = not)]
	if o.has("hero"):
		var S := {speed = o.get("spd", 0.), vel = Vector3(0, 0, -o.get("spd", 0.)), vy = 0., ground = not o.get("fly", false), mount = pl.mount, glide = o.get("glide", false), swim = false, turn = 0., tool = o.get("tool", ""), tp = o.get("tp", 0.), bob = 0., lean = .3}
		if o.has("eq"): ga.kind = o.eq; ga.variant[o.eq] = o.get("var", 0); ga._show_tool()
		if o.has("arm"): var sl: int = Armoury.ALL[o.arm][2]; Armoury.pick[sl] = o.arm; fray.draw_arm(sl)
		for i in 50:
			if pl.mount == "horse" and pl.steed != "": pl._friend(.03, S.speed, S, beasts)
			elif pl.mount == "horse": pl.horse.horse(.03, S); pl._seat(pl.horse, .03, S)
			elif pl.mount == "griffin": pl.grif.griffin(.03, S); pl._seat(pl.grif, .03, S)
			else: pl.hero.position = Vector3.ZERO
		for i in 50: pl.hero.hero(.03, S)

func _aboard(q: Array) -> void: # [how far forward of its middle, camera right, up, behind]: standing on the big whale
	if q.size() > 4: # on the shoulders of the Sleepwalker instead: [.., where in the garden x, z]
		var gt := motion.walker.tf; var g0 := gt * Vector3(q[4], 121, q[5]); g0.y = motion.deck(g0)[1]; pl.global_position = g0; pl.body.rotation = Vector3(0, gt.basis.get_euler().y + float(q[0]), 0); pl.body.visible = true; pl.cam.global_position = g0 + pl.body.global_basis * Vector3(q[1], q[2], q[3]); pl.cam.look_at(g0 + pl.body.global_basis * Vector3(0, 1.4, -14.)); return
	var rt: Transform3D = motion.whales[0][0].transform; var st_ := rt * Vector3(0, 16., -float(q[0])); var dq := motion.deck(st_, 60.); st_.y = dq[1]; pl.global_position = st_; pl.body.rotation = Vector3(0, rt.basis.get_euler().y, 0); pl.body.visible = true
	pl.cam.global_position = st_ + rt.basis.orthonormalized() * Vector3(q[1], q[2], q[3]); pl.cam.look_at(st_ + rt.basis.orthonormalized() * Vector3(0, 1.2, -14.));

func _shots(path: String) -> void:
	shot_mode = true; env.env.sky.process_mode = Sky.PROCESS_MODE_QUALITY; var js: Array = JSON.parse_string(FileAccess.get_file_as_string(path)); ui.visible = false
	var off_ := PackedStringArray()
	for o in js:
		for k in off_: tour._fx(k, true)
		off_ = str(o.off).split("+") if o.has("off") else PackedStringArray()
		if o.has("q"): env.set_quality(int(o.q))
		if o.has("up"): var vu := get_viewport(); vu.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR2 if float(o.up) > 0. else Viewport.SCALING_3D_MODE_FSR; vu.scaling_3d_scale = absf(float(o.up)); if float(o.up) > 0.: vu.msaa_3d = Viewport.MSAA_DISABLED; vu.screen_space_aa = Viewport.SCREEN_SPACE_AA_DISABLED # temporal upscaling, for trying out
		if o.has("vrs"): env.rates(float(o.vrs), float(o.get("deep", .3)))
		for k in off_: tour._fx(k, false)
		if o.has("sd"): env.sun.directional_shadow_max_distance = o.sd; env.moonl.directional_shadow_max_distance = o.sd
		for q in get_tree().get_nodes_in_group("shown"): q.queue_free()
		for w_ in o.get("show", []):
			var w: Array = w_.duplicate()
			if o.has("wide"): w[1] += pl.cam.global_position.x; w[3] += pl.cam.global_position.z - 33.
			var mi := MeshInstance3D.new(); mi.mesh = world.load_asset(w[0]).mesh; world.add_child(mi); mi.add_to_group("shown"); mi.position = Vector3(w[1], w[2] if w[2] > -99. else world.height(w[1], w[3]) + w[2] + 1000., w[3]); mi.rotation.y = w[4]; mi.scale = Vector3.ONE * (w[5] if w.size() > 5 else 1.) # asset turntable
		if o.has("lod"): get_viewport().mesh_lod_threshold = o.lod
		if o.has("tour"): # a still from the film
			var c: Dictionary = tour.data.filter(func(x): return x.id == o.tour)[0]; tour.begin(false); tour.visible = false; tour.enter(c); tour.pose(c, c.secs * o.at); beasts.clock = 300. + c.secs * o.at; env.hour = c.hour + c.drift * c.secs * o.at; env.snap(pl.cam, pl.cam.global_position)
			for i in 4: world.update(pl.cam.global_position, .3)
		else: place(o)
		var tt := Time.get_ticks_msec(); for i in int(o.get("n", 4)): await get_tree().process_frame; print("   frame ", Time.get_ticks_msec() - tt); tt = Time.get_ticks_msec()
		if o.has("costs"): # switch one part off at a time, going back to the full picture in between so that a drifting clock cannot pass for a saving
			DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); env.lock = true; await tour._gpu(60); var row := ""
			for k in (["grass", "sun", "ssao", "volumetric_fog", "glow", "msaa", "smaa", "sky", "lamps", "terrain", "water", "adjust", "half"] if o.costs is not String else o.costs.split(",")):
				var a: float = await tour._gpu(24); tour._fx(k, false); var b: float = await tour._gpu(30); tour._fx(k, true); var c: float = await tour._gpu(24); row += "  %s %.2f" % [k, (a + c) * .5 - b]
			env.lock = false; print("cost %s parts:%s" % [o.out.get_file(), row])
		if o.has("cpu"): # where the processor's part of a frame goes
			DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); shot_mode = false; var rid := get_viewport().get_viewport_rid(); RenderingServer.viewport_set_measure_render_time(rid, true)
			for i in 60: await get_tree().process_frame
			world.clocks = {}; var N := 240; var t1 := Time.get_ticks_usec(); var sum := [0., 0., 0., 0., 0.]
			for i in N:
				await get_tree().process_frame; sum[0] += Performance.get_monitor(Performance.TIME_PROCESS) * 1000.; sum[1] += Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.; sum[2] += RenderingServer.viewport_get_measured_render_time_cpu(rid); sum[3] += RenderingServer.get_frame_setup_time_cpu(); sum[4] += RenderingServer.viewport_get_measured_render_time_gpu(rid)
			var T := (Time.get_ticks_usec() - t1) / 1000. / N; var ks: Array = world.clocks.keys(); var C: Dictionary = world.clocks; world.clocks = null; ks.sort_custom(func(a, b): return C[a] > C[b]); var row := ""
			for k in ks: if C[k] / 1000. / N > .008: row += "  %s %.2f" % [k, C[k] / 1000. / N]
			shot_mode = true; print("cost %s frame %.2f ms: scripts and scene %.2f, physics %.2f, drawing it up %.2f + %.2f, card %.2f, nodes %d, draws %d |%s" % [o.out.get_file(), T, sum[0] / N, sum[1] / N, sum[2] / N, sum[3] / N, sum[4] / N, Performance.get_monitor(Performance.OBJECT_NODE_COUNT), Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), row])
		if o.has("tris"): # thousands of triangles each kind of thing puts in the view and in the shadow maps, largest first
			var by := {}; env.lock = true; for gi in world.live: by.get_or_add(world.assets[int(world.groups[gi][0])].name, []).append_array(world.live[gi])
			for r in world.clip: for t in r: by.get_or_add("(terrain)", []).append(t.get_instance())
			var vr := get_viewport().get_viewport_rid(); var cnt := func(t: int) -> float: return RenderingServer.viewport_get_render_info(vr, t, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME) * .001
			for i in 90: await get_tree().process_frame
			var a0 := 0.; var b0 := 0.; var rows := []
			for k in by:
				for i in 2: await get_tree().process_frame
				await RenderingServer.frame_post_draw; a0 = cnt.call(0); b0 = cnt.call(1)
				for r in by[k]: RenderingServer.instance_set_visible(r, false)
				for i in 2: await get_tree().process_frame
				await RenderingServer.frame_post_draw; rows.append([a0 - cnt.call(0), b0 - cnt.call(1), k])
				for r in by[k]: RenderingServer.instance_set_visible(r, true)
			env.lock = false; rows.sort_custom(func(x, y): return x[0] + x[1] > y[0] + y[1]); var row := ""; for q in rows.slice(0, int(o.tris)): row += "  %s %d+%d" % [q[2], q[0], q[1]]
			print("cost %s triangles %d+%d:%s" % [o.out.get_file(), a0, b0, row])
		if o.has("nosh"): # which kinds of thing the sun pays for: shadows off for each named group in turn
			DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); env.lock = true; await tour._gpu(60); var row := ""
			for k in str(o.nosh).split(","):
				var hit := []; for gi in world.live: for pre in k.split("+"): if (world.assets[int(world.groups[gi][0])].name as String).begins_with(pre): hit.append_array(world.live[gi]); break
				var a: float = await tour._gpu(24); for r in hit: RenderingServer.instance_set_layer_mask(r, 2)
				var ml: int = env.sun.shadow_caster_mask; env.sun.shadow_caster_mask = 0xFFFFFFFD; env.moonl.shadow_caster_mask = 0xFFFFFFFD; var b: float = await tour._gpu(30)
				for r in hit: RenderingServer.instance_set_layer_mask(r, 1)
				env.sun.shadow_caster_mask = ml; env.moonl.shadow_caster_mask = ml; row += "  %s %.2f (%d)" % [k, a - b, hit.size()]
			env.lock = false; print("cost %s shadows:%s" % [o.out.get_file(), row])
		if o.has("fire"): # [how far out of the lake, where in a hammer stroke]
			fiends._cinder(0., pl.cam.global_position, pl.cam.global_position); fiends.fire_a = o.fire[0]; fiends.beat = o.fire[1]; fiends.fire.rotation.y = atan2(-(pl.cam.global_position.x + 4935.), -(pl.cam.global_position.z - 561.))
			for k in 60: fiends.fire.cinder(.1, {up = smoothstep(0., 1., float(o.fire[0])), beat = float(o.fire[1]), look = 0.})
		people.clock = o.get("clock", 43.); people.last = Vector3(INF, 0, 0); people.update(0., pl.cam.global_position); if o.has("folk"): people.parade(Vector3(o.folk[0], o.folk[1], o.folk[2]), int(o.folk[3]), int(o.folk[4]) if o.folk.size() > 4 else 0, int(o.folk[5]) if o.folk.size() > 5 else 99)
		motion.walker.ahead = o.get("walk", 0.); motion.walker.quiet = true; motion.clock = o.get("clock", 43.); motion.leapt = -1.; if o.has("devil"): motion.dance(Vector3(o.devil[0], 0, o.devil[1]), o.devil[2])
		motion.update(0., pl.cam.global_position); motion.hold = o.has("fel"); if motion.hold: seed(int(o.fel)); motion.strike(pl.cam.global_position, true)
		if o.has("say"): var sy := Talk.line(o.say, env.region_at(pl.global_position), pl.global_position, ui.LAND, {}, 0., 0.); ui.visible = true; ui.prompt.text = "E   Speak"; ui.speak(sy[0], sy[1])
		if o.has("puffs"): # one of each kind of small effect in a row, to judge their sizes by
			for i in 5: var at := pl.cam.global_position - pl.cam.global_basis.z * 7. + pl.cam.global_basis.x * (i * 2.4 - 4.8) - Vector3.UP; var q: Dictionary = [{n = 30, col = Color(2.4, 1.7, .8, .8), size = .13, glow = true, speed = 3.5, spread = 180., life = .8, grow = 1.4}, {n = 26, col = Color(.4, .9, 1.6), size = .15, speed = 6., life = .6, glow = true}, {n = 30, col = Color(.85, .95, 1, .8), size = .10, speed = 5., spread = 32., life = .8, kind = "hard"}, {n = 14, col = Color(.62, .56, .46, .4), size = .7, speed = 2.2, spread = 85., grav = Vector3(0, .3, 0), life = .7, grow = 1.6}, {n = 22, kind = "leaf", col = Color(.3, .5, .1), size = .18, speed = 4., spread = 75., life = 2.6, grow = .9}][i]; q.loop = true; Fx.burst(self, at, q)
		if o.has("ride"): _aboard(o.ride); world.focus = pl.global_position; world.stream(true); env.snap(pl.cam, pl.cam.global_position)
		if o.has("whale"): # [which, then where the camera is from it: right, up, ahead; then, if wanted, what it looks at]
			var wt: Transform3D = motion.whales[int(o.whale[0])][0].transform.orthonormalized(); pl.cam.global_position = wt * Vector3(o.whale[1], o.whale[2], -o.whale[3]); pl.cam.look_at(wt.origin if o.whale.size() < 7 else wt * Vector3(o.whale[4], o.whale[5], -o.whale[6])); world.focus = pl.cam.global_position; world.stream(true); env.snap(pl.cam, pl.cam.global_position)
		if o.has("play"): # [which machine, seconds it has been played by itself, how close the head is 0..1]
			arcade.posed = true; arcade.near = int(o.play[0]); var sp: Array = arcade.spots[arcade.near]; arcade.glass.transform = (sp[0] as Transform3D).translated_local(Vector3(0, 0, .0135)); arcade.glass.visible = true; arcade.view.render_target_update_mode = SubViewport.UPDATE_ALWAYS; seed(4); arcade.game.show_title(sp[1])
			if o.play[1] > 0.: arcade.game.bot = true; arcade.game.start(sp[1]); for i in int(o.play[1] * 40.): arcade.game.step(.025)
			pl.cam.global_transform = Transform3D(Basis(Vector3.UP, atan2(sp[0].basis.z.x, sp[0].basis.z.z)) * Basis(Vector3.RIGHT, -.10), sp[0].origin + sp[0].basis.z * 1.5 + Vector3(0, .1, 0)).interpolate_with(Transform3D(sp[0].basis, sp[0].origin + sp[0].basis.z * .47), o.play[2]); pl.cam.fov = 58.; world.focus = pl.cam.global_position; world.stream(true); env.snap(pl.cam, pl.cam.global_position); print("machines ", arcade.spots.size())
		if o.has("woken") or o.has("mend"): # how many notes are awake; seconds into the film of the ring closing, seen from where the film sees it unless "from" is false
			for i in 5: mending.woken[i] = i < int(o.get("woken", 5))
			mending.whole = false; mending._state()
			if o.has("mend"):
				for id in mending.debris(): world.set_hidden(id, true)
				if o.get("from", true): mending.sit(pl.cam, o.mend)
				mending.film(o.mend); world.focus = pl.cam.global_position; world.stream(true); env.snap(pl.cam, pl.cam.global_position)
			mending.update(0., pl.cam.global_position)
		if o.has("giant"): # where the camera is from the Sleepwalker, right, up and ahead of him, and how high on him it looks
			var gw := motion.walker; var gb := Basis(gw.dir(gw.s).cross(Vector3.UP), Vector3.UP, gw.dir(gw.s)); pl.cam.global_position = gw.at(gw.s) + gb * Vector3(o.giant[0], o.giant[1], o.giant[2]); pl.cam.look_at(gw.at(gw.s) + Vector3.UP * o.giant[3]); world.focus = pl.cam.global_position; world.stream(true); env.snap(pl.cam, pl.cam.global_position); motion.update(0., pl.cam.global_position); print("giant at ", gw.at(gw.s), " of ", gw.length)
		if o.has("lord"): fiends.lord_a = o.lord; fiends._lord(0., pl.cam.global_position, pl.cam.global_position)
		if o.get("fly") is Array: # [which drake, x, height above ground, z, face]
			for c in get_tree().get_nodes_in_group("cast"): c.free()
			for c in o.fly:
				var r := Rig.make("drake_%d" % c[0], world); add_child(r); r.add_to_group("cast"); r.scale = Vector3.ONE * 2.4; r.position = Vector3(c[1], world.height(c[1], c[3]) + c[2], c[3]); r.rotation = Vector3(0, deg_to_rad(c[4]), .25); r.flap = c[1]
				for k in 90: r.griffin(.03, {speed = 14., ground = false, vy = 1., turn = 0.})
		if o.has("cast"): # [kind, x, z, face, speed, attention]: stand creatures in front of the camera
			for c in get_tree().get_nodes_in_group("cast"): c.free()
			for c in o.cast:
				var r := Rig.make(c[0], world); add_child(r); r.add_to_group("cast"); r.position = Vector3(c[1], world.height(c[1], c[2]), c[2]); r.rotation.y = deg_to_rad(c[3])
				for k in 60: r.call(c[0], .03, {speed = c[4], a = c[5], look = 0.})
		if o.has("ms"): # what this view costs: the median is steady where an average is not
			DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); var g: Array[float] = []; for i in 40 + int(o.ms): await get_tree().process_frame; if i >= 40: g.append(RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid()))
			g.sort(); print("cost %s gpu=%.2f ms  p95=%.2f" % [o.out.get_file(), g[g.size() / 2], g[int(g.size() * .95)]])
		if o.has("clip"): # a run of numbered frames beside the picture, for tools/clip.py; pan is degrees turned over the clip
			var fr := int(o.clip); motion.hold = false; if o.has("clock"): motion.clock = o.clock; motion.leapt = -1.; people.clock = o.clock
			pl.cam_free = true
			for i in fr:
				await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg("%s.%04d.jpg" % [o.out, i], .92)
				if o.has("ride"): _aboard(o.ride)
				if o.has("mend"): var mt_: float = o.mend + motion.clock - float(o.clock); mending.sit(pl.cam, mt_); mending.film(mt_)
				pl.cam.rotation.y += deg_to_rad(float(o.get("pan", 0.)) / fr); if o.has("tour"): var ch: Dictionary = tour.data.filter(func(x): return x.id == o.tour)[0]; tour.pose(ch, ch.secs * o.at + motion.clock - float(o.clock))
		if o.has("vrs") and env.fine and float(o.vrs) > 0.: print("cost %s rates: %s" % [o.out.get_file(), env.fine.shares()])
		await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(o.out); if o.has("prof"): var vr := get_viewport().get_viewport_rid(); print("prof %s  view %d draws %.2fM   shadow %d draws %.2fM" % [o.out.get_file(), RenderingServer.viewport_get_render_info(vr, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME), RenderingServer.viewport_get_render_info(vr, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME) / 1e6, RenderingServer.viewport_get_render_info(vr, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME), RenderingServer.viewport_get_render_info(vr, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME) / 1e6])
		print("shot %s cpu=%.2f setup=%.2f world=%.2f tris=%.2fM draws=%d" % [o.out.get_file(), RenderingServer.viewport_get_measured_render_time_cpu(get_viewport().get_viewport_rid()), RenderingServer.get_frame_setup_time_cpu(), wtime, Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)])
	get_tree().quit()
