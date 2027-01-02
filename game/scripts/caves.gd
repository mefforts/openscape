class_name Caves extends Node3D
## Caves one walks into from the open (world/caves.json, world/caves/*.bin, tools/caves.py). Nothing is swapped and nothing goes dark: the land is taken away in the circles at a cave's mouths (`hole_a`, `hole_b`
## in the shaders, World._ground_of for what is solid), and the rock that is carved there stands in the gap. Whoever is below the land and within a cave is `inside`: the land then no longer holds him up (Player).
const SEEN := 900. # how far off its mouth is drawn
const LOAD := 1100.
const LOOK := { # walls, floor, second stone, what grows; colours of wall, of every other bed, of floor; what light is left; [beds a metre, how strong, blocks, wet]; the water
	0: [Vector4i(61, 51, 8, 49), "8f9298", "6d747e", "d8d2cc", "33485a", [.40, .55, .8, .55], "04141c", "a09a90", 2.1],
	1: [Vector4i(61, 4, 8, 49), "d08a62", "b8644a", "f0c0a0", "5e2c1c", [1.3, .5, .0, 0.], "04141c", "d08a62", 1.5],
	2: [Vector4i(9, 5, 61, 49), "d8d8c4", "b8c0ac", "c8c0a0", "2a3a2c", [.30, .8, .5, .45], "08201c", "7c7a62", 2.1],
	3: [Vector4i(61, 71, 42, 49), "86807c", "5c5654", "7c7672", "5c4438", [.9, .5, .35, .0], "200400", "5a4c46", 1.5],
	4: [Vector4i(61, 71, 44, 49), "a8705e", "7a5450", "7c7a64", "5a7048", [.5, .4, .10, .5], "08200a", "4c5648", 1.35],
	# the wide world's: as the ones above (the tenth says which), and the water
	5: [Vector4i(61, 7, 8, 49), "9aa6b2", "7a8896", "dfe6ee", "2c4c6a", [.30, .40, .60, .30], "03202c", "a8acb0", 1.9, 0, 1],
	6: [Vector4i(8, 49, 9, 49), "7c80a0", "5c6088", "98a0a8", "2a2f66", [.35, .50, .80, .60], "050c24", "7c8078", 2.4, 0, 0],
	7: [Vector4i(61, 4, 8, 49), "e6c79a", "d9ad7c", "f2dcb4", "4a4030", [1.1, .50, .0, .15], "0a5a5c", "d2b48c", 1.4, 1, 1],
	8: [Vector4i(9, 5, 61, 49), "cfd0b4", "aab092", "b8b080", "2c3620", [.30, .80, .50, .35], "0a2418", "7c7a62", 2.0, 2, 2],
	9: [Vector4i(61, 71, 42, 49), "7c6c66", "5a4a46", "6a5c56", "64382c", [.70, .50, .40, .0], "200400", "4c4240", 1.5, 3, 3],
	10: [Vector4i(61, 4, 8, 49), "c8784a", "a85a38", "e8b890", "5e3420", [.90, .60, .30, .0], "04201c", "c07a50", 1.5, 1, 1],
	11: [Vector4i(61, 51, 8, 49), "8f9298", "6d747e", "d8d2cc", "33485a", [.40, .55, .8, .55], "04141c", "a09a90", 1.9, 0, 0]} # the halls under the great ruins: nothing is carved there, they are built (tools/tombkit.py, tools/tombs.py, world/tombs.json)
static func base(q: Dictionary) -> int: var L: Array = LOOK[int(q.look)]; return L[9] if L.size() > 9 else int(q.look)
static var D: Array = []
static var cells := {} # 64 m squares -> the holes that reach into them, true metres
static func load_() -> Array:
	if D.is_empty() and FileAccess.file_exists("res://world/caves.json"):
		D = JSON.parse_string(FileAccess.get_file_as_string("res://world/caves.json"))
		if FileAccess.file_exists("res://world/tombs.json"): D.append_array(JSON.parse_string(FileAccess.get_file_as_string("res://world/tombs.json")))
		for q in D: for h: Array in q.holes:
			for i in range(floori((h[0] - h[2] - 1.) / 64.), floori((h[0] + h[2] + 1.) / 64.) + 1): for j in range(floori((h[1] - h[2] - 1.) / 64.), floori((h[1] + h[2] + 1.) / 64.) + 1): (cells.get_or_add(Vector2i(i, j), []) as Array).append(Vector3(h[0], h[1], h[2]))
	return D
static func cut(x: float, z: float) -> bool: # is there no land here? safe on any thread once load_ has run
	var L: Array = cells.get(Vector2i(floori(x / 64.), floori(z / 64.)), [])
	for h: Vector3 in L: if (x - h.x) * (x - h.x) + (z - h.y) * (z - h.y) < h.z * h.z: return true
	return false
var main; var w: World
var up := {} # which -> {node, chunks, task, got, lamps}
var org := Vector2.INF
var t := 0.
var gloom := 0. # how far from daylight the eye is
var at := -1 # the cave the traveller is in
var said := -1
static var seen := {} # the caves one has been in
var near := [] # those whose box we are in or close to
var box: Array[AABB] = []
var lamp := OmniLight3D.new() # what the traveller carries once it is dark

func setup(m) -> void: main = m; w = m.world; load_(); lamp.light_color = Color(1., .72, .42); lamp.omni_range = 17.; lamp.omni_attenuation = 1.1; lamp.light_specular = .35; lamp.light_volumetric_fog_energy = 0.; lamp.shadow_enabled = false; lamp.visible = false; add_child(lamp); for q in D: box.append(AABB(Vector3(q.lo[0], q.lo[1], q.lo[2]), Vector3(q.hi[0] - q.lo[0], q.hi[1] - q.lo[1], q.hi[2] - q.lo[2])).grow(2.))
func _true(p: Vector3) -> Vector3: return Vector3(p.x + w.land.org.x, p.y, p.z + w.land.org.y)
func inside(p: Vector3) -> int: # below the land and in the box of a cave
	for i: int in near: if box[i].has_point(_true(p)) and p.y < w.height(p.x, p.z) - .05: return i
	return -1
func open_(p: Vector3, more := 0.) -> bool: # over one of the gaps in the land
	if near.is_empty(): return false
	var q := _true(p); for i: int in near: for h: Array in D[i].holes: if Vector2(q.x - h[0], q.z - h[1]).length() < h[2] + more: return true
	return false
func water(p: Vector3) -> float: # how high the water stands here, far below if there is none
	var i := inside(p); if i < 0: return -1e6
	var q := _true(p); for l: Array in D[i].pools: if base(D[i]) != 3 and absf(q.y - l[1]) < l[5] + 3. and Vector2((q.x - l[0]) / l[3], (q.z - l[2]) / l[4]).length() < 1.12: return l[1]
	return -1e6
func day(p: Vector3) -> float: # 1 in the open, 0 where no daylight comes
	var i := inside(p); if i < 0: return 1.
	var q := _true(p); var b := 1e9; var d := 0.
	for r: Array in D[i].rooms: if Vector2((q.x - r[0]) / r[3], (q.z - r[2]) / r[4]).length() < .9 and q.y > r[1] - 6. and q.y < r[1] + r[5]: return r[-1]
	for v: Array in D[i].ways: for n: Array in v: var l := Vector3(n[0], n[1] + 1.5, n[2]).distance_squared_to(q); if l < b: b = l; d = n[5]
	return maxf(d, smoothstep(5., 0., w.height(p.x, p.z) - p.y))
func update(d: float) -> void:
	visible = w.land != null and main.env.beyond.is_empty(); if not visible: main.env.gloom = 0.; return
	if org != w.land.org:
		org = w.land.org; for i in up.keys(): _down(i)
	var pl: Player = main.pl; var c: Vector3 = pl.cam.global_position; var p: Vector3 = c if pl.cam_free else pl.global_position; var tc := _true(c); var tp := _true(p)
	t -= d
	if t <= 0.:
		t = .2; near = []; var H := []
		for i in D.size():
			var b: AABB = box[i]; var l: float = (tp - tp.clamp(b.position, b.end)).length(); if l < 40.: near.append(i)
			if l < LOAD and not up.has(i): _up(i)
			elif l > LOAD + 300. and up.has(i): _down(i)
			if l < 420.: for h: Array in D[i].holes: H.append([Vector2(h[0] - tc.x, h[1] - tc.z).length() - h[2], h])
		H.sort_custom(func(x, y): return x[0] < y[0]); var M := [Projection(Vector4.ZERO, Vector4.ZERO, Vector4.ZERO, Vector4.ZERO), Projection(Vector4.ZERO, Vector4.ZERO, Vector4.ZERO, Vector4.ZERO)]
		for k in mini(H.size(), 8): var h: Array = H[k][1]; M[k / 4][k % 4] = Vector4(h[0] - org.x, h[1] - org.y, h[2], 1.)
		RenderingServer.global_shader_parameter_set("hole_a", M[0]); RenderingServer.global_shader_parameter_set("hole_b", M[1])
		for i in up: if up[i].chunks.size() or up[i].rooms.size(): _show(i, tc, tp)
	at = inside(p); main.env.shut = at >= 0 and D[at].has("tomb") and gloom > .97; _shut(at >= 0 and D[at].has("tomb") and c.y < D[at].org[1] - 2.); var g := smoothstep(.72, .12, day(c)); gloom = g if d <= 0. else lerpf(gloom, g, 1. - exp(-d * 2.2)); main.env.gloom = gloom
	if near.size(): main.env.eye_in = LOOK[int(D[at if at >= 0 else near[0]].look)][8]
	lamp.visible = gloom > .25; lamp.light_energy = smoothstep(.25, .9, gloom) * (2.2 + .12 * sin(Time.get_ticks_msec() * .011) + .08 * sin(Time.get_ticks_msec() * .027)); lamp.global_position = c + pl.cam.global_basis * Vector3(.6, -.5, -1.5) if pl.cam_free else pl.global_position + Vector3(0, 1.7, 0) - pl.cam.global_basis.z * .6
	for i in up: _more(i, tp, pl.cam_free)
	if at < 0:
		if said >= 0 and not box[said].grow(30.).has_point(tp): said = -1
	elif at != said and not pl.cam_free and day(p) < .55: said = at; seen[D[at].id] = true; _found(D[at].name); main.ui.announce(D[at].name, D[at].sub, 58); main.ui.look_t = 7.; main.ui.seen = D[at].name
	if at >= 0 and not pl.cam_free and p.y < box[at].position.y - 12.: var m: Array = D[at].mouths[0]; pl.warp(Vector3(m[0] - org.x, m[1] + .5, m[2] - org.y)) # through the floor after all
var closed := false
func _shut(on: bool) -> void: # under a great ruin the sea does not come in, and nothing is to be seen but the halls
	if on == closed: return
	closed = on; for r in w.wclip: for t_ in r: t_.layers = 0 if on else 1
func _show(i: int, tc: Vector3, tp: Vector3) -> void: # from the open only what lies near a mouth; from within, what is near
	var U: Dictionary = up[i]; var in_ := inside(tc - Vector3(org.x, 0, org.y)) == i or inside(tp - Vector3(org.x, 0, org.y)) == i; var q: Dictionary = D[i]; var m := 1e9
	for h: Array in q.holes: m = minf(m, Vector2(h[0] - tc.x, h[1] - tc.z).length())
	for C: Dictionary in U.chunks:
		if C.mi == null: continue
		var l: float = (tc - tc.clamp(C.box.position, C.box.end)).length(); C.mi.visible = l < 330. if in_ else C.mouth < 62. and m < SEEN
	U.node.get_node("water").visible = in_ or m < 260.
	for h: Array in U.rooms: h[0].visible = (tc.distance_to(h[1]) < 250. if in_ else m < 40. and tc.distance_to(h[1]) < 90.) or h[2] and m < SEEN
func _up(i: int) -> void:
	var q: Dictionary = D[i]; var n := Node3D.new(); add_child(n); n.position = Vector3(q.org[0] - org.x, q.org[1], q.org[2] - org.y); var wa := Node3D.new(); wa.name = "water"; n.add_child(wa)
	up[i] = {node = n, chunks = [], got = [], task = -1, next = 0, hard = [], lamps = [], rooms = [], fires = [], put = (q.put as Array).duplicate()}
	up[i].task = WorkerThreadPool.add_task(_read.bind(q, up[i].got)); var L: Array = LOOK[int(q.look)]
	for l: Array in q.pools:
		var mi := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(l[3], l[4]) * 2.7; mi.mesh = pm; var mt := ShaderMaterial.new(); mt.shader = load("res://shaders/cavewater.gdshader"); mt.set_shader_parameter("look", L[10] if L.size() > 10 else int(q.look)); mt.set_shader_parameter("deep", Color(L[6])); mt.set_shader_parameter("roof", float(q.rooms[0][5]) * .8 if q.rooms.size() else 12.)
		mi.material_override = mt; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.position = Vector3(l[0] - q.org[0], l[1] - q.org[1], l[2] - q.org[2]); wa.add_child(mi)
	for f: Array in q.get("falls", []): _fall(f, wa, q)
	_hot(q)
	for r: Array in q.put: if not w.lib.has(r[0]): ResourceLoader.load_threaded_request("res://models/%s.glb" % r[0])
func _fall(f: Array, to: Node3D, q: Dictionary) -> void: # water that comes in through the roof: x, top, z, which way, half width, how much wider below, how far down, how far out
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var n := 22; var C := 6; var hw := float(f[4])
	for i in n: for c in C: for e in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]:
		var v := float(i + e[1]) / n; var u := float(c + e[0]) / C; st.set_uv(Vector2(u, v)); st.set_uv2(Vector2(hw, .37)); st.set_normal(Vector3((u - .5) * .9, .35, 1).normalized()); st.add_vertex(Vector3((u * 2. - 1.) * (hw + float(f[5]) * v), -float(f[6]) * v * v, float(f[7]) * v + sin(u * PI) * hw * .3))
	var mi := MeshInstance3D.new(); mi.mesh = st.commit(); var mt := ShaderMaterial.new(); mt.shader = load("res://shaders/falls.gdshader"); mi.material_override = mt; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; to.add_child(mi); mi.transform = Transform3D(Basis(Vector3.UP, float(f[3])), Vector3(f[0] - q.org[0], f[1] - q.org[1], f[2] - q.org[2]))
	var foot := mi.transform * Vector3(0, -float(f[6]), float(f[7])); var bx := AABB(Vector3(-20, -5, -20), Vector3(40, 30, 40))
	Fx.burst(to, foot + Vector3(0, .6, 0), {n = 60, col = Color(.85, .95, 1, .10), size = 5., speed = 3., spread = 75., grav = Vector3(0, -.4, 0), life = 4., loop = true, box = Vector3(3, .5, 2), grow = 1.6}).visibility_aabb = bx
func _hot(q: Dictionary) -> void:
	if int(q.look) in [5, 6]: var r: Array = q.rooms[0]; var m := _look(q); m.set_shader_parameter("stars", Vector4(r[1] + 9., r[1] + 19., -1e6, 1e6) if int(q.look) == 6 else Vector4(1e6, 2e6, 0, 0)); m.set_shader_parameter("starmid", Vector4(r[0] - org.x, r[2] - org.y, r[3] * .8, r[3] * 1.5) if int(q.look) == 6 else Vector4(1e7, 1e7, 1., 2.))
	if base(q) == 3 and q.pools.size(): var p: Array = q.pools[0]; _look(q).set_shader_parameter("pool", Vector4(p[0] - org.x, p[1], p[2] - org.y, p[3]))
static func _read(q: Dictionary, got: Array) -> void: # on a thread of its own
	if q.chunks.is_empty(): return
	var b := FileAccess.get_file_as_bytes("res://world/caves/%s.bin" % q.id).decompress(int(q.size), FileAccess.COMPRESSION_DEFLATE); var o := 0
	for c: Array in q.chunks:
		var n := int(c[0]); var k := int(c[1]); var V := b.slice(o, o + n * 12).to_vector3_array(); o += n * 12; var N := b.slice(o, o + n * 12).to_vector3_array(); o += n * 12; var C := b.slice(o, o + n * 16).to_color_array(); o += n * 16; var I := b.slice(o, o + k * 4).to_int32_array(); o += k * 4
		var F := PackedVector3Array(); F.resize(k); for j in k: F[j] = V[I[j]]
		var A := []; A.resize(Mesh.ARRAY_MAX); A[Mesh.ARRAY_VERTEX] = V; A[Mesh.ARRAY_NORMAL] = N; A[Mesh.ARRAY_COLOR] = C; A[Mesh.ARRAY_INDEX] = I; got.append([A, F, AABB(Vector3(c[2], c[3], c[4]), Vector3(c[5] - c[2], c[6] - c[3], c[7] - c[4]))])
func _look(q: Dictionary) -> ShaderMaterial:
	var k := "cave%d" % int(q.look); if w.mats.has(k): return w.mats[k]
	var L: Array = LOOK[int(q.look)]; var m := ShaderMaterial.new(); m.shader = load("res://shaders/cave.gdshader"); w.mats[k] = m
	m.set_shader_parameter("lay", L[0]); m.set_shader_parameter("tw", Color(L[1])); m.set_shader_parameter("tw2", Color(L[2])); m.set_shader_parameter("tf", Color(L[3])); m.set_shader_parameter("fill", Color(L[4])); m.set_shader_parameter("beds", Vector4(L[5][0], L[5][1], L[5][2], L[5][3])); m.set_shader_parameter("look", base(q)); m.set_shader_parameter("tout", Color(L[7])); return m
func _more(i: int, tp: Vector3, hurry := false) -> void: # a chunk a frame; all of them at once for whoever is standing in front of it
	var U: Dictionary = up[i]; var q: Dictionary = D[i]
	if U.task >= 0:
		var close: bool = (tp - tp.clamp(box[i].position, box[i].end)).length() < 30.
		if not WorkerThreadPool.is_task_completed(U.task) and not close: return
		WorkerThreadPool.wait_for_task_completion(U.task); U.task = -1; _lamps(i, true)
	var t0 := Time.get_ticks_usec(); var far := (tp - tp.clamp(box[i].position, box[i].end)).length(); var soon := hurry or far < 60. # every piece has a body of its own: one body for all of them is built anew with each piece that is added, and that took 15 ms a time
	while U.next < U.got.size():
		var g: Array = U.got[U.next]; U.next += 1; var me := ArrayMesh.new(); me.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, g[0]); var mi := MeshInstance3D.new(); mi.mesh = me; mi.material_override = _look(q); mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; U.node.add_child(mi); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
		U.hard.append(g[1]); var b: AABB = g[2]; var mo := 1e9; var mid := b.get_center(); mi.visible = false
		for h: Array in q.holes: mo = minf(mo, maxf(0., Vector2(h[0] - q.org[0] - mid.x, h[1] - q.org[2] - mid.z).length() - h[2]))
		b.position += Vector3(q.org[0], 0, q.org[2]) + Vector3(0, q.org[1], 0); U.chunks.append({mi = mi, box = b, mouth = mo}); g.clear(); t = 0.
		if not soon and Time.get_ticks_usec() - t0 > 800: return
	if far > 260. and not soon and not (q.has("tomb") and U.put.size() == q.put.size()): return # the house over a stair is seen from far off
	while U.hard.size():
		var s := ConcavePolygonShape3D.new(); s.backface_collision = true; s.set_faces(U.hard.pop_back()); _solid(U.node, s, Transform3D())
		if not soon: return
	while U.put.size():
		var r: Array = U.put[0]; var f := "res://models/%s.glb" % r[0]
		if not w.lib.has(r[0]) and not hurry:
			if ResourceLoader.load_threaded_get_status(f) == ResourceLoader.THREAD_LOAD_IN_PROGRESS: U.put.push_back(U.put.pop_front()); return
			if ResourceLoader.load_threaded_get_status(f) == ResourceLoader.THREAD_LOAD_LOADED: ResourceLoader.load_threaded_get(f)
		U.put.pop_front(); var e := Greats.model(w, r[0]); var h := Node3D.new(); U.node.add_child(h); h.transform = Transform3D(Basis.from_euler(Vector3(r[6] if r.size() > 6 else 0., r[4], 0.)).scaled(Vector3.ONE * r[5]), Vector3(r[1] - q.org[0], r[2] - q.org[1], r[3] - q.org[2])); var L := []
		for k in [["mesh", 150.], ["det", 40.]]: if e[k[0]]:
			var mi := MeshInstance3D.new(); mi.mesh = e[k[0]]; mi.visibility_range_end = k[1]; h.add_child(mi)
			if r[0].begins_with("uc_"): mi.visibility_range_end = 0.; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED; h.visible = false
		if r[0].begins_with("uc_"): U.rooms.append([h, Vector3(r[1], r[2], r[3]), r[0].begins_with("uc_mouth")]); t = 0.
		if r[0] == "uc_dome": # what comes in at the eye of it, and where it falls
			var sp := SpotLight3D.new(); h.add_child(sp); sp.position = Vector3(0, 46.5, 30); sp.rotation.x = -PI / 2.; sp.spot_range = 62.; sp.spot_angle = 17.; sp.spot_angle_attenuation = .7; sp.spot_attenuation = .35; sp.light_color = Color(.86, .93, 1.); sp.light_energy = 15.; sp.shadow_enabled = true; sp.light_volumetric_fog_energy = 9.; sp.distance_fade_enabled = true; sp.distance_fade_begin = 120.; sp.distance_fade_length = 40.
		for s in e.shapes: _solid(U.node, s, h.transform)
		for a in e.anchors:
			if World.LK.has(a[0]): L.append([U.node.transform * h.transform * a[1], a[0]])
			elif q.has("tomb") and a[0].ends_with("e") and a[0].substr(1, 1).is_valid_int(): var wh: PackedStringArray = a[0].trim_prefix("f").trim_suffix("e").split("x"); U.fires.append([h.transform * a[1], float(wh[0]) * .01 * r[5], float(wh[1]) * .01 * r[5]])
		if U.put.is_empty() and U.fires.size(): _burn(U)
		_lit(L, true); U.lamps.append_array(L)
		if not soon and Time.get_ticks_usec() - t0 > 600: break
func _burn(U: Dictionary) -> void: # torches and fire bowls
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; var qm := QuadMesh.new(); qm.center_offset = Vector3(0, .5, 0); mm.mesh = qm; mm.instance_count = U.fires.size()
	for i in U.fires.size(): var f: Array = U.fires[i]; mm.set_instance_transform(i, Transform3D(Basis.IDENTITY, f[0])); mm.set_instance_custom_data(i, Color(f[1], f[2], fposmod(f[0].x * .37 + f[0].z * .71, 1.), 0.))
	var n := MultiMeshInstance3D.new(); n.multimesh = mm; n.material_override = w.flame_mat; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.custom_aabb = AABB(Vector3(-400, -300, -400), Vector3(800, 600, 800)); U.node.add_child(n)
func _solid(n: Node3D, s: Shape3D, x: Transform3D) -> void:
	var bd := StaticBody3D.new(); var cs := CollisionShape3D.new(); cs.shape = s; cs.transform = x; bd.add_child(cs); n.add_child(bd)
func _found(n: String) -> void: # a cave counts as a place found, and is inked on the map at its door
	for i in Finds.all.size(): if Finds.all[i][0] == "cave" and Finds.title(i) == n and not Finds.seen.has(i): Finds.seen[i] = true; main.ui._save(); Skills.gain("find", 120.); Fx.sound(main.ui, "discover", -4.); if main.ui.chart_o: main.ui.chart_o.queue_redraw()
	if main.ui.found.has(n) or not main.ui.LAND.any(func(q): return q[0] == n): return
	main.ui.found[n] = true; main.ui._ink(n); main.ui._save(); Skills.gain("find", 60.); Fx.sound(main.ui, "discover", -4.)
func _lamps(i: int, on: bool) -> void:
	var L := []; if on: for l: Array in D[i].lamps: L.append([Vector3(l[0] - org.x, l[1], l[2] - org.y), l[3]])
	_lit(L if on else up[i].lamps, on); up[i].lamps = L
func _lit(L: Array, on: bool) -> void:
	for q in L:
		var c := Vector2i(floori(q[0].x / 32.), floori(q[0].z / 32.))
		if on: w.lights_cells.get_or_add(c, []).append(q)
		elif w.lights_cells.has(c): w.lights_cells[c].erase(q)
func _down(i: int) -> void:
	if up[i].task >= 0: WorkerThreadPool.wait_for_task_completion(up[i].task)
	_lamps(i, false); up[i].node.queue_free(); up.erase(i)
