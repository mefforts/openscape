class_name Gates extends Node3D
## The doors that lead from one place straight to another (world/patchwork.json, tools/patchwork.py): one in every square of the Patchwork, its other side in the country that square was cut from; and one between the first lamp and the Patchwork's shore.
## Nobody presses anything. One sees the other place through the arch (pictures: models/gates/*.webp, tools/gatepics.sh), walks through, and is there.
const FAR := 1500.
const NEAR := 300.
const TOP := {down = 6.7, north = 7.3, sand = 9.3, lamp = 6.2, kiln = 8.2, glow = 5.3, steppe = 5.3}
static var at := [] # [country, x, z, height, turned, way of building, what one reads, the number of its other side]
var main; var w: World
var up := {} # number -> [node, near things or null, lamps, window, body]
var org := Vector2.INF
var t := 0.
var was := {} # number -> which side of it one stood on
var busy := false
var said := -1
var shut := ColorRect.new()

static func load_(ways: Ways, zones: Array) -> void:
	if not at.is_empty() or not FileAccess.file_exists("res://world/patchwork.json"): return
	var J: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://world/patchwork.json")); var n: int = J.here.size()
	for i in n: var q: Array = J.here[i]; at.append([int(q[0]), q[1], q[2], q[3], q[4], ways.styles[int(q[0])], zones[int(q[0])].name, n + i])
	for i in n: var q: Array = J.there[i]; at.append([int(q[0]), q[1], q[2], q[3], q[4], ways.styles[int(q[0])], "The Patchwork", i])
	for q: Array in J.get("more", []): at.append([int(q[0]), q[1], q[2], q[3], q[4], q[5], q[6], int(q[7])])
func setup(m) -> void:
	main = m; w = m.world; if w.land == null: return
	load_(w.land.ways, w.land.zones); var cl := CanvasLayer.new(); cl.layer = 6; add_child(cl); shut.set_anchors_preset(Control.PRESET_FULL_RECT); shut.color = Color(.93, .96, 1., 0.); shut.mouse_filter = Control.MOUSE_FILTER_IGNORE; cl.add_child(shut)
func update(d: float) -> void:
	visible = w.land != null and main.env.beyond.is_empty(); if not visible or at.is_empty() or busy: return
	var pl: Player = main.pl; var p: Vector3 = pl.cam.global_position if pl.cam_free else pl.global_position
	if not pl.cam_free and org == w.land.org: _cross(pl.global_position)
	if w.land.wilds == null: return # their lamps are kept there
	t -= d; var moved: bool = org != w.land.org; if t > 0. and not moved: return
	t = .25; org = w.land.org
	for i in at.size():
		var l := Vector2(at[i][1] - org.x - p.x, at[i][2] - org.y - p.z).length()
		if l > FAR + 100.:
			if up.has(i): _dark(i); up[i][0].queue_free(); up.erase(i)
			continue
		if l > FAR: continue
		if not up.has(i): _make(i)
		elif moved: _seat(i); if up[i][1]: _dark(i)
		if up[i][1] == null and l < NEAR: _near(i)
		elif up[i][1] and l > NEAR + 80.: _dark(i)
		if up[i][3] and i % 4 == Engine.get_process_frames() % 4: up[i][3].material_override.set_shader_parameter("lit", lerpf(1., .22, clampf(w.night, 0., 1.)))
		if l < 26. and said != i and not pl.cam_free and not main.tour.on: said = i; main.ui.announce(at[i][6], "through the arch, and you are there", 50); main.ui.look_t = 6.
		elif l > 60. and said == i: said = -1
func _seat(i: int) -> void: up[i][0].transform = Transform3D(Basis(Vector3.UP, at[i][4]), Vector3(at[i][1] - org.x, at[i][3] - .1, at[i][2] - org.y))
func _make(i: int) -> void:
	var e := Greats.model(w, "tk_gate_" + String(at[i][5])); var n := Node3D.new(); add_child(n); up[i] = [n, null, [], null, null]; _seat(i)
	var m := MeshInstance3D.new(); m.mesh = e.mesh; m.visibility_range_end = 420.; n.add_child(m)
	if e.far: var f := MeshInstance3D.new(); f.mesh = e.far; f.visibility_range_begin = 420.; f.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.add_child(f)
	var q := MeshInstance3D.new(); var top: float = TOP[at[i][5]]; var s := QuadMesh.new(); s.size = Vector2(7.5, top + .6); s.center_offset = Vector3(0, top * .5 - .3, 0); q.mesh = s; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; var mt := ShaderMaterial.new(); mt.shader = load("res://shaders/gate.gdshader"); mt.set_shader_parameter("top", top); q.material_override = mt; n.add_child(q); up[i][3] = q
	var far: int = at[i][7]; var pic := "res://models/gates/g%02d.webp" % far
	if ResourceLoader.exists(pic): ResourceLoader.load_threaded_request(pic); _picture(i, pic, mt)
func _picture(i: int, pic: String, mt: ShaderMaterial) -> void:
	while ResourceLoader.load_threaded_get_status(pic) == ResourceLoader.THREAD_LOAD_IN_PROGRESS: await get_tree().process_frame
	var tx: Texture2D = ResourceLoader.load_threaded_get(pic) if ResourceLoader.load_threaded_get_status(pic) == ResourceLoader.THREAD_LOAD_LOADED else load(pic)
	if tx: mt.set_shader_parameter("far", tx); create_tween().tween_method(func(v: float): mt.set_shader_parameter("ready", v), 0., 1., .8)
func _dark(i: int) -> void:
	if up[i][1] == null: return
	w.land.wilds._lamps(up[i][2], false); up[i][2] = []; up[i][1].queue_free(); up[i][1] = null; if up[i][4]: up[i][4].queue_free(); up[i][4] = null
	was.erase(i)
func _near(i: int) -> void:
	var e := Greats.model(w, "tk_gate_" + String(at[i][5])); var n := Node3D.new(); up[i][0].add_child(n); up[i][1] = n
	if e.det: var q := MeshInstance3D.new(); q.mesh = e.det; q.visibility_range_end = 90.; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.add_child(q)
	var b := StaticBody3D.new(); add_child(b); b.global_transform = up[i][0].global_transform; up[i][4] = b
	for s in e.shapes: var c := CollisionShape3D.new(); c.shape = s; b.add_child(c)
	var L := []; for a in e.anchors: if a[0] == "warm": L.append([up[i][0].transform * a[1], "warm"])
	w.land.wilds._lamps(L, true); up[i][2] = L
func _cross(p: Vector3) -> void:
	for i: int in up:
		if up[i][1] == null: continue
		var q: Vector3 = up[i][0].transform.affine_inverse() * p
		if absf(q.x) > 3.3 or q.y < -2. or q.y > float(TOP[at[i][5]]) or absf(q.z) > 6.: was.erase(i); continue
		var s := signf(q.z)
		if was.has(i) and was[i] != s and s != 0.: go(i); return
		was[i] = s
func go(i: int) -> void: # through it
	busy = true; was.clear(); var to: Array = at[at[i][7]]; var pl: Player = main.pl; Fx.sound(self, "blink", -5., .55); var tw := create_tween(); tw.tween_property(shut, "color:a", 1., .22); await tw.finished
	var a: float = to[4]; main.journey(to[1] + sin(a) * 4.2, to[2] + cos(a) * 4.2, a + PI); t = 0.; busy = false; update(.1); said = at[i][7]
	for k in 4: await get_tree().process_frame
	var z: int = to[0]; var name_: String = at[i][6]; main.ui.seen = name_; main.ui.announce(name_, "" if name_ == "Where You Began" else "where that square was cut from" if name_ != "The Patchwork" else "thirty-two countries, a kilometre of each, sewn together by nobody knows whom", 62); main.ui.look_t = 7.; Fx.sound(self, "discover", -6.)
	tw = create_tween(); tw.tween_property(shut, "color:a", 0., .8)
