class_name Tour extends CanvasLayer
## The guided film and the benchmark are the same flight: sixteen chapters baked by tools/flight.py, which proves the camera never touches geometry; one that swims with the sky-whales; three that race over the wide world; and eight worked out from the places they show.
var m: Node
## and three over the wide world: from [km east, km south], heading, then speed and height at the start and at the end
const WIDE := [
	{id = "road", title = "The Windroad", sub = "a day's walk, every ten seconds", hour = 16.8, weather = "Clear", drift = .01, secs = 26, path = [], wide = [-22., -122.], yaw = 0., pitch = -.15, rush = [260., 260., 900., 620.], ride = true},
	{id = "steppe", title = "The Violet Steppe", sub = "the wind combs it all one way", hour = 17.3, weather = "Clear", drift = .02, secs = 16, path = [], wide = [-134., -101.], yaw = 50., pitch = -.05, rush = [22., 9., 34., 16.]},
	{id = "vale", title = "Blossom Vale", sub = "it never quite finishes being spring", hour = 9.6, weather = "Clear", drift = .02, secs = 16, path = [], wide = [116., -10.], yaw = -30., pitch = -.06, rush = [20., 16., 36., 26.]}]
## and eight beside something out there: a town, a hillwalker, a wonder. keys: metres in front of it, to its side, up; then the same for what to look at
const STREET := [[152, 0, 2.5, 70, 0, 6], [112, 0, 2.7, 20, 0, 6], [74, -.6, 2.9, 0, 0, 6], [42, -2.2, 3.4, -4, 3, 6], [22, -4.5, 7.5, -8, 6, 6], [4, -19, 17, -4, 8, 4], [-20, -44, 30, 6, 14, 2]]
const ROUND := [[80, -24, 2.6, 0, 0, 10], [62, -13, 3.4, 0, 0, 12], [47, 3, 6, 0, 0, 13], [40, 21, 11, 0, 0, 12], [35, 37, 19, 0, 0, 10]]
const NEAR := [
	{id = "walkers", title = "The Hillwalkers", sub = "they were hills first", hour = 8.2, weather = "Clear", drift = .01, secs = 19, path = [], site = ["giant", "Goldenmere Downs"], keys = [[78, -34, 3, 0, 0, 17], [56, -27, 4, 0, 0, 18], [34, -24, 7, 0, 0, 19], [6, -31, 17, 0, 0, 22], [-28, -38, 33, 4, 0, 20], [-70, -44, 44, 30, 0, 12]]},
	{id = "haywain", title = "Haywain", sub = "market day, every day", hour = 10.3, weather = "Clear", drift = .01, secs = 21, path = [], site = ["town", "Haywain"], keys = STREET},
	{id = "lamps", title = "Paper Bark", sub = "nobody here has ever put a lamp out", hour = 18.75, weather = "Clear", drift = .012, secs = 18, path = [], site = ["town", "Paper Bark"], keys = STREET},
	{id = "glow", title = "Listening", sub = "it is not the trees who are", hour = 21., weather = "Clear", drift = .01, secs = 16, path = [], site = ["town", "Listening"], keys = STREET},
	{id = "f_giant", title = "", sub = "", hour = 17.4, weather = "Clear", drift = .01, secs = 11, path = [], site = ["giant_", 0], keys = ROUND},
	{id = "f_orrery", title = "", sub = "", hour = 16.4, weather = "Clear", drift = .01, secs = 11, path = [], site = ["orrery", 7], keys = ROUND},
	{id = "f_dragon", title = "", sub = "", hour = 19.7, weather = "Clear", drift = .01, secs = 11, path = [], site = ["dragon", 1], keys = ROUND},
	{id = "f_door", title = "", sub = "", hour = 20.9, weather = "Clear", drift = .01, secs = 11, path = [], site = ["door", 6], keys = ROUND}]
var ground: Callable # where the thing of this chapter is, so many seconds in: true x, height, true z, which way it faces
func _site(c: Dictionary) -> void:
	var land: Land = m.world.land; var q: Array = c.site
	if q[0] == "town":
		var t: Dictionary = land.ways.towns.filter(func(o): return o.n == q[1])[0]; ground = func(_s: float) -> Array: return [t.x, t.y, t.q, t.a]
	elif q[0] == "giant":
		var Z: Dictionary = land.zones.filter(func(o): return o.name == q[1])[0]; var b: Beasts = m.beasts; var best := Vector2i.ZERO; var bd := 1e9; var c0 := Vector2i(floori(Z.at[0] / 6144.), floori(Z.at[1] / 6144.))
		for j in range(-5, 6): for i in range(-5, 6):
			var k := c0 + Vector2i(i, j); if Wilds.hs(k.x, k.y, 77) % 10 > 5 or Vector2(i, j).length() > bd: continue
			b.clock = 300.; var s: Array = b.stride(k, 0); if land.zones[maxi(land.zone_at(s[0] - land.org.x, s[1] - land.org.y), 0)].name == q[1]: bd = Vector2(i, j).length(); best = k
		ground = func(s: float) -> Array: b.clock = 300. + s; var g: Array = b.stride(best, 0); return [g[0], NAN, g[1], g[2]]
	else:
		var i: int = range(Finds.all.size()).filter(func(o): return Finds.all[o][0] == String(q[0]).rstrip("_"))[q[1]]; var w: Array = Finds.all[i]; c.title = Finds.title(i); c.sub = Finds.lore(i).to_lower().trim_suffix("."); ground = func(_s: float) -> Array: return [w[2], w[5], w[3], w[4]]
	var a: Array = ground.call(0.); c.wide = [a[0] / 1000., a[2] / 1000.]
func _keyed(c: Dictionary) -> Array:
	var out := []; var K: Array = c.keys; var n := int(c.secs * 20.); var o: Vector2 = m.world.land.org; var last := 0.; var low := -1e9; var gy := NAN
	for i in n + 1:
		var u := float(i) / n * (K.size() - 1); var k := mini(int(u), K.size() - 2); u -= k; var v := []
		for j in 6: v.append(cubic_interpolate(K[k][j], K[k + 1][j], K[maxi(k - 1, 0)][j], K[mini(k + 2, K.size() - 1)][j], u))
		var g: Array = ground.call(i / 20.); var f := Vector3(sin(g[3]), 0, cos(g[3])); var x := Vector3(f.z, 0, -f.x); var at := Vector3(g[0] - o.x, 0, g[2] - o.y); var h: float = m.world.height(at.x, at.z) if is_nan(g[1]) else g[1]; gy = h if is_nan(gy) else lerpf(gy, h, .03); at.y = gy
		var p: Vector3 = at + f * v[0] + x * v[1] + Vector3.UP * v[2]; low = maxf(lerpf(low, m.world.height(p.x, p.z) + 1.7, .12), m.world.height(p.x, p.z) + 1.5) if i else m.world.height(p.x, p.z) + 1.7; p.y = maxf(p.y, low); var l: Vector3 = (at + f * v[3] + x * v[4] + Vector3.UP * v[5] - p).normalized()
		var yaw := atan2(-l.x, -l.z); yaw = last + wrapf(yaw - last, -PI, PI) if i else yaw; out.append([p.x, p.y, p.z, yaw, asin(l.y), clampf((yaw - last) * -3., -.08, .08) if i else 0.]); last = yaw
	if c.site[0] == "giant": m.beasts.clock = 300.
	return out
var fly_t := -1.; var fly_y := 0.
var data: Array = JSON.parse_string(FileAccess.get_file_as_string("res://world/tour.json"))
var black := ColorRect.new()
var bars: Array[ColorRect] = []
var title := Label.new()
var sub := Label.new()
var note := Label.new()
var on := false
var skip := false
var stop := false
var saved := {}

func _init(main: Node) -> void: m = main; layer = 20
func _ready() -> void:
	for i in 2: var c := ColorRect.new(); c.color = Color.BLACK; c.set_anchors_preset(Control.PRESET_FULL_RECT); c.anchor_top = [0., .895][i]; c.anchor_bottom = [.105, 1.][i]; c.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(c); bars.append(c)
	for q in [[title, 68, .70], [sub, 25, .835], [note, 16, .945]]:
		if q[0] == title: m.ui.big(title, 68, Color(.97, .90, .74), 8)
		else: m.ui.lab(q[0], q[1], Color(.95, .90, .79))
		q[0].set_anchors_preset(Control.PRESET_FULL_RECT); q[0].anchor_top = q[2]; q[0].anchor_bottom = q[2]; add_child(q[0])
	sub.add_theme_color_override("font_color", Color(.86, .82, .72)); note.add_theme_color_override("font_color", Color(1, 1, 1, .35)); note.text = "Space: next     Esc: leave the tour"
	data.insert(data.find_custom(func(c): return c.id == "frost") + 1, {id = "pod", title = "The Pod", sub = "they were here before it broke", hour = 16.2, weather = "Clear", drift = .012, secs = 27, path = []})
	for c in WIDE + NEAR: data.insert(data.size() - 1, c.duplicate())
	black.color = Color(0, 0, 0, 0); black.set_anchors_preset(Control.PRESET_FULL_RECT); black.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(black); visible = false

func _input(e: InputEvent) -> void:
	if not on or not (e is InputEventKey or e is InputEventMouseButton): return
	if e is InputEventKey and e.pressed and not e.echo:
		if e.physical_keycode == KEY_ESCAPE: stop = true
		elif e.physical_keycode == KEY_SPACE: skip = true
	get_viewport().set_input_as_handled()

func begin(cinema: bool) -> void:
	on = true; stop = false; visible = true; m.benching = true; m.ui.open(""); m.ui.visible = false; m.pl.set_process(false); m.pl.cam_free = true
	saved = {org = m.world.land.org, mount = m.pl.mount, pos = m.pl.global_position, hour = m.env.hour, speed = m.env.speed, auto = m.env.auto_weather, weather = m.env.weather, fov = m.pl.cam.fov, vs = DisplayServer.window_get_vsync_mode()}
	m.env.auto_weather = false; m.env.speed = 0.; m.pl.cam.fov = 56.; note.visible = cinema
	for b in bars: b.visible = cinema
func finish() -> void:
	m.env.auto_weather = saved.auto; m.env.weather = saved.weather; m.env.hour = saved.hour; m.env.speed = saved.speed; m.pl.cam.fov = saved.fov; m.pl.cam_free = false; _griffin(false); m.world.land.shift(saved.org); m.world.land.update(0., saved.pos, true); m.pl.warp(saved.pos); m.env.snap(m.pl.cam, saved.pos); m.pl.set_process(true); m.ui.visible = true; m.benching = false; m.motion.walker.quiet = false; visible = false; on = false

const CUE := {wake = 160., king = 40., pod = 150., sea = 24.2, elder = 526.} # where the great moving things should be when a chapter opens: the pod in the arch, the sea-whale about to leap
func enter(c: Dictionary) -> void: # cut to a chapter: load its surroundings behind black
	m.motion.walker.quiet = true; m.motion.walker.ahead = 0.
	if c.has("site"): _site(c)
	fly_t = -1.; _griffin(c.has("ride")); var to: Vector2 = m.world.land.want(c.wide[0] * 1000., c.wide[1] * 1000.) if c.has("wide") else Vector2.ZERO
	if m.world.land.org != to or c.has("wide"): m.world.land.shift(to); m.world.land.update(0., Vector3(c.wide[0] * 1000. - to.x, 0, c.wide[1] * 1000. - to.y) if c.has("wide") else Vector3.ZERO, true)
	if CUE.has(c.id): m.motion.clock = CUE[c.id]; m.motion.leapt = -1.
	if c.id == "pod": c.path = _beside(c.secs)
	if c.has("keys"): c.path = _keyed(c)
	m.env.weather = c.weather; m.env.hour = c.hour; pose(c, 0.); m.world.focus = m.pl.cam.global_position; m.world.stream(true); m.world.last_cell = Vector2i(99999, 9); m.env.snap(m.pl.cam, m.pl.cam.global_position)
	for i in 12: m.world.update(m.pl.cam.global_position, .3)
## up from behind the big one, over the stones on its back, and out ahead as it comes through the arch: right, up and ahead of it in metres, then what to look at
const BESIDE := [[-150, -26, -300, 0, 10, 40], [-120, 6, -215, 0, 10, 60], [-70, 66, -150, 0, 0, 60], [-16, 88, -92, 0, 6, 70], [44, 84, 6, 0, 0, 130], [118, 52, 128, 0, 0, 60], [150, 8, 290, 0, 0, 40], [104, -14, 375, 0, 5, 30]]
func _beside(secs: float) -> Array:
	var out := []; var n := int(secs * 20.); var last := 0.
	for i in n + 1:
		var u := float(i) / n * (BESIDE.size() - 1); var k := mini(int(u), BESIDE.size() - 2); u -= k; var v := []
		for j in 6: v.append(cubic_interpolate(BESIDE[k][j], BESIDE[k + 1][j], BESIDE[maxi(k - 1, 0)][j], BESIDE[mini(k + 2, BESIDE.size() - 1)][j], u))
		var tf: Transform3D = m.motion.place(0, CUE.pod + float(i) / 20.); var f := -tf.basis.z; f.y *= .5; f = f.normalized(); var x := f.cross(Vector3.UP).normalized(); var p: Vector3 = tf.origin + x * v[0] + Vector3.UP * v[1] + f * v[2]; var l: Vector3 = (tf.origin + x * v[3] + Vector3.UP * v[4] + f * v[5] - p).normalized()
		var yaw := atan2(-l.x, -l.z); yaw = last + wrapf(yaw - last, -PI, PI) if i else yaw; out.append([p.x, p.y, p.z, yaw, asin(l.y), clampf((yaw - last) * -4., -.12, .12) if i else 0.]); last = yaw
	return out
var rode := false
func _griffin(on_: bool) -> void:
	if on_ == rode: return
	rode = on_; m.pl.body.visible = true; m.pl.grif.visible = on_ or m.pl.mount == "griffin"; m.pl.horse.visible = not on_ and m.pl.mount == "horse"
func _rush(c: Dictionary, t: float) -> void: # over the wide world: a straight line, at a height that follows whatever is coming
	var R: Array = c.rush; var u: float = t / c.secs; var ya := deg_to_rad(c.yaw); var f := Vector3(-sin(ya), 0, -cos(ya)); var gone: float = R[0] * t + (R[2] - R[0]) * t * t / (2. * c.secs); var v: float = lerpf(R[0], R[2], u); var land: Land = m.world.land
	var tx: float = c.wide[0] * 1000. + f.x * gone; var tz: float = c.wide[1] * 1000. + f.z * gone; var by := land.settle(Vector3(tx - land.org.x, 0, tz - land.org.y)); if by != Vector3.ZERO: m.pl.cam.global_position -= by
	var p := Vector3(tx - land.org.x, 0, tz - land.org.y); var hi := 0.; var reach := maxf(v * 2.4, 40.)
	for i in 7: hi = maxf(hi, m.world.height(p.x + f.x * reach * i / 6., p.z + f.z * reach * i / 6.))
	var want: float = hi + lerpf(R[1], R[3], u); fly_y = want if fly_t < 0. or t < fly_t or t - fly_t > 1. else lerpf(fly_y, want, 1. - exp(-(t - fly_t) * 1.3)); var dt := clampf(t - fly_t, 0., .1); fly_t = t; p.y = maxf(fly_y, m.world.height(p.x, p.z) + 3.)
	m.pl.cam.global_position = p; m.pl.cam.rotation = Vector3(c.pitch, ya + .05 * sin(t * .3), .03 * sin(t * .4)); m.pl.global_position = p + Vector3.DOWN * 400.
	if c.has("ride"):
		var g := .16 * sin(t * .55 + 1.); m.pl.global_position = p + Basis(Vector3.UP, ya) * Vector3(2.2 * sin(t * .4), -3.6 + .5 * sin(t * .9), -12.5); m.pl.body.rotation = Vector3(-.04 + .05 * sin(t * .7), ya + .12 * sin(t * .55), g)
		var S := {speed = 40., vel = Vector3(0, 0, -40.), vy = 0., ground = false, mount = "griffin", glide = false, swim = false, turn = 0., tool = "", tp = 0., bob = 0., lean = .6}; m.pl.grif.griffin(dt, S); m.pl._ride(m.pl.grif); m.pl.hero.hero(dt, S)
func pose(c: Dictionary, t: float) -> void:
	if c.has("rush"): _rush(c, t); return
	var P: Array = c.path; var f := clampf(t / c.secs, 0., 1.) * (P.size() - 1); var i := mini(int(f), P.size() - 2); var u := f - i; var a: Array = P[i]; var b: Array = P[i + 1]
	m.pl.cam.global_position = Vector3(lerpf(a[0], b[0], u), lerpf(a[1], b[1], u), lerpf(a[2], b[2], u)); m.pl.cam.rotation = Vector3(lerpf(a[4], b[4], u), lerpf(a[3], b[3], u), lerpf(a[5], b[5], u)); m.pl.global_position = m.pl.cam.global_position + Vector3.DOWN * 400.

func play() -> void:
	begin(true)
	for c in data:
		black.color.a = 1.; title.modulate.a = 0.; sub.modulate.a = 0.; enter(c); title.text = c.title; sub.text = c.sub; skip = false
		for i in 3: await get_tree().process_frame
		var t := 0.; var T: float = c.secs
		while t < T and not skip and not stop:
			await get_tree().process_frame; t += minf(get_process_delta_time(), .05); pose(c, t); m.env.hour = c.hour + c.drift * t; var last: bool = c == data[-1]
			black.color.a = maxf(1. - t / .9, smoothstep(T - .8, T, t)); title.modulate.a = smoothstep(.9, 2.4, t) * (1. if last else 1. - smoothstep(5.2, 6.6, t)); sub.modulate.a = smoothstep(1.8, 3.2, t) * (1. if last else 1. - smoothstep(5.2, 6.6, t))
		if stop: break
	finish()

const COST := [["Grass", "grass"], ["Sun shadows", "sun"], ["Screen reflections", "ssr"], ["Ambient occlusion", "ssao"], ["Volumetric fog", "volumetric_fog"], ["Bloom", "glow"], ["MSAA 2x", "msaa"]]
func _fx(k: String, v: bool) -> void:
	match k:
		"grass": m.world.set_grass(2 if v else 0)
		"sun": m.env.sun.shadow_enabled = v; m.env.moonl.shadow_enabled = v
		"smaa": get_viewport().screen_space_aa = Viewport.SCREEN_SPACE_AA_SMAA if v else Viewport.SCREEN_SPACE_AA_DISABLED
		"sky": m.env.env.background_mode = Environment.BG_SKY if v else Environment.BG_COLOR
		"lamps": for l in m.world.pool: l.light_cull_mask = 0xFFFFFFFF if v else 0
		"terrain": for r in m.world.clip: for t in r: t.visible = v
		"water": for r in m.world.wclip: for t in r: t.transparency = 0. if v else 1.; t.layers = 1 if v else 0
		"adjust": m.env.env.adjustment_enabled = v
		"pcss": for l in [m.env.sun, m.env.moonl]: l.light_angular_distance = .5 if v else 0.
		"filter": RenderingServer.directional_soft_shadow_filter_set_quality(3 if v else 2)
		"filter1": RenderingServer.directional_soft_shadow_filter_set_quality(3 if v else 1)
		"blend": for l in [m.env.sun, m.env.moonl]: l.directional_shadow_blend_splits = v
		"map3k": RenderingServer.directional_shadow_atlas_set_size(4096 if v else 3072, true)
		"splits": for l in [m.env.sun, m.env.moonl]: l.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS if v else DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS; l.directional_shadow_split_1 = .05 if v else .17
		"aolow": RenderingServer.environment_set_ssao_quality(RenderingServer.ENV_SSAO_QUALITY_LOW if v else RenderingServer.ENV_SSAO_QUALITY_VERY_LOW, true, .5, 2, 50., 300.)
		"things": for gi in m.world.live: for r in m.world.live[gi]: RenderingServer.instance_set_visible(r, v)
		"rates": get_viewport().vrs_mode = Viewport.VRS_TEXTURE if v else Viewport.VRS_DISABLED; m.env.we.compositor.compositor_effects[0].enabled = v
		"parts": for q in m.find_children("*", "GPUParticles3D", true, false): q.visible = v
		"folk": m.people.visible = v
		"nothing": m.get_viewport().disable_3d = not v
		"half": get_viewport().scaling_3d_scale = 1. if v else .5
		"msaa": get_viewport().msaa_3d = Viewport.MSAA_2X if v else Viewport.MSAA_DISABLED
		_: m.env.env.set(k + "_enabled", v)
func _pipes() -> int:
	var n := 0
	for q in [Performance.PIPELINE_COMPILATIONS_CANVAS, Performance.PIPELINE_COMPILATIONS_MESH, Performance.PIPELINE_COMPILATIONS_SURFACE, Performance.PIPELINE_COMPILATIONS_DRAW, Performance.PIPELINE_COMPILATIONS_SPECIALIZATION]: n += int(Performance.get_monitor(q))
	return n
func _gpu(n: int) -> float: # average over frames, after a few to let the change settle
	var id := get_viewport().get_viewport_rid(); var s := 0.
	for i in 8 + n:
		await get_tree().process_frame
		if i >= 8: s += RenderingServer.viewport_get_measured_render_time_gpu(id)
	return s / n
var draw0 := 0
var draw_ms := 0. # how long handing the last frame to the card took, waiting for it included
func bench(rate := 2., probe := true, only := PackedStringArray()) -> void: ## same flight at double speed, uncapped; then each effect is switched off in turn to see what it costs
	begin(false); DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); var id := get_viewport().get_viewport_rid(); var all: Array[float] = []; var line := "%-28s %5.0f fps   %5.2f ms   99%% %5.2f ms   gpu %5.2f   cpu %5.2f\n"
	if only.size(): RenderingServer.frame_pre_draw.connect(func(): draw0 = Time.get_ticks_usec()); RenderingServer.frame_post_draw.connect(func(): draw_ms = (Time.get_ticks_usec() - draw0) / 1000.)
	var out := "Openscape benchmark 2\nGPU: %s\nResolution: %s   Quality: %d\nCaptured %s\n\n" % [RenderingServer.get_video_adapter_name(), DisplayServer.window_get_size(), m.env.quality, Time.get_datetime_string_from_system(false, true)]
	for c in data:
		if only.size() and not c.id in only: continue
		var log_ := []; m.world.slow_log = [] if only.size() else null
		black.color.a = 1.; title.modulate.a = 0.; sub.modulate.a = 1.; sub.text = c.title; enter(c)
		for i in 20: await get_tree().process_frame
		black.color.a = 0.; var ms: Array[float] = []; var g := 0.; var cp := 0.; var t := 0.; var last := Time.get_ticks_usec()
		while t < c.secs and not stop:
			await get_tree().process_frame; var now := Time.get_ticks_usec(); var d := (now - last) / 1000.; last = now; t += d * .001 * rate; pose(c, t); m.env.hour = c.hour + c.drift * t; ms.append(d); if only.size(): log_.append([d, t, RenderingServer.viewport_get_measured_render_time_gpu(id), Performance.get_monitor(Performance.TIME_PROCESS) * 1000., m.world.stream_q.size(), _pipes(), "physics %.1f   draw %.1f   " % [Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000., draw_ms] + str(m.world.slow_log)]); m.world.slow_log.clear()
			g += RenderingServer.viewport_get_measured_render_time_gpu(id); cp += RenderingServer.viewport_get_measured_render_time_cpu(id) + RenderingServer.get_frame_setup_time_cpu()
		if stop: break
		all.append_array(ms); ms.sort(); var a: float = ms.reduce(func(x, y): return x + y) / ms.size(); out += line % [c.title, 1000. / a, a, ms[int(ms.size() * .99)], g / ms.size(), cp / ms.size()]
		for q in range(log_.size() - 1, 0, -1): log_[q][5] -= log_[q - 1][5]
		if log_.size(): log_[0][5] = 0
		m.world.slow_log = null
		log_.sort_custom(func(x, y): return x[0] > y[0])
		for q in log_.slice(0, 30): out += "   %6.2f ms at %5.1f s   gpu %5.2f   worst script in the second before %5.2f   waiting to load %d   shaders built %d   %s\n" % q
	if not stop:
		all.sort(); var av: float = all.reduce(func(x, y): return x + y) / all.size(); out += "\n%-28s %5.0f fps   %5.2f ms   99%% %5.2f ms   %d frames\n" % ["Overall", 1000. / av, av, all[int(all.size() * .99)], all.size()]
	if probe and not stop:
		out += "\nWhat each effect costs, in GPU milliseconds\n%-22s" % ""; var rows := {}; var spots := [["wake", .3], ["king", .1], ["city", .3], ["jungle", .3]]; m.env.lock = true; var base := []
		for q in spots: var c: Dictionary = data.filter(func(x): return x.id == q[0])[0]; out += "%12s" % c.id
		for q in spots:
			var c: Dictionary = data.filter(func(x): return x.id == q[0])[0]; enter(c); pose(c, c.secs * q[1]); sub.text = "measuring effects"
			for i in 20: await get_tree().process_frame
			base.append(await _gpu(40))
			for e in COST: _fx(e[1], false); var v: float = await _gpu(40); _fx(e[1], true); rows.get_or_add(e[0], []).append(base[-1] - v); await _gpu(1)
		out += "\n%-22s" % "Whole frame"; for b in base: out += "%12.2f" % b
		for e in rows: out += "\n%-22s" % e; for v in rows[e]: out += "%12.2f" % v
		m.env.lock = false; m.env.set_quality(m.env.quality)
	print(out); var f := FileAccess.open("user://benchmark.txt", FileAccess.WRITE); f.store_string(out); f.close(); DisplayServer.window_set_vsync_mode(saved.vs); finish()
	if only.size() or "--bench" in OS.get_cmdline_user_args(): get_tree().quit(); return
	var v: VBoxContainer = m.ui.panel("bench%d" % Time.get_ticks_msec(), "Benchmark", 860); var l: Label = m.ui.lab(Label.new(), 14, Color.WHITE, HORIZONTAL_ALIGNMENT_LEFT); var fo := SystemFont.new(); fo.font_names = PackedStringArray(["Consolas", "DejaVu Sans Mono", "monospace"]); l.add_theme_font_override("font", fo); l.text = out + "\n\nSaved to " + ProjectSettings.globalize_path("user://benchmark.txt"); v.add_child(l); m.ui.open(m.ui.panels.keys()[-1])
