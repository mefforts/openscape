extends Node3D
var world := World.new()
var env := Env.new()
var pl := Player.new()
var ga := Gather.new()
var ui := UI.new()
var life := Life.new()
var ready_ := false
var reads: Array = []
var near_book := false
var flyers: Array = []
var train: MeshInstance3D
var koi: Array = []
var falls: Node3D
var ind_t := 0.
var shot_mode := false
var benching := false
var wtime := 0.

func _ready() -> void:
	var load_l := CanvasLayer.new(); var c := ColorRect.new(); c.color = Color(.03, .04, .07); c.set_anchors_preset(Control.PRESET_FULL_RECT); var l := Label.new(); l.text = "OPENSCAPE\n\nraising the land..."; l.set_anchors_preset(Control.PRESET_FULL_RECT); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; l.add_theme_font_size_override("font_size", 30); c.add_child(l); load_l.add_child(c); add_child(load_l)
	await get_tree().process_frame; await get_tree().process_frame
	var t0 := Time.get_ticks_msec(); RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	add_child(world); env.world = world; add_child(env); var cf := ConfigFile.new(); env.set_quality(cf.get_value("g", "q", 2) if cf.load("user://settings.cfg") == OK else 2)
	pl.world = world; pl.process_mode = Node.PROCESS_MODE_INHERIT; add_child(pl); pl.set_process(false); ga.world = world; ga.pl = pl; add_child(ga); ui.pl = pl; ui.env = env; ui.world = world; ui.ga = ga; add_child(ui); env.struck.connect(_struck); _life(); _reads(); life.env = env; add_child(life)
	print("  systems    %d ms" % (Time.get_ticks_msec() - t0)); pl.warp(Vector3(-190, world.height(-190, 150) + .1, 150), 1.05); print("  warp    %d ms" % (Time.get_ticks_msec() - t0)); env.snap(pl.cam, pl.global_position); pl.set_process(true); world.update(pl.global_position, 0.); ready_ = true; print("loaded in %d ms" % (Time.get_ticks_msec() - t0)); load_l.queue_free()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shots="): _shots(a.substr(8))
		if a == "--bench": bench()
		if a == "--selftest": SelfTest.new().run(self)
	if not shot_mode and not benching and DisplayServer.get_name() != "headless": ui.open("help")

func _reads() -> void:
	for gi in world.groups.size(): var g: Array = world.groups[gi]; for an in world.lib[world.assets[int(g[0])].name].anchors: if an[0] == "read": for k in int(g[2]): reads.append(world.xform(int(g[1]) + k) * an[1])

var cars: Array = []
func _cars() -> void: # traffic on the north-south avenues; drivers brake for the player
	var r := RandomNumberGenerator.new(); r.seed = 8
	for i in 34:
		var a: Dictionary = world.load_asset("car_" + "abcd"[r.randi() % 4]); var n := MeshInstance3D.new(); n.mesh = a.mesh; add_child(n); var dn := 1. if i % 2 else -1.
		var ln := 880. + 100. * float(r.randi_range(0, 6)); cars.append([n, ln + 2.6 * dn, dn, r.randf() * 900., r.randf_range(8., 13.), 0.]); n.rotation.y = PI if dn > 0. else 0.
func _drive(d: float, p: Vector3) -> void:
	for i in cars.size():
		var c: Array = cars[i]; var z: float = c[3]; var go: float = c[4]
		if absf(p.x - c[1]) < 2.4 and p.y < world.height(p.x, p.z) + 3.: var a: float = (p.z - (-120. + z if c[2] > 0. else 780. - z)) * c[2]; if a > 0. and a < 17.: go = 0. if a < 8. else go * (a - 8.) / 9.
		for o in cars:
			if o[1] == c[1] and o != c: var g: float = fposmod(o[3] - z, 900.); if g < 14.: go = minf(go, maxf(0., (g - 6.5) * 1.4))
		c[5] = lerpf(c[5], go, 1. - exp(-d * 3.)); c[3] = fposmod(z + c[5] * d, 900.); var n: Node3D = c[0]; n.position = Vector3(c[1], 6.02, -120. + c[3] if c[2] > 0. else 780. - c[3])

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
	falls = Node3D.new(); add_child(falls); var sh := Shader.new(); sh.code = "shader_type spatial;render_mode cull_disabled,depth_draw_never,diffuse_burley;global uniform sampler2D noise_tex:repeat_enable,filter_linear_mipmap;global uniform float night;void vertex(){float t=UV.y;VERTEX.z+=sin(UV.x*9.+TIME*3.)*.25*t;}void fragment(){float a=texture(noise_tex,vec2(UV.x*.9,UV.y*.55-TIME*.42)).r;float b=texture(noise_tex,vec2(UV.x*2.3+.4,UV.y*1.1-TIME*.75)).g;float f=smoothstep(.28,.72,a*.75+(1.-b)*.45);ALBEDO=mix(vec3(.22,.46,.50),vec3(.92,.97,1.),f);ALPHA=smoothstep(0.,.10,UV.x)*smoothstep(1.,.90,UV.x)*(.55+.45*f)*smoothstep(0.,.02,UV.y);ROUGHNESS=.35;EMISSION=ALBEDO*.10*(1.-night*.8);}"
	var smt := ShaderMaterial.new(); smt.shader = sh; var pts := []; var z := 500.; while z < 640. and world.height(-1180, z) > 30.: z += .5
	var top := world.height(-1180, z - 6.) + .6; var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var n := 22; var prof := [Vector2(z - 9., top), Vector2(z - 2., top - .1)]
	for i in n: var u := float(i + 1) / n; var y := top * (1. - u * u); prof.append(Vector2(maxf(z + 1. + u * 7., _cliff(y, z)), y))
	for i in prof.size() - 1:
		for q in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]: var p: Vector2 = prof[i + q[1]]; var w := 5.5 + 2.5 * float(i + q[1]) / n; st.set_uv(Vector2(q[0], float(i + q[1]) / n)); st.set_normal(Vector3(0, .3, 1).normalized()); st.add_vertex(Vector3(-1180 + (q[0] * 2 - 1) * w, p.y, p.x))
	var fm := MeshInstance3D.new(); fm.mesh = st.commit(); fm.material_override = smt; falls.add_child(fm); var fe: Vector2 = prof[-1]
	_herd(); _cars()
	Fx.burst(falls, Vector3(-1180, 1.5, fe.x + 1), {n = 110, col = Color(.9, .97, 1, .22), size = 9., speed = 5., spread = 70., grav = Vector3(0, -.4, 0), life = 4., loop = true, box = Vector3(7, 1, 2), grow = 1.6}).visibility_aabb = AABB(Vector3(-40, -10, -40), Vector3(80, 60, 80))

func _cliff(y: float, z0: float) -> float:
	var z := z0; while z < z0 + 40 and world.height(-1180, z) > y - .5: z += .5
	return z + .8

func _process(d: float) -> void:
	if not ready_: return
	var w0 := Time.get_ticks_usec(); var p := pl.global_position; world.focus = p if not pl.cam_free else pl.cam.global_position; ind_t -= d
	if ind_t < 0:
		ind_t = .15; var o := pl.cam.global_position; var h := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(o, o + Vector3.UP * 26., 1, [pl.get_rid()])); set_meta("ind", 1. if h else 0.)
	env.indoor = lerpf(env.indoor, get_meta("ind", 0.), 1. - exp(-d * 5.)) if not shot_mode else get_meta("ind", 0.)
	env.update(d, pl.cam, p); _graze(d, pl.cam.global_position); life.update(p if not pl.cam_free else pl.cam.global_position); world.update(pl.cam.global_position, d); ga.update(d); ui.update(d); near_book = false
	if ga.state == "" and pl.mount == "":
		for r in reads: if p.distance_squared_to(r - Vector3.UP * 1.2) < 1.9: near_book = true; ui.prompt.text = "E   Take a book from the shelf"; break
	var t := Time.get_ticks_msec() * .001; var city := p.distance_squared_to(Vector3(1180, 0, 330)) < 1500. * 1500.
	for c in cars: (c[0] as Node3D).visible = city
	if city:
		_drive(d, p)
		for f in flyers: var u := fposmod(f[3] + t * f[4], 1240.) - 620.; var y: float = f[2] + sin(t * .5 + f[3]) * .8; f[0].position = Vector3(1180 + f[1] + signf(f[4]) * 3., y, 330 + u) if f[5] else Vector3(1180 + u, y + 6., 330 + f[1] + signf(f[4]) * 3.); f[0].rotation.y = (0. if f[4] < 0 else PI) if f[5] else (PI / 2 if f[4] < 0 else -PI / 2)
		var s := fposmod(t * 24., 1600.); var e := int(s / 400.); var v := s - e * 400. - 200.; train.position = [Vector3(1180 + v, 20, 130), Vector3(1380, 20, 330 + v), Vector3(1180 - v, 20, 530), Vector3(980, 20, 330 - v)][e]; train.rotation.y = [0., -PI / 2, PI, PI / 2][e]
		for i in 3: var a: float = t * [.045, -.06, .07][i] + i * 2.1; var r: float = [118., 200., 290.][i]; koi[i].position = Vector3(1180 + cos(a) * r, [150., 96., 66.][i] + sin(t * .3 + i) * 7., 330 + sin(a) * r); koi[i].rotation.y = -a + (PI if i != 1 else 0.)
	for n in koi + [train]: n.visible = city
	wtime = (Time.get_ticks_usec() - w0) / 1000.

func _input(e: InputEvent) -> void:
	if ready_ and e is InputEventKey and e.pressed and not e.echo and e.physical_keycode == KEY_E and near_book and not pl.ui_open: ui.read(); get_viewport().set_input_as_handled()

func _struck(q: Vector3) -> void: # lightning burns the ground, sets it alight; rain turns the fire to steam
	var g := world.height(q.x, q.z)
	if g < .2: Fx.burst(self, Vector3(q.x, .2, q.z), {n = 50, col = Color(.85, .95, 1, .8), size = .5, speed = 14., spread = 30., life = 1.4}); return
	var d := Decal.new(); d.size = Vector3(9, 6, 9); var im := Image.create(128, 128, true, Image.FORMAT_RGBA8); var n := FastNoiseLite.new(); n.frequency = .06; n.seed = randi()
	for y in 128: for x in 128: var v := Vector2(x - 64, y - 64) / 64.; var a := atan2(v.y, v.x); var r := v.length() + n.get_noise_2d(cos(a) * 60, sin(a) * 60) * .55 + n.get_noise_2d(x * 2, y * 2) * .15; im.set_pixel(x, y, Color(.015, .012, .012, clampf((.72 - r) * 2.4, 0, .95)))
	im.generate_mipmaps(); d.texture_albedo = ImageTexture.create_from_image(im); add_child(d); d.global_position = Vector3(q.x, g, q.z); env.scorch.append(d); if env.scorch.size() > 14: env.scorch.pop_front().queue_free()
	Fx.burst(self, Vector3(q.x, g + .3, q.z), {n = 60, col = Color(4, 2.4, .9), size = .06, speed = 15., spread = 60., life = 1.3, glow = true}); Fx.flash(self, Vector3(q.x, g + 3, q.z), Color(.8, .85, 1), 20., 60., .35)
	var f := Fx.burst(self, Vector3(q.x, g + .3, q.z), {n = 40, col = Color(3.2, 1.3, .35, .8), col2 = Color(1.4, .25, .05, .5), size = .9, speed = 2.2, spread = 18., grav = Vector3(0, 1.8, 0), life = .9, glow = true, loop = true, box = Vector3(1.2, .1, 1.2), grow = .1}); var l := OmniLight3D.new(); l.light_color = Color(1, .5, .2); l.light_energy = 3.; l.omni_range = 11; f.add_child(l); l.position.y = 1.
	var s := Fx.burst(self, Vector3(q.x, g + 1., q.z), {n = 26, col = Color(.32, .32, .34, .35), size = 2.6, speed = 2.2, spread = 20., grav = Vector3(.6, 1.2, .3), life = 4., loop = true, grow = 2.4}); var tm := 7. if env.cur[2] > .3 else 22.; get_tree().create_timer(tm).timeout.connect(func(): f.emitting = false; l.queue_free()); get_tree().create_timer(tm + 6.).timeout.connect(func(): f.queue_free(); s.queue_free())

func place(o: Dictionary) -> void:
	var p: Array = o.pos; pl.set_process(false); pl.cam_free = true; var v := Vector3(p[0], p[1], p[2]); if o.get("rel", true): v.y += maxf(world.height(v.x, v.z), 0.)
	env.auto_weather = false; env.weather = o.get("w", "Clear"); env.hour = o.get("h", 17.); env.speed = 0; pl.cam.global_position = v; pl.cam.rotation = Vector3(deg_to_rad(o.get("pitch", 0.)), deg_to_rad(o.get("yaw", 0.)), 0); pl.cam.fov = o.get("fov", 58.)
	if o.has("hero"): var h: Array = o.hero; pl.set_mount(o.get("mount", "")); pl.on_g = not o.get("fly", false); var y: float = h[1] if h.size() > 3 else world.height(h[0], h[2]) + h[1]; pl.global_position = Vector3(h[0], y, h[2]); pl.body.rotation = Vector3(0, deg_to_rad(o.get("face", 0.)), 0)
	else: pl.global_position = v + Vector3(0, -400, 0)
	ui.visible = o.get("ui", false); if o.get("ui", false): ui.open(""); ui.region.text = o.get("title", ""); ui.sub.text = UI.SUBT.get(ui.region.text, ""); ui.region.modulate.a = 1; ui.sub.modulate.a = 1; ui.seen = env.region_at(v)
	if o.has("panel"): ui.open(o.panel)
	if o.has("bolt"): _struck(Vector3(o.bolt[0], world.height(o.bolt[0], o.bolt[1]), o.bolt[1]))
	world.focus = v; world.stream(true); world.last_cell = Vector2i(99999, 9); env.snap(pl.cam, v)
	for i in 12: world.update(v, .3)
	if o.has("hero"):
		var S := {speed = o.get("spd", 0.), vel = Vector3(0, 0, -o.get("spd", 0.)), vy = 0., ground = not o.get("fly", false), mount = pl.mount, glide = o.get("glide", false), swim = false, turn = 0., tool = o.get("tool", ""), tp = o.get("tp", 0.), bob = 0., lean = .3}
		if o.has("eq"): ga.kind = o.eq; ga.variant[o.eq] = o.get("var", 0); ga._show_tool()
		for i in 50:
			if pl.mount == "horse": pl.horse.horse(.03, S); pl._ride(pl.horse)
			elif pl.mount == "griffin": pl.grif.griffin(.03, S); pl._ride(pl.grif)
			else: pl.hero.position = Vector3.ZERO
		for i in 50: pl.hero.hero(.03, S)

func _shots(path: String) -> void:
	shot_mode = true; env.env.sky.process_mode = Sky.PROCESS_MODE_QUALITY; var js: Array = JSON.parse_string(FileAccess.get_file_as_string(path)); ui.visible = false
	for o in js:
		if o.has("q"): env.set_quality(int(o.q))
		for w in o.get("show", []): var mi := MeshInstance3D.new(); mi.mesh = world.load_asset(w[0]).mesh; add_child(mi); mi.position = Vector3(w[1], w[2] if w[2] > -99. else world.height(w[1], w[3]) + w[2] + 1000., w[3]); mi.rotation.y = w[4]; mi.scale = Vector3.ONE * (w[5] if w.size() > 5 else 1.) # asset turntable
		if o.has("lod"): get_viewport().mesh_lod_threshold = o.lod
		place(o); var tt := Time.get_ticks_msec(); for i in int(o.get("n", 4)): await get_tree().process_frame; print("   frame ", Time.get_ticks_msec() - tt); tt = Time.get_ticks_msec()
		await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(o.out); print("shot %s cpu=%.2f setup=%.2f world=%.2f tris=%.2fM draws=%d" % [o.out.get_file(), RenderingServer.viewport_get_measured_render_time_cpu(get_viewport().get_viewport_rid()), RenderingServer.get_frame_setup_time_cpu(), wtime, Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)])
	get_tree().quit()

func bench() -> void: # fixed flight through every region; writes numbers you can compare between machines
	benching = true; var vs := DisplayServer.window_get_vsync_mode(); DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); ui.open(""); pl.set_process(false); pl.cam_free = true; env.auto_weather = false; env.weather = "Clear"; var P := [Vector3(-190, 34, 150), Vector3(-300, 60, -200), Vector3(-480, 128, -640), Vector3(-90, 50, -390), Vector3(150, 30, 110), Vector3(520, 32, 520), Vector3(880, 12, 330), Vector3(1180, 14, 330), Vector3(1330, 60, 480), Vector3(400, 160, 200), Vector3(-700, 60, 420), Vector3(-1060, 16, 610)]; var names := ["Hearthwood", "Forest", "Castle", "Lake", "River", "Suburb", "City west", "City centre", "City towers", "Vista", "Jungle edge"]; var cur := Curve3D.new()
	for i in P.size(): var tan: Vector3 = (P[mini(i + 1, P.size() - 1)] - P[maxi(i - 1, 0)]) / 6.; cur.add_point(P[i], -tan, tan)
	var L := cur.get_baked_length(); var t := 0.; var out := "Openscape benchmark\nGPU: %s\nResolution: %s   Quality: %d\n\n" % [RenderingServer.get_video_adapter_name(), DisplayServer.window_get_size(), env.quality]; var seg := []; for i in names.size(): seg.append([])
	var hour0 := env.hour; var last := Time.get_ticks_usec()
	for i in 20: pl.cam.global_position = P[0]; await get_tree().process_frame # settle before timing
	last = Time.get_ticks_usec()
	while t < 1.:
		await get_tree().process_frame; var now := Time.get_ticks_usec(); var ms := (now - last) / 1000.; last = now; t += ms / 40000.; var p := cur.sample_baked(minf(t, 1.) * L); var q := cur.sample_baked(minf(t + .012, 1.) * L); p.y = maxf(p.y, world.height(p.x, p.z) + 3.); q.y = lerpf(p.y, maxf(q.y, 2.), .5); pl.cam.global_position = p; if p.distance_to(q) > .5: pl.cam.look_at(q); 
		pl.global_position = p + Vector3.DOWN * 300; var si := clampi(int(cur.get_closest_offset(p) / L * names.size()), 0, names.size() - 1); seg[si].append(ms)
	var all := []
	for i in names.size():
		all.append_array(seg[i]); if seg[i].is_empty(): continue
		seg[i].sort(); var a: float = seg[i].reduce(func(x, y): return x + y) / seg[i].size(); out += "%-14s %6.0f fps avg   %6.2f ms avg   %6.2f ms 99th\n" % [names[i], 1000. / a, a, seg[i][int(seg[i].size() * .99)]]
	all.sort(); var av: float = all.reduce(func(x, y): return x + y) / all.size(); out += "\nOverall        %6.0f fps avg   %6.2f ms avg   %6.2f ms 99th   %d frames" % [1000. / av, av, all[int(all.size() * .99)], all.size()]
	print(out); var f := FileAccess.open("user://benchmark.txt", FileAccess.WRITE); f.store_string(out); f.close(); benching = false; DisplayServer.window_set_vsync_mode(vs); pl.cam_free = false; pl.warp(Vector3(-190, world.height(-190, 150) + .1, 150)); pl.set_process(true); var v := ui.panel("bench%d" % Time.get_ticks_msec(), "Benchmark", 700); var l := ui.lab(Label.new(), 15, Color.WHITE, HORIZONTAL_ALIGNMENT_LEFT); var mono := SystemFont.new(); mono.font_names = ["Consolas", "monospace"]; l.add_theme_font_override("font", mono); l.text = out + "\n\nSaved to " + ProjectSettings.globalize_path("user://benchmark.txt"); v.add_child(l); ui.open(ui.panels.keys()[-1])
	if "--bench" in OS.get_cmdline_user_args(): get_tree().quit()
