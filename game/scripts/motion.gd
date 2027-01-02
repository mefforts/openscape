class_name Motion extends Node3D
## Things too big to be alive that move all the same: light and rubble going round the ring, and the storm over the throne
const MID := Vector3(190, -70, -705) # the ring: middle, radius and the way it lies (RING_A, RING_B and the ring's lines in tools/layout.py)
const DIR := Vector3(.92151, 0, .38828)
const RAD := 965.8
const GAPS := [[.985, 1.445], [2.05, 2.31]] # where it is broken, as angles
const EYE := Vector3(-5844, 0, 150) # the throne
const CLOUD := 1650.
var w: World
var flow: ShaderMaterial
var env
var rubble := [] # [multimesh, node, data, middle, reach]
var next := 2.
var clock := 0.
const CONE := Vector3(-7044, 0, -560) # the great cone of the burning country (KILN in tools/common.py)
const BEAT := 40. # seconds from one eruption to the next, also in ash.gdshader and fountain.gdshader
var plume: Array[MultiMeshInstance3D] = []
var blew := -1
var bolts: Array[MeshInstance3D] = [] # drawn once, 1100 m tall, then stretched and turned: making one takes longer than a frame should
var bolt_i := 0
var hold := false # for pictures: the bolt stays
var crack := Vector4.ZERO
# the pod: out through the arch, down over the forest and Larkspur, back across the city and the canyon
const ROUND := [[190, 520, -705], [-43, 440, -153], [-330, 345, 330], [-120, 300, 830], [480, 335, 860], [1010, 430, 380], [1210, 520, -480], [900, 660, -1050], [560, 720, -1290], [360, 655, -1110]]
const POD := [[2.3, 0., 0., 0., 0.], [1.15, 235., 125., 30., 2.1], [.74, 80., -118., -38., 4.4], [.60, 330., 28., -48., 1.2]] # size, how far behind, to the side, above, its own time
var way: PackedVector3Array # the round, a point every 10 m
var whales := []
var walker: Wader
var voice: AudioStreamPlayer3D
var sing := 6.
const DEEP := [[-60, 1950, 1.5], [720, 1790, 2.4], [950, 1415, 1.6], [-1190, 1370, .7], [-1900, 520, -.4], [1830, -420, 3.3]] # deep water in sight of a shore: x, z, which way it heads
const ROUTINE := 64. # one round of the sea-whale: three breaths, a dive, and then all of it out of the water at once
var leaper := [] # [mesh, material, spray up, spray down, breath]
var lair := 0
var quarrel # what goes on in the middle of the Forsworn Span
var leapt := -1.

func at_ring(t: float) -> Vector3: return MID - DIR * cos(t) * RAD + Vector3.UP * sin(t) * RAD

func setup(world: World, e) -> void:
	w = world; env = e; var mt := ShaderMaterial.new(); mt.shader = load("res://shaders/current.gdshader"); flow = mt
	walker = Wader.new(); add_child(walker); walker.setup(w); _bolts(); _cone(); _wisps(); _pylons(); _drift(); _desert(); _pod(); _lone(); var side := DIR.cross(Vector3.UP).normalized(); var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in 5: # each stream winds round the ring from one foot to the other
		var pts := PackedVector3Array(); var r0: float = [47., 58., 52., 72., 64.][k]; var turns: float = [5., -4., 7., 3., -6.][k]
		for i in 321:
			var t := PI * (.01 + .98 * i / 320.); var a := t * turns + k * 1.3; var out := -DIR * cos(t) + Vector3.UP * sin(t)
			pts.append(at_ring(t) + (out * sin(a) * .72 + side * cos(a)) * (r0 + 8. * sin(t * 9. + k)))
		_strip(st, pts, [6.5, 5.5, 4.6, 4., 5.][k], k * .213, Color(1., .62, .22, 0.) if k % 2 == 0 else Color(.35, .82, 1., 0.), 1. if k % 2 == 0 else -1.)
	for g in GAPS: # it still tries to close
		for k in 5:
			var a: Vector3 = at_ring(g[0]) + side * (k - 2) * 9.; var b: Vector3 = at_ring(g[1]) + side * (2 - k) * 7.; var m: Vector3 = at_ring((g[0] + g[1]) * .5) + Vector3.UP * (k % 3 - 1) * 26.; var pts := PackedVector3Array()
			for i in 41: var u := i / 40.; pts.append(a * (1. - u) * (1. - u) + (m * 2. - (a + b) * .5) * 2. * u * (1. - u) + b * u * u)
			_strip(st, pts, 1., k * .173 + g[0], Color(.55, .88, 1., 1.), 0.)
	var th := SurfaceTool.new(); th.begin(Mesh.PRIMITIVE_TRIANGLES); var foot := EYE + Vector3.UP * (world.first("vl_throne").origin.y + 6.)
	for k in 6: # what the throne sends up into the storm climbs round the beam, and opens like a hand at the top
		var pts := PackedVector3Array(); var turn: float = (1. if k % 2 == 0 else -1.) * [9., 7., 11., 5., 8., 6.][k]
		for i in 161: var u := i / 160.; var a: float = u * turn * 3. + k * 1.05; var ra := 9. + 20. * sin(u * PI) + 190. * pow(u, 5.); pts.append(foot + Vector3(cos(a) * ra, 1010. * u, sin(a) * ra))
		_strip(th, pts, [3.4, 2.2, 2.8, 1.8, 2.4, 2.][k], k * .167, Color(.34, 1., .12, 0.), 1.)
	var tm := MeshInstance3D.new(); tm.mesh = th.commit(); tm.material_override = ShaderMaterial.new(); tm.material_override.shader = mt.shader; tm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; tm.extra_cull_margin = 60.; add_child(tm)
	var mi := MeshInstance3D.new(); mi.mesh = st.commit(); mi.material_override = mt; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.extra_cull_margin = 60.; add_child(mi)
	quarrel = preload("res://scripts/quarrel.gd").new(); add_child(quarrel); quarrel.setup(self)
	var r := RandomNumberGenerator.new(); r.seed = 7; var d := []
	for i in 110: d.append([r.randf() * PI, r.randf_range(.0014, .006) * (1. if r.randf() < .5 else -1.), r.randf() * TAU, r.randf_range(.05, .16) * (1. if r.randf() < .8 else -1.), r.randf_range(52., 125.), .16 + .62 * pow(r.randf(), 2.6), Vector3(r.randfn(), r.randfn(), r.randfn()).normalized(), r.randf_range(-.35, .35)])
	_heap("ring_shard", d, MID + Vector3.UP * RAD * .5, 4200., AABB(MID - Vector3(1200, 200, 1200), Vector3(2400, 1400, 2400)))
	d = []
	for i in 120: var q := pow(r.randf(), .7); d.append([r.randf() * TAU, 9.5 / (60. + q * 420.) * r.randf_range(.8, 1.2), lerpf(60., 480., q), r.randf_range(110., 330.) + q * 260., r.randf() * TAU, .10 + .55 * pow(r.randf(), 2.6), Vector3(r.randfn(), r.randfn(), r.randfn()).normalized(), r.randf_range(-.5, .5)])
	_heap("vl_float_0", d, EYE + Vector3.UP * 300., 3000., AABB(EYE - Vector3(560, -60, 560), Vector3(1120, 760, 1120)))

func _bolts() -> void:
	var mt := StandardMaterial3D.new(); mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mt.albedo_color = Color(2.6, 8., 1.6); mt.cull_mode = BaseMaterial3D.CULL_DISABLED; mt.disable_fog = true
	for i in 9:
		var im := ImmediateMesh.new(); im.surface_begin(Mesh.PRIMITIVE_TRIANGLES, mt); env._bolt(im, Vector3.ZERO, Vector3.UP * 1100., 1.5, 3); im.surface_end()
		var mi := MeshInstance3D.new(); mi.mesh = im; mi.visible = false; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi); bolts.append(mi)

func _strip(st: SurfaceTool, p: PackedVector3Array, wd: float, ph: float, c: Color, way: float) -> void:
	var L := PackedFloat32Array([0.]); for i in range(1, p.size()): L.append(L[-1] + p[i].distance_to(p[i - 1]))
	for i in p.size() - 1:
		for q in [[0, -1.], [0, 1.], [1, 1.], [0, -1.], [1, 1.], [1, -1.]]:
			var j: int = i + q[0]; st.set_color(c); st.set_normal((p[mini(j + 1, p.size() - 1)] - p[maxi(j - 1, 0)]).normalized())
			st.set_uv(Vector2(q[1], float(j) / (p.size() - 1) if way == 0. else L[j] * way * 3034. / L[-1])); st.set_uv2(Vector2(wd, ph)); st.add_vertex(p[j])

func _heap(model: String, d: Array, mid: Vector3, reach: float, box: AABB) -> void:
	var e := w.load_asset(model); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = e.far if e.far else e.mesh; mm.instance_count = d.size()
	var n := MultiMeshInstance3D.new(); n.multimesh = mm; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.custom_aabb = box; add_child(n); rubble.append([mm, n, d, mid, reach])

func _h(n: float) -> float: return fposmod(sin(n) * 43758.5453, 1.)
func blast(t: float) -> float: var c := floorf(t / BEAT); var p := t - c * BEAT; return smoothstep(0., .7, p) * exp(-p * .17) * (.65 + .35 * _h(c * 7.1))

var wisps: Array[MultiMeshInstance3D] = []
func _wisps() -> void:
	for q in [["elder", 110, Vector4(5., 15., 34., 1.6), Color(1., .56, .16), .17, 20., 420., .7], ["ice_shrine", 80, Vector4(2.2, 7., 26., 2.6), Color(.16, .60, 1.), .13, 13., 300., 1.]]:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; var qm := QuadMesh.new(); qm.size = Vector2(2, 2); mm.mesh = qm; mm.instance_count = q[1]; for i in int(q[1]): mm.set_instance_transform(i, Transform3D())
		var n := MultiMeshInstance3D.new(); n.multimesh = mm; var mt := ShaderMaterial.new(); mt.shader = load("res://shaders/wisp.gdshader"); mt.set_shader_parameter("shape", q[2]); mt.set_shader_parameter("tint", Vector3(q[3].r, q[3].g, q[3].b)); mt.set_shader_parameter("size", q[4]); mt.set_shader_parameter("life", q[5]); mt.set_shader_parameter("reach", q[6]); mt.set_shader_parameter("day", q[7])
		n.material_override = mt; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.custom_aabb = AABB(Vector3(-24, -2, -24), Vector3(48, 44, 48)); n.visibility_range_end = q[6]; add_child(n); n.position = w.first(q[0]).origin + Vector3.UP * .6; wisps.append(n)

func _pylons() -> void: # what they were told to hold leaps from each to the next
	var at: Array[Vector3] = []
	for g in w.groups:
		if w.assets[int(g[0])].name == "vl_pylon": for i in int(g[2]): at.append(w.xform(int(g[1]) + i) * Vector3(0, 11.4, 0))
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var n := 0
	for i in at.size(): for j in range(i + 1, at.size()):
		if at[i].distance_to(at[j]) > 40.: continue
		for k in 2:
			var pts := PackedVector3Array(); for c in 25: var u := c / 24.; pts.append(at[i].lerp(at[j], u) + Vector3.DOWN * sin(u * PI) * (1.5 + k))
			_strip(st, pts, .07, n * .137 + k * .31, Color(.45, 1., .14, 1.), 0.); n += 1
	if n == 0: return
	var mi := MeshInstance3D.new(); mi.mesh = st.commit(); mi.material_override = ShaderMaterial.new(); mi.material_override.shader = load("res://shaders/current.gdshader"); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.extra_cull_margin = 8.; add_child(mi)

func _quads(shader: String, n: int, box: AABB) -> MultiMeshInstance3D: # n soft squares that the shader puts where they belong
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; var qm := QuadMesh.new(); qm.size = Vector2(2, 2); mm.mesh = qm; mm.instance_count = n
	for i in n: mm.set_instance_transform(i, Transform3D())
	var m := MultiMeshInstance3D.new(); m.multimesh = mm; var mt := ShaderMaterial.new(); mt.shader = load("res://shaders/%s.gdshader" % shader); m.material_override = mt; m.custom_aabb = box; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(m); return m

var spin: MultiMeshInstance3D
func _drift() -> void: # the high crests smoke with snow; tools/layout.py finds them
	var c: Array = JSON.parse_string(FileAccess.get_file_as_string("res://world/crests.json")); var box := AABB(Vector3(c[0][0], c[0][1], c[0][2]), Vector3.ZERO)
	for p in c: box = box.expand(Vector3(p[0], p[1], p[2]))
	spin = _quads("spindrift", c.size() * 8, box.grow(330.))
	for i in c.size(): for k in 8: spin.multimesh.set_instance_transform(i * 8 + k, Transform3D(Basis(), Vector3(c[i][0], c[i][1], c[i][2])))

const DRY := Vector3(980, 0, -780) # canyon country, and how far it runs
const WIND := Vector3(-.949, 0, .316)
var devils := [] # [node, where, heading, age, span, tall]
var weeds: MultiMeshInstance3D
var weed := [] # [where, speed, spin axis, turned, size, bounce]
func _desert() -> void:
	for i in 3: var n := _quads("devil", 150, AABB(Vector3(-30, -3, -30), Vector3(60, 75, 60))); n.visible = false; devils.append([n, Vector3.ZERO, 0., 1., 0., 30.])
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = w.load_asset("tumble").mesh; mm.instance_count = 16; weeds = MultiMeshInstance3D.new(); weeds.multimesh = mm; weeds.custom_aabb = AABB(Vector3(-140, -90, -140), Vector3(280, 180, 280)); add_child(weeds)
	for i in 16: weed.append([Vector3(INF, 0, 0), randf_range(3.2, 7.5), Vector3(WIND.z, 0, -WIND.x), 0., randf_range(.75, 1.5), randf() * 9.])

func dance(at: Vector3, tall: float) -> void: var q: Array = devils[0]; q[1] = at; q[2] = .6; q[3] = 5.; q[4] = 60.; q[5] = tall; q[0].visible = true ## one dust devil, there, now

func _dry(p: Vector3) -> bool: return env.region_at(p) == "Embermesa"

func _roll(d: float, eye: Vector3) -> void:
	var on := Vector2(eye.x - DRY.x, eye.z - DRY.z).length() < 900. and _dry(eye); weeds.visible = on; spin.visible = eye.z < 2600. and eye.x > -5000.; spin.material_override.set_shader_parameter("clock", clock)
	for q in devils:
		q[3] += d
		if q[3] > q[4]:
			q[0].visible = false
			if not on or randf() > d * .16 + float(d == 0.): continue
			var a := randf() * TAU; var p := eye + Vector3(cos(a), 0, sin(a)) * randf_range(60., 210.)
			if not _dry(p) or w.normal(p.x, p.z).y < .93: continue
			q[1] = p; q[2] = randf() * TAU; q[3] = 0.; q[4] = randf_range(26., 48.); q[5] = randf_range(17., 44.); q[0].visible = true
		q[2] += sin(clock * .31 + q[5]) * d * .5; var go := (Vector3(cos(q[2]), 0, sin(q[2])) + WIND * .8) * 3.4; q[1] += go * d; q[1].y = w.height(q[1].x, q[1].z); q[0].position = q[1]
		if w.normal(q[1].x, q[1].z).y < .80: q[4] = minf(q[4], q[3] + 3.)
		var m: ShaderMaterial = q[0].material_override; m.set_shader_parameter("clock", clock + q[5]); m.set_shader_parameter("tall", q[5]); m.set_shader_parameter("life", smoothstep(0., 4., q[3]) * smoothstep(q[4], q[4] - 5., q[3]) if d > 0. else 1.); m.set_shader_parameter("lean", Vector2(go.x, go.z) * 1.2)
	if not on: return
	weeds.position = eye; var gust := .45 + .55 * smoothstep(-.3, .8, sin(clock * .23) + .4 * sin(clock * .61))
	for i in weed.size():
		var q: Array = weed[i]; var p: Vector3 = q[0]; var far_ := INF if p.x == INF else Vector2(p.x - eye.x, p.z - eye.z).length()
		if far_ > 130.:
			var b := randf_range(-1.2, 1.2); var s := randf_range(35., 120.) if p.x != INF else randf_range(-100., 115.); p = eye - WIND.rotated(Vector3.UP, b) * s; if not _dry(p): weeds.multimesh.set_instance_transform(i, Transform3D(Basis().scaled(Vector3.ONE * .0001), Vector3.ZERO)); continue
		var n := w.normal(p.x, p.z); var v: Vector3 = (WIND.rotated(Vector3.UP, sin(clock * .4 + i) * .35) * q[1] * gust + Vector3(n.x, 0, n.z) * 5.); p += v * d; var r: float = .43 * q[4]; q[3] += v.length() / r * d; var hop := absf(sin(q[3] * .5 + q[5])); hop = hop * hop * (.10 + .55 * _h(floorf((q[3] * .5 + q[5]) / PI) + i * 3.1)) * gust
		p.y = w.height(p.x, p.z) + r * .9 + hop; q[0] = p; var ax := Vector3.UP.cross(v).normalized(); weeds.multimesh.set_instance_transform(i, Transform3D((Basis(ax if ax != Vector3.ZERO else Vector3.RIGHT, q[3]) * Basis(Vector3.UP, i * 1.7)).scaled(Vector3.ONE * q[4]), p - eye))

func _pod() -> void:
	var c := Curve3D.new(); c.bake_interval = 4.; var n := ROUND.size()
	for i in n + 1: var a: Array = ROUND[(i - 1 + n) % n]; var b: Array = ROUND[i % n]; var e: Array = ROUND[(i + 1) % n]; var tn := (Vector3(e[0], e[1], e[2]) - Vector3(a[0], a[1], a[2])) / 6.; c.add_point(Vector3(b[0], b[1], b[2]), -tn, tn)
	var L := c.get_baked_length(); var m := int(L / 10.); for i in m: way.append(c.sample_baked(i * L / m, true))
	for q in POD:
		var mi := MeshInstance3D.new(); mi.mesh = w.load_asset("skywhale").mesh; var mt := ShaderMaterial.new(); mt.shader = load("res://shaders/leviathan.gdshader"); mt.set_shader_parameter("seed", q[4]); mt.set_shader_parameter("beat", .62 / sqrt(q[0])); mi.material_override = mt; mi.custom_aabb = AABB(Vector3(-52, -30, -55), Vector3(104, 60, 115)); mi.visibility_range_end = 4200.; add_child(mi); whales.append([mi, mt, 0.])
	voice = AudioStreamPlayer3D.new(); voice.stream = load("res://audio/song.wav"); voice.unit_size = 150.; voice.max_distance = 1900.; voice.volume_db = -3.; add_child(voice)
func along(s: float) -> Vector3: var u := fposmod(s / 10., way.size()); var i := int(u); return way[i].lerp(way[(i + 1) % way.size()], u - i)
var lean := 0. # how hard the one last placed is turning
func place(k: int, at: float) -> Transform3D: # where whale k is at a given moment, without its size
	var q: Array = POD[k]; var s: float = at * 16. - q[1] + 9000. + 14. * sin(at * .05 + q[4]); var p := along(s); var f := (along(s + 30.) - along(s - 30.)).normalized(); var f2 := (along(s + 90.) - along(s + 30.)).normalized(); var x := f.cross(Vector3.UP).normalized(); lean = f.cross(f2).y / 60.
	p += x * (float(q[2]) + 16. * sin(at * .031 + q[4] * 2.)) + Vector3.UP * (float(q[3]) + 13. * sin(at * .043 + q[4])); var up := (Vector3.UP + x * -clampf(lean * 260., -.5, .5)).normalized()
	return Transform3D(Basis(f.cross(up).normalized(), up.slide(f).normalized(), -f).orthonormalized(), p)
const HIDE := [[5.47, 3.09, -1.08, 0.0], [6.59, 3.95, -0.83, 0.0], [7.39, 4.66, -0.62, 0.04], [7.95, 5.25, -0.45, 0.08], [8.43, 5.8, -0.29, 0.12], [8.8, 6.27, -0.14, 0.17], [9.07, 6.66, -0.01, 0.21], [9.32, 7.04, 0.11, 0.25], [9.56, 7.39, 0.23, 0.29], [9.7, 7.64, 0.32, 0.33], [9.75, 7.79, 0.38, 0.38], [9.79, 7.92, 0.44, 0.42], [9.83, 8.05, 0.49, 0.46], [9.86, 8.17, 0.54, 0.5], [9.85, 8.24, 0.59, 0.53], [9.75, 8.21, 0.62, 0.55], [9.6, 8.13, 0.63, 0.58], [9.45, 8.05, 0.65, 0.61], [9.3, 7.97, 0.67, 0.63], [9.15, 7.88, 0.68, 0.66], [8.97, 7.77, 0.7, 0.69], [8.74, 7.6, 0.73, 0.71], [8.48, 7.4, 0.76, 0.74], [8.22, 7.2, 0.79, 0.77], [7.95, 7.0, 0.82, 0.79], [7.69, 6.8, 0.85, 0.82], [7.42, 6.59, 0.88, 0.85], [7.12, 6.36, 0.92, 0.87], [6.77, 6.1, 0.95, 0.9], [6.42, 5.83, 0.98, 0.86], [6.07, 5.57, 1.02, 0.82], [5.73, 5.3, 1.05, 0.78], [5.38, 5.03, 1.08, 0.74], [5.03, 4.77, 1.12, 0.7], [4.68, 4.52, 1.15, 0.66], [4.34, 4.26, 1.19, 0.62], [3.99, 4.01, 1.23, 0.58], [3.65, 3.75, 1.26, 0.54], [3.32, 3.5, 1.3, 0.5], [3.01, 3.26, 1.32, 0.46], [2.72, 3.01, 1.34, 0.42], [2.43, 2.77, 1.37, 0.38]] # every 2 units from 46 ahead of the middle: half width, half height, middle height, spine (from tools/leviathan.py)
## the back of the whale under p, if there is one: [which, how high its hide is there]. The same bending as shaders/leviathan.gdshader.
func deck(p: Vector3, reach := 14.) -> Array:
	var up := walker.ground(p); if up.size(): return [4, up[0]]
	for k in whales.size():
		var tf: Transform3D = whales[k][0].transform; if absf(p.y - tf.origin.y) > 60. or p.distance_squared_to(tf.origin) > 16000.: continue
		var l := tf.affine_inverse() * p; var u := (l.z + 46.) * .5; if u < 0. or u > HIDE.size() - 1.01: continue
		var i := int(u); var a: Array = HIDE[i]; var b: Array = HIDE[i + 1]; var x: float = (l.x - whales[k][2] * l.z * l.z * .5) / lerpf(a[0], b[0], u - i); if absf(x) > .84: continue
		var t: float = clock * .62 / sqrt(float(POD[k][0])) + POD[k][4]; var s := sqrt(1. - x * x); var wave := lerpf(.5, 8.5, pow((l.z + 50.) * .01, 2.2)) * sin(t - l.z * .045) - .5 * sin(t + 2.2)
		var y: float = (tf * Vector3(l.x, lerpf(a[2], b[2], u - i) + lerpf(a[1], b[1], u - i) * s + lerpf(a[3], b[3], u - i) * pow(s, 24.) + wave, l.z)).y
		if p.y > y - 3. and p.y < y + reach: return [k, y]
	return []
func carrier(k: int) -> Transform3D: return walker.tf if k == 4 else whales[k][0].transform.orthonormalized() # whatever you are standing on
func drift(k: int) -> Vector3: return walker.dir(walker.s) * Wader.PACE if k == 4 else (place(k, clock + .1).origin - place(k, clock - .1).origin) * 5. # metres a second
func _swim(d: float) -> void:
	for k in whales.size():
		var g: float = POD[k][0]; var tf := place(k, clock); whales[k][0].transform = Transform3D(tf.basis.scaled(Vector3.ONE * g), tf.origin); whales[k][1].set_shader_parameter("clock", clock); whales[k][2] = clampf(lean * g, -.004, .004); whales[k][1].set_shader_parameter("turn", whales[k][2])
	voice.global_position = whales[0][0].position; sing -= d
	if sing < 0.: sing = randf_range(17., 38.); voice.pitch_scale = randf_range(.82, 1.12); if not hold and voice.is_inside_tree(): voice.play()

func _lone() -> void:
	var mi := MeshInstance3D.new(); mi.mesh = w.load_asset("seawhale").mesh; var mt := ShaderMaterial.new(); mt.shader = load("res://shaders/leviathan.gdshader"); mt.set_shader_parameter("beat", 1.5); mt.set_shader_parameter("wet", 1.); mi.material_override = mt; mi.custom_aabb = AABB(Vector3(-52, -30, -55), Vector3(104, 60, 115)); mi.visible = false; add_child(mi); leaper = [mi, mt]
	for q in [{n = 420, size = 4.4, speed = 22., spread = 34., life = 3.2, box = Vector3(6, .5, 6), grow = 1.5}, {n = 620, size = 6., speed = 27., spread = 58., life = 3.8, box = Vector3(13, .5, 8), grow = 1.5}, {n = 120, size = 1.8, speed = 15., spread = 8., life = 2.6, box = Vector3(.5, .2, .5), grow = 2.6}]:
		q.col = Color(2., 2.15, 2.3, .6); q.col2 = Color(1.7, 1.85, 2., .42); q.keep = true; q.scaled = true; q.kind = "spray"; q.slow = .08 if q.n > 200 else .5; q.grav = Vector3(0, -9.8, 0) if q.n > 200 else Vector3(1.2, -2.5, .4); var p := Fx.burst(self, Vector3(0, -90, 0), q); p.visibility_aabb = AABB(Vector3(-90, -20, -90), Vector3(180, 110, 180)); leaper.append(p)
func _spray(k: int, at: Vector3) -> void: var p: GPUParticles3D = leaper[k]; p.global_position = at; p.restart()
func _leap(eye: Vector3) -> void:
	var t := fposmod(clock, ROUTINE); var was := leapt; leapt = t; var mi: MeshInstance3D = leaper[0]
	if was < 0.: was = t
	if t <= was: # a new round: the deep place nearest whoever is watching
		var best := INF; for i in DEEP.size(): var e := Vector2(DEEP[i][0] - eye.x, DEEP[i][1] - eye.z).length(); if e < best and Vector2(DEEP[i][0] - walker.at(walker.s + 300.).x, DEEP[i][1] - walker.at(walker.s + 300.).z).length() > 420.: best = e; lair = i # not where the Sleepwalker is about to tread
	var q: Array = DEEP[lair]; var mid := Vector3(q[0], 0, q[1]); var f := Vector3(sin(q[2]), 0, cos(q[2])).rotated(Vector3.UP, .5 * floorf(clock / ROUTINE)); mi.visible = Vector2(eye.x - q[0], eye.z - q[1]).length() < 1700.
	if not mi.visible: return
	var p := mid; var pitch := 0.; var roll := 0.; var hit := func(at: float) -> bool: return was < at and t >= at
	if t < 46.:
		var u := fposmod(t, 14.) / 14.; p += f * (-150. + t * 3.6); p.y = -9.5 + 8.2 * pow(maxf(sin(u * PI), 0.), 3.); pitch = cos(u * PI) * .26 * sin(u * PI)
		if hit.call(6.4) or hit.call(20.4) or hit.call(34.4): _spray(4, p + f * 17. + Vector3.UP * 2.5); _splash(.8, -10., eye, p)
	else:
		var v := t - 52.; p += f * (22. + v * 8.5); p.y = -26. + 27.6 * v - 4.9 * v * v; if v < 0. or p.y < -30.: p.y = -30.
		pitch = clampf(atan2(27.6 - 9.8 * v, 12.), -1.0, 1.15) if v > 0. else 1.15; roll = smoothstep(1.2, 4.6, v) * 1.5
		if hit.call(52.7): _spray(2, Vector3(p.x, .3, p.z) + f * 6.); _splash(.55, -4., eye, p)
		if hit.call(56.5): _spray(3, Vector3(p.x, .3, p.z) + f * 5.); _splash(.36, 5., eye, p)
	var b := Basis(Vector3.UP, atan2(-f.x, -f.z)) * Basis(Vector3.RIGHT, pitch) * Basis(Vector3.BACK, roll); mi.transform = Transform3D(b.scaled(Vector3.ONE * .46), p); leaper[1].set_shader_parameter("clock", clock)
func _splash(pitch: float, db: float, eye: Vector3, p: Vector3) -> void:
	var e := eye.distance_to(p); if e < 900. and not hold: get_tree().create_timer(maxf(e / 340., .01)).timeout.connect(func(): Fx.sound(self, "splash", db - e * .028, pitch))

func _cone() -> void:
	var o := CONE; o.y = w.height(o.x, o.z)
	for q in [["ash", 84, AABB(Vector3(-1500, -60, -700), Vector3(2300, 2000, 2000))], ["fountain", 320, AABB(Vector3(-300, -60, -300), Vector3(600, 900, 600))]]:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; var qm := QuadMesh.new(); qm.size = Vector2(2, 2); mm.mesh = qm; mm.instance_count = q[1]
		for i in int(q[1]): mm.set_instance_transform(i, Transform3D())
		var n := MultiMeshInstance3D.new(); n.multimesh = mm; var mt := ShaderMaterial.new(); mt.shader = load("res://shaders/%s.gdshader" % q[0]); n.material_override = mt; n.custom_aabb = q[2]; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(n); n.position = o; plume.append(n)
	plume[1].sorting_offset = 400.

func _erupt(eye: Vector3) -> void:
	var far_ := eye.distance_to(plume[0].position); plume[1].visible = far_ < 3800.
	for n in plume: n.material_override.set_shader_parameter("clock", clock)
	for n in wisps: n.material_override.set_shader_parameter("clock", clock)
	var c := int(clock / BEAT)
	if c == blew: return
	var first := blew < 0; blew = c; if first or far_ > 2600.: return
	get_tree().create_timer(clampf(far_ / 340., .05, 8.)).timeout.connect(func(): var v := clampf(far_ / 2600., 0., 1.); Fx.sound(self, "stomp", lerpf(8., -16., v), .22); Fx.sound(self, "thunder", lerpf(2., -20., v), .42))
	if far_ > 1500.: return
	for i in 9: _bomb(randf() * TAU, randf_range(19., 40.), randf_range(52., 78.), randf_range(.1, 2.6))

func _bomb(a: float, out: float, up: float, wait: float) -> void: # a burning rock that comes down on the slopes
	await get_tree().create_timer(wait).timeout
	var v := Vector3(cos(a) * out, up, sin(a) * out); var p0 := plume[0].position; var t := 0.; var p := p0
	while t < 24.: t += .1; p = p0 + v * t - Vector3(0, 4.9 * t * t, 0); if t > 2. and p.y < maxf(w.height(p.x, p.z), 0.): break
	var hot := Color(5., 1.7, .3); var b := Fx.burst(self, p0, {n = 60, col = hot, col2 = Color(.5, .12, .05, .5), size = 11., speed = 1.2, spread = 180., life = 1.7, loop = true, glow = true, grow = .1}); b.visibility_aabb = AABB(Vector3(-160, -160, -160), Vector3(320, 320, 320))
	var tw := create_tween(); tw.tween_method(func(x: float): b.global_position = p0 + v * x - Vector3(0, 4.9 * x * x, 0), 0., t, t); await tw.finished; b.emitting = false; get_tree().create_timer(2.5).timeout.connect(b.queue_free)
	Fx.burst(self, p, {n = 46, col = hot, col2 = Color(1.6, .25, .04), size = 1.3, speed = 17., spread = 70., grav = Vector3(0, -12, 0), life = 2.2, glow = true}).visibility_aabb = AABB(Vector3(-40, -10, -40), Vector3(80, 50, 80)); Fx.flash(self, p + Vector3.UP * 4., Color(1., .45, .12), 12., 70., .8); Fx.sound(self, "stomp", 14., .5, p)

func _turn(eye: Vector3) -> void:
	var t := clock; var side := DIR.cross(Vector3.UP).normalized()
	for h in rubble:
		var on: bool = eye.distance_to(h[3]) < h[4]; h[1].visible = on
		if not on: continue
		var d: Array = h[2]; var buf := PackedFloat32Array(); buf.resize(d.size() * 12); var ring: bool = h == rubble[0]
		for i in d.size():
			var q: Array = d[i]; var p: Vector3; var s: float = q[5]
			if ring:
				var a := fposmod(q[0] + q[1] * t, PI); var c: float = q[2] + q[3] * t; var out := -DIR * cos(a) + Vector3.UP * sin(a); p = at_ring(a) + (out * sin(c) + side * cos(c)) * q[4]; s *= smoothstep(0., .12, a) * smoothstep(PI, PI - .12, a)
			else: var a: float = q[0] + q[1] * t; p = EYE + Vector3(cos(a) * q[2], q[3] + 9. * sin(t * .3 + q[4]), sin(a) * q[2])
			var b := Basis(q[6], q[7] * t + q[2]) * maxf(s, .0001); var k := i * 12
			buf[k] = b.x.x; buf[k + 1] = b.y.x; buf[k + 2] = b.z.x; buf[k + 3] = p.x; buf[k + 4] = b.x.y; buf[k + 5] = b.y.y; buf[k + 6] = b.z.y; buf[k + 7] = p.y; buf[k + 8] = b.x.z; buf[k + 9] = b.y.z; buf[k + 10] = b.z.z; buf[k + 11] = p.z
		h[0].buffer = buf

func update(d: float, eye: Vector3) -> void:
	clock += d; _swim(d); quarrel.update(clock, eye); walker.update(d, clock, eye); _leap(eye); _turn(eye); _erupt(eye); _roll(d, eye); if not hold: crack.z = maxf(0., crack.z - d * (2.2 if crack.z > .5 else 1.1))
	env.sky_mat.set_shader_parameter("crack", crack)
	var far_ := Vector2(eye.x - EYE.x, eye.z - EYE.z).length(); if far_ > 3300.: return
	next -= d
	if next < 0.: next = randf_range(.35, 1.1) if randf() < .45 else randf_range(1.3, 3.4); strike(eye, randf() < .5)

func strike(eye: Vector3, down: bool) -> void: ## a flash inside the cloud, and sometimes the bolt itself
	var a := randf() * TAU; var r := randf_range(160., 1150.); crack = Vector4(cos(a) * r, sin(a) * r, 1., randf())
	var far_ := eye.distance_to(EYE)
	if down:
		var top := EYE + Vector3(crack.x * .45, 1150., crack.y * .45); var foot := EYE + Vector3(randf_range(-26, 26), 112., randf_range(-26, 26))
		if randf() < .6: var b := randf() * TAU; var e := randf_range(190., 760.); foot = EYE + Vector3(cos(b) * e, 0, sin(b) * e); foot.y = maxf(w.height(foot.x, foot.z), 0.)
		var mi: MeshInstance3D = bolts[bolt_i]; bolt_i = (bolt_i + 1) % bolts.size(); var up := top - foot; var L := up.length(); var x := up.cross(Vector3.FORWARD).rotated(up / L, randf() * TAU).normalized(); var k := L / 1100.
		mi.transform = Transform3D(Basis(x * k, up / 1100., x.cross(up / L) * k), foot); mi.visible = true
		var tw := create_tween(); tw.tween_interval(.10); tw.tween_property(mi, "visible", false, 0); tw.tween_interval(.05); tw.tween_property(mi, "visible", true, 0); tw.tween_interval(.12 if not hold else 9.); tw.tween_property(mi, "visible", false, 0)
		Fx.flash(self, foot + Vector3.UP * 12., Color(.45, 1., .2), 30., 130., .35)
	if far_ < 2600.: get_tree().create_timer(clampf(far_ / 340., .1, 6.)).timeout.connect(func(): Fx.sound(self, "thunder", lerpf(-7., -24., clampf(far_ / 2600., 0., 1.)) - (0. if down else 5.), randf_range(.55, .8)))
