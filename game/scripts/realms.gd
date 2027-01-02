class_name Realms extends Node3D
## The realms (places and everything about them: tools/realms.py, world/realms.json; models rl_*: tools/realm_*.py): countries of somebody else's, each with one thing at its heart that is seen for a day's ride.
## Here are the great things and whatever hangs in the air. What stands on the ground about them comes up with towns.gd, the ground itself is told by surrounds.gd, and what grows there by wilds.gd.
const SEEN := 30000.
const AIR := { # the air and the light in each of them
	bough = {hour = 18.55, fog = Color(.36, .36, .54), dens = .00026, sat = .96, con = 1.13, vol = .030, amb = Color(.42, .47, .70), boost = .30},
	crown = {fog = Color(.60, .75, .94), dens = .00032, sat = .98, con = 1.13, vol = .030, amb = Color(.30, .46, .64), boost = .25},
	acres = {fog = Color(.62, .48, .88), dens = .00024, sat = 1.02, con = 1.13, vol = .020, amb = Color(.42, .38, .66), boost = .20},
	muster = {fog = Color(.78, .56, .42), dens = .00034, sat = 1.02, con = 1.14, vol = .034, amb = Color(.54, .38, .36), boost = .15},
	tide = {hour = 17.45, fog = Color(.84, .64, .56), dens = .00016, sat = 1.04, con = 1.10, vol = .020, amb = Color(.56, .48, .64), boost = .22},
	sun = {fog = Color(.90, .76, .56), dens = .00026, sat = 1.0, con = 1.13, vol = .020, amb = Color(.40, .44, .62), boost = .15}}
static var at: Array = []
var main; var w: World; var pl
var R := [] # one for each: {node, put: [[node, near shape, plain shape, body, row, lamps]], todo, beams}
var org := Vector2.INF; var tick := 0.; var clock := 0.
var nearest := -1
var ground := Vector4.ZERO # what the shaders were told
var moving := [] # [node, where it belongs, how it moves, its own time]

static func load_() -> Array:
	if at.is_empty() and FileAccess.file_exists("res://world/realms.json"): at = JSON.parse_string(FileAccess.get_file_as_string("res://world/realms.json"))
	return at
func setup(m) -> void: main = m; w = m.world; pl = m.pl; load_()
func _path(n: String) -> String: return "res://models/%s.glb" % n
func _raise(i: int) -> void: # everything of it, far off as plain shapes
	var q: Dictionary = at[i]; var n := Node3D.new(); add_child(n); var r := {node = n, put = [], beams = []}; R[i] = r
	for e: Array in q.far:
		var k := Greats.model(w, e[0]); var b: AABB = k.mesh.get_aabb(); var big: float = b.size.length() * e[6]; var h := Node3D.new(); n.add_child(h); h.position = Vector3(e[1] - q.x, e[2], e[3] - q.z); h.basis = Basis(Vector3.UP, e[4]) * Basis(Vector3.RIGHT, e[5]) * Basis.from_scale(Vector3.ONE * e[6])
		var near_ := clampf(big * 3.2, 90., 1500.); var far_ := minf(big * 130., SEEN)
		var f := MeshInstance3D.new(); f.mesh = k.far if k.far else k.mesh; f.visibility_range_begin = near_; f.visibility_range_begin_margin = near_ * .04; f.visibility_range_end = far_; f.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if big > 200. else GeometryInstance3D.SHADOW_CASTING_SETTING_ON; h.add_child(f)
		r.put.append([h, null, f, null, e, near_])
		if int(e[7]) > 0: moving.append([h, h.position, int(e[7]), fposmod(e[1] * .37 + e[3] * .71, 100.), h.basis])
	r.ready = false
func _close(p: Array, tf: Transform3D) -> void: # the rich shape of one of them, something to stand on, and its lamps
	var k := Greats.model(w, p[4][0]); var h: Node3D = p[0]; var g := Node3D.new(); h.add_child(g); p[1] = g; var near_: float = p[5]
	var m := MeshInstance3D.new(); m.mesh = k.mesh; m.visibility_range_end = near_; m.visibility_range_end_margin = near_ * .04; g.add_child(m)
	if k.det: var t := MeshInstance3D.new(); t.mesh = k.det; t.visibility_range_end = minf(near_, 260.); g.add_child(t)
	if k.shapes.size() and int(p[4][7]) != 2:
		var b := AnimatableBody3D.new() if int(p[4][7]) == 1 else StaticBody3D.new(); g.add_child(b); for s in k.shapes: var c := CollisionShape3D.new(); c.shape = s; b.add_child(c)
	var L := []; for a in k.anchors: if World.LK.has(a[0]): L.append([tf * a[1], a[0]])
	if L.size() and w.land.wilds: w.land.wilds._lamps(L, true)
	p[3] = L
func _dark(p: Array) -> void:
	if p[1] == null: return
	if p[3] and p[3].size(): w.land.wilds._lamps(p[3], false)
	p[1].queue_free(); p[1] = null; p[3] = null
## light that runs from one thing to another, or up out of sight
func beam(r: Dictionary, a: Vector3, b: Vector3, wide: float, c: Color, thin := .25, soft := 0.) -> void:
	var m := MeshInstance3D.new(); var cy := CylinderMesh.new(); var l := a.distance_to(b); cy.top_radius = wide * thin; cy.bottom_radius = wide; cy.height = l; cy.cap_top = false; cy.cap_bottom = false; cy.radial_segments = 20; cy.rings = 1; m.mesh = cy
	var mt := ShaderMaterial.new(); mt.shader = load("res://shaders/realmbeam.gdshader"); mt.set_shader_parameter("tint", c); mt.set_shader_parameter("len", l); mt.set_shader_parameter("wide", wide); mt.set_shader_parameter("soft", soft); m.material_override = mt; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; r.node.add_child(m)
	var y := (b - a).normalized(); var x := y.cross(Vector3.FORWARD if absf(y.y) > .9 else Vector3.UP).normalized(); m.transform = Transform3D(Basis(x, y, x.cross(y)), (a + b) * .5); m.extra_cull_margin = 50.; r.beams.append(m)
func water(x: float, z: float) -> float: # how high the water stands in the canals of a realm; nothing where there is none
	if nearest < 0 or nearest >= at.size(): return -1e6
	var q: Dictionary = at[nearest]; if not q.has("rings") or q.rings.is_empty(): return -1e6
	var l := Vector2(x + org.x - q.x, z + org.y - q.z).length()
	for v: Array in q.rings: if absf(l - v[0]) < v[1] + .6: return q.y - 1.35
	return -1e6
func rings_(r: Dictionary, q: Dictionary) -> void: # and the water itself: one band for each
	for v: Array in q.rings:
		var n := 160; var P := PackedVector3Array(); var N_ := PackedVector3Array(); var I := PackedInt32Array()
		for i in n + 1: var a := i * TAU / n; for s: float in [-1., 1.]: P.append(Vector3(sin(a), 0, cos(a)) * (v[0] + s * v[1])); N_.append(Vector3.UP)
		for i in n: I.append_array([i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2])
		var A := []; A.resize(Mesh.ARRAY_MAX); A[Mesh.ARRAY_VERTEX] = P; A[Mesh.ARRAY_NORMAL] = N_; A[Mesh.ARRAY_INDEX] = I; var me := ArrayMesh.new(); me.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A)
		var m := MeshInstance3D.new(); m.mesh = me; var mt := ShaderMaterial.new(); mt.shader = load("res://shaders/cavewater.gdshader"); mt.set_shader_parameter("look", 4); mt.set_shader_parameter("deep", Color(.03, .13, .17)); mt.set_shader_parameter("glow", Color(.96, .74, .56)); m.material_override = mt; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.position = Vector3(0, q.y - 1.35, 0); m.visibility_range_end = 2600.; r.node.add_child(m); r.beams.append(m)
func _light(i: int) -> void:
	var q: Dictionary = at[i]; var r: Dictionary = R[i]; var y: float = q.y
	match String(q.id):
		"acres":
			beam(r, Vector3(0, y + 2, 0), Vector3(0, y + 240, 0), 9., Color(.72, .42, 1.), 1.); beam(r, Vector3(0, y + 530, 0), Vector3(0, y + 2600, 0), 7., Color(.5, .8, 1.), 3.)
			for p: Dictionary in q.parts: for e: Array in p.put: if e[0] == "rl_void_pylon":
				var g := w.height(e[1] - org.x, e[2] - org.y); var t := Vector3(e[1] - q.x, g + 66. * e[4], e[2] - q.z); var c := Vector3(0, y + 318., 0); beam(r, t, c + (t - c).normalized() * 40., 2.6, Color(.86, .5, 1.), .8)
		"sun": beam(r, Vector3(0, y + 205, 0), Vector3(0, y + 2600, 0), 11., Color(1., .78, .36), 2.2); beam(r, Vector3(0, y + 205, 0), Vector3(0, y + 1600, 0), 4., Color(1., .92, .70), 2.)
		"tide": rings_(r, q); beam(r, Vector3(0, y + 224, 0), Vector3(0, y + 2200, 0), 5., Color(.78, .55, 1.), 3.)
		"crown": beam(r, Vector3(0, y + 372, 0), Vector3(0, y + 2900, 0), 10., Color(.42, .86, 1.), 7.); beam(r, Vector3(0, y + 372, 0), Vector3(0, y + 1900, 0), 3.5, Color(.8, .97, 1.), 2.)
		"bough": for k in 7: var a := k * TAU / 7. + .3; beam(r, Vector3(sin(a) * 120., y - 4, cos(a) * 120.), Vector3(sin(a + .5) * 62., y + 330., cos(a + .5) * 62.), 26., Color(.42, .58, 1.), .8, .075)
var folk_of := -1; var asked := []
func _souls(q: Dictionary, o: Vector2) -> Array: # who is out walking, and on which rounds: worked out to one side, in the form People.guests wants it
	var r := RandomNumberGenerator.new(); r.seed = hash(q.id); var rows := []; var out := []; var who: Array = Towns.OWN[q.who]; var Q: Array = Towns.LOOKS[q.who]
	for L: Array in q.live:
		if rows.size() >= People.GROW: break
		var P: Array = L[0]; var ds := PackedFloat32Array([0.]); for i in P.size(): var b: Array = P[(i + 1) % P.size()]; ds.append(ds[i] + Vector2(P[i][0], P[i][1]).distance_to(Vector2(b[0], b[1])))
		var tot := ds[ds.size() - 1]; var row := PackedFloat32Array(); var k := 0; var lo := Vector2(1e9, 1e9); var hi := -lo
		for i in People.GW:
			var at_ := tot * i / People.GW
			while ds[k + 1] < at_: k += 1
			var a: Array = P[k]; var b: Array = P[(k + 1) % P.size()]; var f := (at_ - ds[k]) / maxf(ds[k + 1] - ds[k], .01); var v := Vector2(lerpf(a[0], b[0], f) - o.x, lerpf(a[1], b[1], f) - o.y)
			row.append_array([v.x, lerpf(a[2], b[2], f) if a.size() > 2 and b.size() > 2 else w.land.height(v.x, v.y) + .02, v.y, 1.]); lo = lo.min(v); hi = hi.max(v)
		var at_row := rows.size(); rows.append(row); var c := (lo + hi) * .5; var wd := (hi - lo).length() * .5; var n := int(L[1])
		for i in n:
			if out.size() >= People.GMAX: break
			var m: int = who[r.randi() % who.size()]; var fwd := 1. if r.randf() < .5 else -1.
			out.append([m, c.x, c.y, wd, at_row, fwd * r.randf_range(1., 1.4), 0., 0., tot, .6 * r.randf_range(.3, 1.), 0., 0., tot * (i + r.randf() * .8) / n, r.randf_range(.9, 1.05), r.randf(), 0., People.pack(Q[0][r.randi() % 4]), People.pack(Q[1][r.randi() % 3]), People.pack(Towns.HAIR[r.randi() % 8]), People.pack(Towns.SKIN[r.randi() % 8]), 1., q.y, 0., 0., 0.])
	return [rows, out]
func _people(i: int, l: float) -> void:
	if w.folk == null: return
	if folk_of >= 0 and (folk_of != i or l > 2000.): w.folk.guests(People.GS - 1, [], [], Vector3.ZERO); folk_of = -1
	if asked.size() and WorkerThreadPool.is_task_completed(asked[0]):
		WorkerThreadPool.wait_for_task_completion(asked[0]); var S: Variant = asked[1][0]
		if asked[2] == org and asked[3] == i and l < 2000.: folk_of = i; w.folk.guests(People.GS - 1, S[0], S[1], Vector3(at[i].x - org.x, 0, at[i].z - org.y), 1200.)
		asked = []
	elif asked.is_empty() and folk_of < 0 and l < 1700. and at[i].get("who", "") != "" and w.land.reads(at[i].x, at[i].z, 900.):
		var out := [null]; var o := org; asked = [WorkerThreadPool.add_task(func(): out[0] = _souls(at[i], o)), out, org, i]
func update(d: float) -> void:
	clock += d
	if nearest >= 0 and main.env.beyond.is_empty() and AIR.has(at[nearest].id):
		var l := Vector2(ground.x - pl.cam.global_position.x, ground.y - pl.cam.global_position.z).length(); main.env.realm = smoothstep(ground.z * 1.9, ground.z * .8, l); main.env.realm_m = AIR[at[nearest].id]
	else: main.env.realm = 0.
	for q: Array in moving:
		var h: Node3D = q[0]; var t: float = clock + q[3]
		if q[2] == 1: h.position = q[1] + Vector3(0, 3.2 * sin(t * .16), 0)
		else: h.position = q[1] + Vector3(3. * sin(t * .07), 4.5 * sin(t * .11), 3. * cos(t * .083)); h.basis = Basis(Vector3.UP, t * .012) * q[4]
	tick -= d; if tick > 0. and not (w.land and w.land.org != org): return
	tick = .12; visible = w.land != null and main.env.beyond.is_empty(); if not visible or at.is_empty(): return
	if R.is_empty(): R.resize(at.size())
	if org != w.land.org:
		org = w.land.org
		for i in R.size(): if R[i]: R[i].node.position = Vector3(at[i].x - org.x, 0, at[i].z - org.y); for p: Array in R[i].put: _dark(p)
	var nb := -1; var nl := 1e12
	for i in at.size(): var l2 := Vector2(at[i].x - org.x - pl.cam.global_position.x, at[i].z - org.y - pl.cam.global_position.z).length(); if l2 < nl: nl = l2; nb = i
	var g_ := Vector4(at[nb].x - org.x, at[nb].z - org.y, at[nb].reach, at[nb].ground); nearest = nb; if g_ != ground: ground = g_; RenderingServer.global_shader_parameter_set("realm_v", g_)
	var eye: Vector3 = pl.cam.global_position if pl.cam_free else pl.global_position
	for i in at.size():
		var q: Dictionary = at[i]; var l := Vector2(q.x - org.x - eye.x, q.z - org.y - eye.z).length()
		if R[i] == null: # read in the background, and then set up
			if l > SEEN + 4000.: continue
			var all_ := true; var took := false; var names := {}; for e: Array in q.far: names[e[0]] = true
			for n: String in names: # all asked for at once, and taken up one at a time
				if w.lib.has(n): continue
				all_ = false; var st := ResourceLoader.load_threaded_get_status(_path(n))
				if st == ResourceLoader.THREAD_LOAD_INVALID_RESOURCE: ResourceLoader.load_threaded_request(_path(n))
				elif st != ResourceLoader.THREAD_LOAD_IN_PROGRESS and (not took or l < 3000.): took = true; Greats.model(w, n)
			if all_: _raise(i); R[i].node.position = Vector3(q.x - org.x, 0, q.z - org.y)
			continue
		if l > SEEN + 9000.:
			for p: Array in R[i].put: _dark(p)
			moving = moving.filter(func(v): return not R[i].node.is_ancestor_of(v[0])); R[i].node.queue_free(); R[i] = null; continue
		if R[i].beams.is_empty() and l < 4000. and w.land.reads(q.x, q.z, 700.): _light(i)
		if l > 4200.: continue
		var n := 0
		for p: Array in R[i].put:
			var far_: float = p[0].global_position.distance_to(eye); var reach: float = p[5] + 120.
			if p[1] == null and far_ < reach and n < 3: _close(p, p[0].global_transform); n += 1
			elif p[1] and far_ > reach + 160.: _dark(p)
		if i == nearest: _people(i, l)
		if l < 620. and not pl.cam_free and eye.y < q.y + 700.: _here(i)
func _here(i: int) -> void: # you have come
	for k in Finds.all.size():
		if Finds.all[k][0] != "realm" or int(Finds.all[k][1]) != i or Finds.seen.has(k): continue
		Finds.seen[k] = true; main.ui._save(); main.ui.announce(at[i].name, at[i].sub, 60); main.ui.look_t = 9.; Skills.gain("find", 300.); Fx.sound(main.ui, "discover", -4.); if main.ui.chart_o: main.ui.chart_o.queue_redraw()
