class_name World extends Node3D
## Terrain, asset library, region streaming, collision streaming, light pooling.
const N := 2048 # one island's tile, 2 m to a cell
const GAP := 2048 # metres of open sea between the two tiles (GAP in tools/common.py)
const NW := 2 * N + GAP / 2 # two of them side by side with the sea between: the second island is the western one
const SIZE := 4096.0
const X0 := -6144. - GAP # where the map begins in the west
var hdata: PackedFloat32Array
var folk: People
var land: Land # everything outside the two islands
var lib := {}            # name -> {mesh,far,imp,shapes,anchors,def}
var assets: Array
var inst: PackedFloat32Array
var groups: Array
var places := {}
var mats := {}
var focus := Vector3.ZERO
var stream_cells := {}   # Vector2i -> [group index]
var live := {}           # group index -> [RID...]
var gmm := {}            # group index -> Array of multimesh RIDs
var col_cells := {}      # Vector2i -> PackedInt32Array of instance ids
var col_live := {}       # Vector2i -> Array[RID]
var ter_live := {}
var inst_asset: PackedInt32Array
var inst_group: PackedInt32Array
var gather_cells := {}
var lights_cells := {}
var flames := []
var flame_mat: ShaderMaterial
var waters := []
var pool: Array[OmniLight3D] = []
var hidden := {}
var clip: Array = []
var wclip: Array = []
var grass_n: Array = []
var grass_f: Array = []
var last_cell := Vector2i(99999, 0)
var night := 0.0
var indoor := 0.0 # under a roof, underground or in a place of its own: lamps burn whatever the hour
var time_acc := 0.0
var stream_q: Array = []
const SC := 128.0
const CC := 64.0

static func zread(path: String, size: int) -> PackedByteArray:
	return FileAccess.get_file_as_bytes(path).decompress(size, FileAccess.COMPRESSION_DEFLATE)

static func _beside(l: Image, r: Image) -> Image:
	var n := l.get_width(); var g := n * GAP / 4096; var o := Image.create_empty(n * 2 + g, n, false, l.get_format()); o.blit_rect(l, Rect2i(0, 0, n, n), Vector2i.ZERO); o.blit_rect(r, Rect2i(0, 0, n, n), Vector2i(n + g, 0))
	if g: # the sea bed between carries on from the two edges
		var m := Image.create_empty(2, n, false, l.get_format()); m.blit_rect(l, Rect2i(n - 1, 0, 1, n), Vector2i.ZERO); m.blit_rect(r, Rect2i(0, 0, 1, n), Vector2i(1, 0)); m.resize(g, n, Image.INTERPOLATE_BILINEAR if l.get_format() == Image.FORMAT_RF else Image.INTERPOLATE_NEAREST); o.blit_rect(m, Rect2i(0, 0, g, n), Vector2i(n, 0))
	return o
static func _join(l: String, r: String, n: int, f: Image.Format, b: int) -> Image: # two islands' tiles, west and east, as one picture
	return _beside(Image.create_from_data(n, n, false, f, zread("res://world/%s.bin" % l, n * n * b)), Image.create_from_data(n, n, false, f, zread("res://world/%s.bin" % r, n * n * b)))

func first(n: String) -> Transform3D: # where the first of a kind stands
	for g in groups: if assets[int(g[0])].name == n: return xform(int(g[1]))
	return Transform3D()

func mat(sh: String) -> ShaderMaterial:
	if not mats.has(sh):
		var tr := "res://materials/%s.tres" % sh
		if ResourceLoader.exists(tr): mats[sh] = load(tr)
		else: var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % sh); mats[sh] = m
	return mats[sh]

func _ready() -> void:
	for q: Dictionary in Caves.load_(): for i in q.get("gone", []): hidden[int(i)] = true # what stood where a cave comes up
	var hj := _join("height2", "height", N, Image.FORMAT_RF, 4); var hb := hj.get_data()
	hdata = hb.to_float32_array()
	hj.generate_mipmaps(); var ht := _keep(ImageTexture.create_from_image(hj)); RenderingServer.global_shader_parameter_set("height_tex", ht); RenderingServer.global_shader_parameter_set("glow_h", ht)
	for c in ["cover_a", "cover_b"]:
		RenderingServer.global_shader_parameter_set(c, _keep(ImageTexture.create_from_image(_join(c.replace("cover", "cover2"), c, N, Image.FORMAT_RGBA8, 4))))
	RenderingServer.global_shader_parameter_set("glow_tex", _keep(ImageTexture.create_from_image(Image.create_from_data(1024, 1024, false, Image.FORMAT_RGBA8, zread("res://world/glow2.bin", 1024 * 1024 * 4)))))
	var fl := zread("res://world/farlight2.bin", 1024 * 1024 * 20); var fr := zread("res://world/farlight.bin", 1024 * 1024 * 20); var fi: Array[Image] = []; for i in 5: fi.append(_beside(Image.create_from_data(1024, 1024, false, Image.FORMAT_RGBA8, fl.slice(i << 22, (i + 1) << 22)), Image.create_from_data(1024, 1024, false, Image.FORMAT_RGBA8, fr.slice(i << 22, (i + 1) << 22))))
	var fa := Texture2DArray.new(); fa.create_from_images(fi); _refs.append(fa); RenderingServer.global_shader_parameter_set("far_tex", fa)
	_tick("height")
	var js: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://world/world.json"))
	assets = js.assets; groups = js.groups; places = js.places
	inst = zread("res://world/instances.bin", int(js.count) * 32).to_float32_array()
	inst_asset.resize(int(js.count)); inst_group.resize(int(js.count))
	_tick("instances")
	for a in assets: load_asset(a.name)
	_tick("assets")
	_index(); _forest(); _warm()
	_tick("index")
	_clipmaps(); _grass(); _tick("ground"); var ld := Land.new(); add_child(ld); ld.setup(self); _tick("wide world")
	for i in 30:
		var l := OmniLight3D.new(); l.omni_range = 9; l.light_energy = 0; l.shadow_enabled = false; l.visible = false; l.light_volumetric_fog_energy = 1.4; l.distance_fade_enabled = true; l.distance_fade_begin = 90; l.distance_fade_length = 30; add_child(l); pool.append(l)

var _t := Time.get_ticks_msec()
func _tick(n: String) -> void: print("  %-10s %d ms" % [n, Time.get_ticks_msec() - _t]); _t = Time.get_ticks_msec()
var _refs: Array = []
func _keep(t: Texture2D) -> Texture2D: _refs.append(t); return t

func _tall(n: String) -> bool: return n.begins_with("tw_") or n.begins_with("lot_") # city buildings: plain massing far off and in the shadow pass
const INDOORS := ["castle_library", "castle_hall", "castle_within", "castle_west", "castle_tower", "grocery"]
const DET := {castle_library = 34., castle_hall = 75., castle_within = 75., castle_west = 45., castle_tower = 45., grocery = 60., lot_rooms = 60.}
func load_asset(n: String) -> Dictionary:
	if lib.has(n): return lib[n]
	var e := {mesh = null, mid = null, det = null, far = null, imp = null, shapes = [], anchors = []}
	var t0 := Time.get_ticks_usec(); var ps: PackedScene = load("res://models/%s.glb" % n)
	var s := ps.instantiate(); if s.has_meta("shape"): e.shapes.append(s.get_meta("shape"))
	if s.has_meta("parts"): e.parts = s.get_meta("parts")
	for c in s.get_children():
		if c is MeshInstance3D:
			var key := String(c.name)
			e[key] = _afloat(c.mesh) if _drifts(n) else c.mesh
		elif String(c.name).begins_with("at_"):
			e.anchors.append([String(c.name).substr(3).rstrip("0123456789_#@"), c.position])
	var hide := OS.get_environment("HIDE") # measuring only: HIDE=part:prefix,part:prefix
	if hide != "": for q in hide.split(","): var a := q.split(":"); if n.begins_with(a[1]) and e[a[0]]: var tiny := ArrayMesh.new(); var ar := []; ar.resize(Mesh.ARRAY_MAX); ar[0] = PackedVector3Array([Vector3.ZERO, Vector3(0, .001, 0), Vector3(.001, 0, 0)]); ar[1] = PackedVector3Array([Vector3.UP, Vector3.UP, Vector3.UP]); ar[4] = PackedVector2Array([Vector2.ZERO, Vector2.ZERO, Vector2.ZERO]); tiny.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar); e[a[0]] = tiny
	s.free(); lib[n] = e; slow(t0, "loading " + n); return e

func _drifts(n: String) -> bool: return n == "ring_shard" or n.begins_with("vl_float")
func _afloat(m: Mesh) -> Mesh: # its own copies of the materials, told to move (shaders/drift.gdshaderinc)
	var c: Mesh = m.duplicate()
	for i in c.get_surface_count():
		var t: Material = c.surface_get_material(i)
		if t is ShaderMaterial: t = t.duplicate(); t.set_shader_parameter("drift", 1.); c.surface_set_material(i, t)
	return c

func skin_mesh(m: Mesh) -> void:
	for i in m.get_surface_count():
		var o := m.surface_get_material(i); var k := o.resource_name if o else "s"
		if o is ShaderMaterial: continue # dressed already
		m.surface_set_material(i, mat({"s": "surface", "l": "leaf", "f": "facade", "g": "glass", "h": "holo", "e": "energy"}.get(k, "surface")))

func away_not(tx: float, tz: float) -> bool: return tx > X0 and tx < 2048. and absf(tz) < 2048. # a true position on the hand-made map
func tarn(x: float, z: float) -> float: # how high water stands here above the sea's, or far below
	return 56.3 if x > -1204. and x < -1160. and z > 450. and z < 522. and not (land and land.away(x, z)) and height(x, z) > 50. else -1e6
func height(x: float, z: float) -> float:
	if land and land.away(x, z): return land.height(x, z)
	var u := clampf((x - X0) * .5 - .5, 0, NW - 1.01); var v := clampf((z + SIZE * .5) * .5 - .5, 0, N - 1.01)
	var i := int(u); var j := int(v); var f := u - i; var g := v - j; var k := j * NW + i
	return lerpf(lerpf(hdata[k], hdata[k + 1], f), lerpf(hdata[k + NW], hdata[k + NW + 1], f), g)

func normal(x: float, z: float) -> Vector3:
	return Vector3(height(x - 1.5, z) - height(x + 1.5, z), 3.0, height(x, z - 1.5) - height(x, z + 1.5)).normalized()

func xform(id: int) -> Transform3D:
	var o := id * 8
	return Transform3D(Basis(Quaternion(inst[o + 3], inst[o + 4], inst[o + 5], inst[o + 6]).normalized()).scaled(Vector3.ONE * inst[o + 7]), Vector3(inst[o], inst[o + 1], inst[o + 2]))

func _warm() -> void: # the physics engine builds a shape the first time a body with it enters the world, 34 ms for the corner shop: all 209 are done now, in a tenth of a second,, far below the ground
	var sp := get_world_3d().space
	for a in assets:
		if a.col == "" or a.col == "r" or a.cell >= 4096: continue
		var b := PhysicsServer3D.body_create(); PhysicsServer3D.body_set_mode(b, PhysicsServer3D.BODY_MODE_STATIC)
		for sh in lib[a.name].shapes: PhysicsServer3D.body_add_shape(b, sh.get_rid())
		PhysicsServer3D.body_set_state(b, PhysicsServer3D.BODY_STATE_TRANSFORM, Transform3D(Basis(), Vector3(0, -9000, 0))); PhysicsServer3D.body_set_space(b, sp); PhysicsServer3D.free_rid(b)

func _index() -> void:
	for gi in groups.size():
		var g: Array = groups[gi]; var a: Dictionary = assets[int(g[0])]; var st := int(g[1]); var ct := int(g[2]); var e: Dictionary = lib[a.name]
		var c := Vector3.ZERO
		for k in ct:
			var id := st + k; inst_asset[id] = int(g[0]); inst_group[id] = gi
			var p := Vector3(inst[id * 8], inst[id * 8 + 1], inst[id * 8 + 2]); c += p / ct
			if a.col != "":
				if a.cell >= 4096: _body(id, get_world_3d().space)
				else:
					var cc := Vector2i(floori(p.x / CC), floori(p.z / CC))
					if not col_cells.has(cc): col_cells[cc] = PackedInt32Array()
					col_cells[cc].append(id)
			if a.g != "":
				var gc := Vector2i(floori(p.x / 16.), floori(p.z / 16.))
				if not gather_cells.has(gc): gather_cells[gc] = PackedInt32Array()
				gather_cells[gc].append(id)
			for an in e.anchors:
				if (an[0] as String).ends_with("e") and (an[0] as String).substr(1, 1).is_valid_int(): # f22x52e: a flame, width by height in centimetres
					var wh: PackedStringArray = (an[0] as String).trim_prefix("f").trim_suffix("e").split("x"); var fx := xform(id); flames.append([fx * an[1], float(wh[0]) * .01 * inst[id * 8 + 7], float(wh[1]) * .01 * inst[id * 8 + 7]])
				elif an[0] == "pour" or an[0] == "pool": waters.append([an[0], xform(id) * an[1], xform(id).basis * (an[1] - e.anchors.filter(func(q): return q[0] == "pool")[0][1])])
				elif an[0] == "pond": waters.append(["pond", xform(id) * an[1], xform(id).basis])
				elif an[0] != "seat" and an[0] != "read": add_light(xform(id) * an[1], an[0])
		var sc := Vector2i(floori(c.x / SC), floori(c.z / SC))
		if a.view > 1000 and a.imp <= 0: _show(gi)
		else:
			if not stream_cells.has(sc): stream_cells[sc] = []
			stream_cells[sc].append(gi)

func add_light(p: Vector3, kind: String) -> void:
	var c := Vector2i(floori(p.x / 32.), floori(p.z / 32.))
	if not lights_cells.has(c): lights_cells[c] = []
	lights_cells[c].append([p, kind])

func _show(gi: int) -> void:
	if live.has(gi) or int(groups[gi][2]) <= 0: return # a square that was let go while it waited its turn
	var g: Array = groups[gi]; var a: Dictionary = assets[int(g[0])]; var e: Dictionary = lib[a.name]; var st := int(g[1]); var ct := int(g[2])
	var buf := PackedFloat32Array(); buf.resize(ct * 12); var o := Vector3(inst[st * 8], inst[st * 8 + 1], inst[st * 8 + 2])
	for k in ct:
		var t := xform(st + k); var b := t.basis; var q := t.origin - o; var w := k * 12
		if hidden.has(st + k): b = Basis.from_scale(Vector3.ZERO)
		buf[w] = b.x.x; buf[w + 1] = b.y.x; buf[w + 2] = b.z.x; buf[w + 3] = q.x; buf[w + 4] = b.x.y; buf[w + 5] = b.y.y; buf[w + 6] = b.z.y; buf[w + 7] = q.y; buf[w + 8] = b.x.z; buf[w + 9] = b.y.z; buf[w + 10] = b.z.z; buf[w + 11] = q.z
	if a.cell > 1 and a.far > 0 and e.far and a.cell < 4096 and not a.name.begins_with("aq_") and not a.name.begins_with("ring"): _canopy(gi, a, e, buf, o); return
	if lod_k != 1.: a = a.duplicate(); a.far = a.far * lod_k; a.view = a.view * lod_k if a.view <= 480 else a.view
	var lods: Array = [[e.mesh, 0.0, float(a.view)]]
	var fm: float = (a.far if a.far > 0 else 330.) * .38
	if a.far > 0 and e.far: lods = [[e.mesh, 0.0, a.far], [e.far, a.far, a.view]] if not e.mid or e.has("parts") else [[e.mesh, 0.0, fm], [e.mid, fm, a.far], [e.far, a.far, a.view]]
	elif e.mid and not e.far and a.view > 400. and not e.has("parts"): lods = [[e.mesh, 0.0, fm], [e.mid, fm, a.view]]
	elif a.shadow != 0 and a.view >= 80 and a.view <= 700: # street furniture and the like stop casting where their shadow would be a few pixels; the object itself stays
		var ma: AABB = e.mesh.get_aabb(); var sh_r := 45. + 14. * maxf(ma.position.length(), ma.end.length()); if sh_r < a.view - 20.: lods = [[e.mesh, 0.0, sh_r], [e.mesh, sh_r, float(a.view) + (0. if a.cell <= 1 else minf(a.cell * .5, 60.)), true]]
	var tw: bool = _tall(a.name) and e.far != null; if tw: lods.append([e.far, 0.0, float(a.far)]) # plain massing casts the shadow of a detailed tower
	var box := _gbox(gi)
	var rids := []; var mms := []; if e.det: _detail(e.det, a, g, buf, o, rids, mms)
	var pad: float = 0.0 if a.cell <= 1 else minf(a.cell * .5, 60.)
	for l in lods:
		var thin: bool = a.cell > 1 and a.cell < 4096 and a.view <= 700 and lods.size() == 1
		var mm := RenderingServer.multimesh_create(); RenderingServer.multimesh_allocate_data(mm, ct, RenderingServer.MULTIMESH_TRANSFORM_3D, false, thin); RenderingServer.multimesh_set_mesh(mm, l[0].get_rid()); RenderingServer.multimesh_set_buffer(mm, _thinned(buf, st, ct, float(a.view), a.shadow == 0 or a.col == "") if thin else buf)
		var r := RenderingServer.instance_create2(mm, get_world_3d().scenario); RenderingServer.instance_set_transform(r, Transform3D(Basis(), o))
		RenderingServer.instance_set_custom_aabb(r, AABB(box.position - o, box.size)); var near: float = l[1]; var fr: float = l[2]
		var gone: float = fr + (pad if near == 0.0 and lods.size() == 1 else 0.0); var soft := clampf(gone * .05, 2., 30.) if gone > 0. and not thin and l.size() < 4 else 0. # the richer shape melts away in front of the plainer one, which is there already; the last melts into the distance
		RenderingServer.instance_geometry_set_visibility_range(r, near, gone + (soft if l != lods[-1] else -soft), 0.0, soft, RenderingServer.VISIBILITY_RANGE_FADE_SELF if soft > 0. else RenderingServer.VISIBILITY_RANGE_FADE_DISABLED)
		if a.shadow == 0 or (l[0] == e.imp) or l.size() > 3 or a.name == "castle_within": RenderingServer.instance_geometry_set_cast_shadows_setting(r, RenderingServer.SHADOW_CASTING_SETTING_OFF)
		if tw and l[1] == 0.0: RenderingServer.instance_geometry_set_cast_shadows_setting(r, RenderingServer.SHADOW_CASTING_SETTING_OFF if l[0] == e.mesh else RenderingServer.SHADOW_CASTING_SETTING_SHADOWS_ONLY)
		if a.cell >= 4096 or _tall(a.name): RenderingServer.instance_geometry_set_flag(r, RenderingServer.INSTANCE_FLAG_USE_BAKED_LIGHT, true)
		rids.append(r); mms.append(mm)
	var chunks := 0
	if e.has("parts") and lods.size() == 2 and ct == 1: # the near shape in blocks, so that neither the view nor the four shadow maps take in all of it. They show when the plain shape does not
		RenderingServer.free_rid(rids.pop_at(rids.size() - 2)); RenderingServer.free_rid(mms.pop_at(mms.size() - 2))
		for p in e.parts:
			var r := RenderingServer.instance_create2(p.get_rid(), get_world_3d().scenario); RenderingServer.instance_set_transform(r, xform(st)); RenderingServer.instance_set_visibility_parent(r, rids[rids.size() - 1 - chunks]); RenderingServer.instance_geometry_set_flag(r, RenderingServer.INSTANCE_FLAG_USE_BAKED_LIGHT, true); rids.append(r); chunks += 1
	live[gi] = rids; gmm[gi] = mms; _arrive(rids, box)

var coming := [] # [[what is drawn], how far it has come]: whatever turns up late, in a place already in the picture, comes out of the air instead of all at once
var calm_in := false # while everything is being put up behind a black screen
func _arrive(rids: Array, box: AABB) -> void:
	if calm_in or coming.size() > 260: return
	var q := focus.clamp(box.position, box.end); if q.distance_squared_to(focus) < 16.: return
	for r in rids: RenderingServer.instance_geometry_set_transparency(r, .999)
	coming.append([rids, 0.])
func _come(d: float) -> void:
	var i := 0
	while i < coming.size():
		var c: Array = coming[i]; c[1] += d * 1.5; if not (c[0] as Array).is_empty(): for r in c[0]: RenderingServer.instance_geometry_set_transparency(r, clampf(1. - c[1], 0., .999))
		if c[1] >= 1. or (c[0] as Array).is_empty(): coming.remove_at(i)
		else: i += 1

func _thinned(buf: PackedFloat32Array, st: int, ct: int, view: float, sparse: bool) -> PackedFloat32Array: # small things leave one at a time, the slightest first, so no line in the grass shows where they end
	var r := PackedFloat32Array()
	for k in ct:
		var u := fposmod(sin(inst[(st + k) * 8] * 12.9898 + inst[(st + k) * 8 + 2] * 78.233) * 43758.5453, 1.); var hi := view * (lerpf(.42, 1., pow(u, .8)) if sparse else lerpf(.8, 1., u)) * clampf(inst[(st + k) * 8 + 7], .7, 1.3)
		r.append_array(buf.slice(k * 12, k * 12 + 12)); r.append_array([-1., 0., hi * .88, hi])
	return r

# ---- trees. Each one picks its own level of detail from its own distance and size; neighbours in the same block no longer change together
const BAND := .09
var canopy := {}
var can_ids: Array = []
var can_i := 0
var lod_k := 1.
func _canopy(gi: int, a: Dictionary, e: Dictionary, buf: PackedFloat32Array, o: Vector3) -> void:
	var st := int(groups[gi][1]); var ct := int(groups[gi][2]); var end: float = a.imp if a.imp > 0 and e.imp else a.view; var L := []; var f0: float = a.far
	if e.mid and a.col == "mesh": L = [[e.mesh, 0., f0 * .38, true], [e.mid, f0 * .38, f0, true], [e.far, f0, end, false]] # crags and bluffs
	elif e.mid: L = [[e.mesh, 0., f0 * .38, false], [e.mid, f0 * .38, f0, true], [e.far, f0, end, true], [e.mid, 0., f0 * .38, true, true]] # the richest level borrows its shadow from the next
	elif a.col == "mesh": L = [[e.mesh, 0., f0 * .3, true], [e.mesh, f0 * .3, f0, false], [e.far, f0 * .3, f0, true, true], [e.far, f0, end, true]] # cliffs: beyond the nearest the plain shape's shadow will do
	else: L = [[e.mesh, 0., f0, true], [e.far, f0, end, true]]
	var box := _gbox(gi); var c := {o = o, ct = ct, st = st, c = box.get_center(), rad = 0., lods = [], at = Vector3(1e9, 0, 0)}; var rids := []; var mms := []
	for k in ct: c.rad = maxf(c.rad, Vector3(inst[(st + k) * 8], inst[(st + k) * 8 + 1], inst[(st + k) * 8 + 2]).distance_to(c.c))
	for l in L:
		var full := PackedFloat32Array(); var a0: float = l[1] * lod_k; var a1: float = l[2] * lod_k
		for k in ct:
			var s := inst[(st + k) * 8 + 7]; if lod_k > 1.: a0 = sight(l[1], s) / s; a1 = sight(l[2], s) / s
			full.append_array(buf.slice(k * 12, k * 12 + 12)); var last: bool = l[2] >= end and not (a.imp > 0 and e.imp); var only: bool = l.size() > 4
			full.append_array([a0 * s * (1. - BAND) if a0 > 0. else 0., a0 * s * (1. + BAND) if a0 > 0. else 0., a1 * s * (1. - BAND) if not only else a1 * s, a1 * s * (1. + BAND) if not only else a1 * s * 1.001] if not last else [a0 * s * (1. - BAND), a0 * s * (1. + BAND), a1 * .9, a1])
		var mm := RenderingServer.multimesh_create(); RenderingServer.multimesh_allocate_data(mm, ct, RenderingServer.MULTIMESH_TRANSFORM_3D, false, true); RenderingServer.multimesh_set_mesh(mm, l[0].get_rid()); RenderingServer.multimesh_set_buffer(mm, full); RenderingServer.multimesh_set_visible_instances(mm, 0)
		var r := RenderingServer.instance_create2(mm, get_world_3d().scenario); RenderingServer.instance_set_transform(r, Transform3D(Basis(), o)); RenderingServer.instance_set_custom_aabb(r, AABB(box.position - o, box.size)); RenderingServer.instance_set_visible(r, false)
		RenderingServer.instance_geometry_set_cast_shadows_setting(r, RenderingServer.SHADOW_CASTING_SETTING_SHADOWS_ONLY if l.size() > 4 else RenderingServer.SHADOW_CASTING_SETTING_ON if l[3] and a.shadow != 0 else RenderingServer.SHADOW_CASTING_SETTING_OFF)
		c.lods.append({mm = mm, rid = r, buf = full, lo = a0 * (1. - BAND), hi = a1 * (1. + BAND), n = -1}); rids.append(r); mms.append(mm)
	live[gi] = rids; gmm[gi] = mms; canopy[gi] = c; can_ids.append(gi); _sort_canopy(c); _arrive(rids, box)

func _sort_canopy(c: Dictionary) -> void:
	var d: float = eye.distance_to(c.c); c.at = eye
	for l in c.lods:
		if d - c.rad > l.hi * 1.6 or d + c.rad < l.lo * .55: # out of reach for any size of tree in the block
			if l.n != 0: l.n = 0; RenderingServer.instance_set_visible(l.rid, false)
			continue
		var out := PackedFloat32Array(); var n := 0
		for k in c.ct:
			var id: int = (c.st + k) * 8; var q := eye.distance_to(Vector3(inst[id], inst[id + 1], inst[id + 2])); var w: int = k * 16
			if q > l.buf[w + 12] - 2.5 and q < l.buf[w + 15] + 2.5: out.append_array(l.buf.slice(w, w + 16)); n += 1
		if n == 0:
			if l.n != 0: l.n = 0; RenderingServer.instance_set_visible(l.rid, false)
			continue
		if n != c.ct or l.n != c.ct: out.resize(c.ct * 16); RenderingServer.multimesh_set_buffer(l.mm, out); RenderingServer.multimesh_set_visible_instances(l.mm, n)
		if l.n <= 0: RenderingServer.instance_set_visible(l.rid, true)
		l.n = n

func _canopies() -> void: # a slice of the blocks each frame; a full round takes six
	var n := can_ids.size(); if n == 0: return
	for i in ceili(n / 6.):
		can_i = (can_i + 1) % n; var c: Dictionary = canopy[can_ids[can_i]]
		if eye.distance_squared_to(c.at) > 1.: _sort_canopy(c)

func _detail(m: Mesh, a: Dictionary, g: Array, buf: PackedFloat32Array, o: Vector3, rids: Array, mms: Array) -> void: # interiors, shop stock: exists only for whoever is close enough to see it
	var reach := minf(DET.get(a.name, 85. if _tall(a.name) else 60.) * lod_k, a.view); var ma := m.get_aabb(); var ct := int(g[2]); var mm := RenderingServer.multimesh_create(); var bb := AABB()
	RenderingServer.multimesh_allocate_data(mm, ct, RenderingServer.MULTIMESH_TRANSFORM_3D); RenderingServer.multimesh_set_mesh(mm, m.get_rid()); RenderingServer.multimesh_set_buffer(mm, buf)
	for k in ct: var q := xform(int(g[1]) + k) * ma; bb = q if k == 0 else bb.merge(q)
	var r := RenderingServer.instance_create2(mm, get_world_3d().scenario); RenderingServer.instance_set_transform(r, Transform3D(Basis(), o)); RenderingServer.instance_set_custom_aabb(r, AABB(bb.position - o, bb.size))
	RenderingServer.instance_geometry_set_visibility_range(r, 0., Vector2(bb.size.x, bb.size.z).length() * .5 + reach, 0., reach * .14, RenderingServer.VISIBILITY_RANGE_FADE_SELF)
	if _tall(a.name) or a.name in INDOORS: RenderingServer.instance_geometry_set_cast_shadows_setting(r, RenderingServer.SHADOW_CASTING_SETTING_OFF) # every book on the shelves used to be drawn four times over for the sun
	if a.cell >= 4096: RenderingServer.instance_geometry_set_flag(r, RenderingServer.INSTANCE_FLAG_USE_BAKED_LIGHT, true)
	rids.append(r); mms.append(mm)

func _gbox(gi: int) -> AABB: # shared by every LOD of a group so that they all switch at exactly the same distance
	var g: Array = groups[gi]; var st := int(g[1]); var m: AABB = lib[assets[int(g[0])].name].mesh.get_aabb(); var ext := maxf(m.position.length(), m.end.length()); var b := AABB()
	for k in int(g[2]):
		var o := (st + k) * 8; var e := ext * inst[o + 7]; var q := AABB(Vector3(inst[o] - e, inst[o + 1] - e * .3, inst[o + 2] - e), Vector3(e * 2, e * 1.3, e * 2)); b = q if k == 0 else b.merge(q)
	return b.grow(11.) if _drifts(assets[int(g[0])].name) else b

var far_ref := {}
var forest_: Array[RID] = []
func sight(r: float, s: float) -> float: return minf(r * lod_k * s, maxf(r * s, 500.)) # how far off a tree of size s changes its shape; never beyond the squares that are sown
func far_sight(k: float) -> void: # for the film: everything keeps its richest shape k times as far. At the islands only, and behind a black screen
	if k == lod_k: return
	if reach_.is_empty(): stream(true)
	var by := k / lod_k; lod_k = k; var was := live.keys(); hide_q.clear(); stream_q.clear(); queued.clear()
	for gi in was: _hide(gi)
	for i in reach_.size(): if reach_[i] > 0.: reach_[i] = (reach_[i] - 190.) * by + 190.
	for r in forest_: RenderingServer.free_rid(r)
	forest_.clear(); far_ref.clear(); _forest()
	for gi in was: if int(groups[gi][2]) > 0: _show(gi)
	last_cell = Vector2i(99999, 9); scan_c = Vector2i(99999, 9); calm_in = true; stream(true)
func plainly(m: Mesh) -> Mesh: # the same shape in the lean materials of things far away
	m = m.duplicate()
	for s in m.get_surface_count(): m.surface_set_material(s, {mat("leaf"): mat("farleaf"), mat("surface"): mat("farbark")}.get(m.surface_get_material(s), m.surface_get_material(s)))
	return m
var shade_of := {}
func shaded(k: int, buf: PackedFloat32Array, box: AABB, at: Vector3) -> Array: # what the far trees of one kind and square throw on the ground (shaders/treeshade.gdshader)
	if not shade_of.has(k):
		var b: AABB = lib[assets[k].name].imp.get_aabb(); var pm := PlaneMesh.new(); pm.size = Vector2(2, 2); pm.subdivide_width = 1; pm.subdivide_depth = 1; var mt := ShaderMaterial.new(); mt.shader = load("res://shaders/treeshade.gdshader"); mt.set_shader_parameter("wide", (b.size.x + b.size.z) * .25 * .86); mt.set_shader_parameter("tall", b.end.y); mt.render_priority = -100; pm.material = mt; shade_of[k] = pm
	var mm := RenderingServer.multimesh_create(); RenderingServer.multimesh_allocate_data(mm, buf.size() / 16, RenderingServer.MULTIMESH_TRANSFORM_3D, false, true); RenderingServer.multimesh_set_mesh(mm, (shade_of[k] as Mesh).get_rid()); RenderingServer.multimesh_set_buffer(mm, buf)
	var r := RenderingServer.instance_create2(mm, get_world_3d().scenario); RenderingServer.instance_set_transform(r, Transform3D(Basis(), at)); RenderingServer.instance_set_custom_aabb(r, box); RenderingServer.instance_geometry_set_cast_shadows_setting(r, RenderingServer.SHADOW_CASTING_SETTING_OFF); RenderingServer.instance_geometry_set_visibility_range(r, 0., 2900., 0., 0., RenderingServer.VISIBILITY_RANGE_FADE_DISABLED)
	var wide: float = (shade_of[k] as Mesh).surface_get_material(0).get_shader_parameter("wide"); RenderingServer.instance_geometry_set_shader_parameter(r, "thin", 1. / (1. + 3.2 * maxf(buf.size() / 16. * PI * wide * wide / (512. * 512.) - .05, 0.)))
	return [mm, r]
func _forest() -> void:
	var cells := {}
	for gi in (land.wilds.base_g if land and land.wilds else groups.size()):
		var ai := int(groups[gi][0]); var a: Dictionary = assets[ai]
		if a.imp <= 0 or not lib[a.name].imp: continue
		var o := int(groups[gi][1]) * 8; var key := Vector3i(ai, floori(inst[o] / 512.), floori(inst[o + 2] / 512.)); if not cells.has(key): cells[key] = []
		cells[key].append(gi)
	var fm := {}
	for key in cells:
		var a: Dictionary = assets[key.x]; if not fm.has(key.x): fm[key.x] = plainly(lib[a.name].imp)
		var ct := 0
		for gi in cells[key]: ct += int(groups[gi][2])
		var buf := PackedFloat32Array(); buf.resize(ct * 16); var w := 0; var o := Vector3((key.y + .5) * 512., 0, (key.z + .5) * 512.); var bb := AABB(); var first := true; var mm := RenderingServer.multimesh_create()
		for gi in cells[key]:
			var gb := _gbox(gi); far_ref[gi] = [mm, w / 16, o]; bb = gb if first else bb.merge(gb); first = false; var st := int(groups[gi][1])
			for k in int(groups[gi][2]):
				var t := xform(st + k); var b := t.basis; var q := t.origin - o
				buf[w] = b.x.x; buf[w + 1] = b.y.x; buf[w + 2] = b.z.x; buf[w + 3] = q.x; buf[w + 4] = b.x.y; buf[w + 5] = b.y.y; buf[w + 6] = b.z.y; buf[w + 7] = q.y; buf[w + 8] = b.x.z; buf[w + 9] = b.y.z; buf[w + 10] = b.z.z; buf[w + 11] = q.z; var ss: float = sight(a.imp, inst[(st + k) * 8 + 7]); buf[w + 12] = ss * (1. - BAND); buf[w + 13] = ss * (1. + BAND); w += 16
		RenderingServer.multimesh_allocate_data(mm, ct, RenderingServer.MULTIMESH_TRANSFORM_3D, false, true); RenderingServer.multimesh_set_mesh(mm, (fm[key.x] as Mesh).get_rid()); RenderingServer.multimesh_set_buffer(mm, buf); _refs.append(fm[key.x])
		var sh_: Array = shaded(key.x, buf, AABB(bb.position - o, bb.size), o); forest_.append_array([sh_[1], sh_[0]])
		var r := RenderingServer.instance_create2(mm, get_world_3d().scenario); forest_.append_array([r, mm]); RenderingServer.instance_set_transform(r, Transform3D(Basis(), o)); RenderingServer.instance_set_custom_aabb(r, AABB(bb.position - o, bb.size)); RenderingServer.instance_geometry_set_visibility_range(r, 0., a.view + 260., 0., 0., RenderingServer.VISIBILITY_RANGE_FADE_DISABLED); RenderingServer.instance_geometry_set_cast_shadows_setting(r, RenderingServer.SHADOW_CASTING_SETTING_OFF)

func _hide(gi: int) -> void:
	for r in live[gi]: RenderingServer.free_rid(r)
	for m in gmm[gi]: RenderingServer.free_rid(m)
	(live[gi] as Array).clear(); live.erase(gi); gmm.erase(gi); if canopy.has(gi): canopy.erase(gi); can_ids.erase(gi)

func set_hidden(id: int, h: bool) -> void:
	if h: hidden[id] = true
	else: hidden.erase(id)
	var gi := inst_group[id]
	if gmm.has(gi):
		var st := int(groups[gi][1]); var t := xform(id); t.origin -= Vector3(inst[st * 8], inst[st * 8 + 1], inst[st * 8 + 2])
		if h: t.basis = Basis.from_scale(Vector3.ZERO)
		if canopy.has(gi):
			var c: Dictionary = canopy[gi]; var b := t.basis; var q := t.origin
			for l in c.lods:
				var w: int = (id - st) * 16; var v: Array = [b.x.x, b.y.x, b.z.x, q.x, b.x.y, b.y.y, b.z.y, q.y, b.x.z, b.y.z, b.z.z, q.z]; for i in 12: l.buf[w + i] = v[i]
				l.n = -1
			_sort_canopy(c)
		else: for m in gmm[gi]: RenderingServer.multimesh_instance_set_transform(m, id - st, t)
	if far_ref.has(gi):
		var fr: Array = far_ref[gi]; var t := xform(id); t.origin -= fr[2]; if h: t.basis = Basis.from_scale(Vector3.ZERO)
		RenderingServer.multimesh_instance_set_transform(fr[0], int(fr[1]) + id - int(groups[gi][1]), t)

func _body(id: int, space: RID) -> RID:
	var a: Dictionary = assets[inst_asset[id]]; var e: Dictionary = lib[a.name]; var t := xform(id); var s := t.basis.get_scale().x
	var b := PhysicsServer3D.body_create(); PhysicsServer3D.body_set_mode(b, PhysicsServer3D.BODY_MODE_STATIC)
	if a.col == "r":
		var key := "cyl%.2f" % (a.r * s)
		if not e.has(key): var c := CylinderShape3D.new(); c.radius = a.r * s; c.height = 9; e[key] = c
		PhysicsServer3D.body_add_shape(b, e[key].get_rid(), Transform3D(Basis(), Vector3(0, 4, 0))); t.basis = Basis()
	else:
		for sh in e.shapes: PhysicsServer3D.body_add_shape(b, sh.get_rid(), Transform3D(Basis.from_scale(Vector3.ONE * s), Vector3.ZERO))
		t.basis = t.basis.orthonormalized()
	PhysicsServer3D.body_set_state(b, PhysicsServer3D.BODY_STATE_TRANSFORM, t); PhysicsServer3D.body_set_collision_layer(b, 1); PhysicsServer3D.body_set_space(b, space); return b

var ter_ask := {} # cell: task
var ter_done: Array = []
var ter_mx := Mutex.new()
func _ground_ask(c: Vector2i, org: Vector2, got: Dictionary) -> void:
	var d := _ground_of(c, org, got); ter_mx.lock(); ter_done.append([c, d, org]); ter_mx.unlock()
func _ground_of(c: Vector2i, org: Vector2, got: Dictionary) -> PackedFloat32Array: # safe on any thread
	var d := PackedFloat32Array(); d.resize(33 * 33); var bx := c.x * 32 + 3072 + GAP / 2; var bz := c.y * 32 + 1024
	if land and land.away(c.x * 64 + 33., c.y * 64 + 33.):
		for j in 33: for i in 33:
			var tx := c.x * 64 + 1. + i * 2. + org.x; var tz := c.y * 64 + 1. + j * 2. + org.y; var y := Land.hat(got, tx, tz); d[j * 33 + i] = (y if not is_nan(y) else land.broad(tx, tz)[0]) * .5
	else: for j in 33:
		for i in 33: d[j * 33 + i] = hdata[clampi(bz + j, 0, N - 1) * NW + clampi(bx + i, 0, NW - 1)] * .5
	if Caves.cells.has(Vector2i(floori((c.x * 64 + org.x) / 64.), floori((c.y * 64 + org.y) / 64.))) or Caves.cells.has(Vector2i(floori((c.x * 64 + org.x) / 64.) + 1, floori((c.y * 64 + org.y) / 64.))) or Caves.cells.has(Vector2i(floori((c.x * 64 + org.x) / 64.), floori((c.y * 64 + org.y) / 64.) + 1)) or Caves.cells.has(Vector2i(floori((c.x * 64 + org.x) / 64.) + 1, floori((c.y * 64 + org.y) / 64.) + 1)):
		for j in 33: for i in 33: if Caves.cut(c.x * 64 + 1. + i * 2. + org.x, c.y * 64 + 1. + j * 2. + org.y): d[j * 33 + i] = NAN # no land here: a cave comes up
	return d
func _terrain_body(c: Vector2i, d: PackedFloat32Array) -> RID:
	var s := HeightMapShape3D.new(); s.map_width = 33; s.map_depth = 33; s.map_data = d; _refs.append(s)
	var b := PhysicsServer3D.body_create(); PhysicsServer3D.body_set_mode(b, PhysicsServer3D.BODY_MODE_STATIC); PhysicsServer3D.body_add_shape(b, s.get_rid(), Transform3D(Basis.from_scale(Vector3.ONE * 2), Vector3.ZERO))
	PhysicsServer3D.body_set_state(b, PhysicsServer3D.BODY_STATE_TRANSFORM, Transform3D(Basis(), Vector3(c.x * 64 + 33, 0, c.y * 64 + 33))); PhysicsServer3D.body_set_collision_layer(b, 1); PhysicsServer3D.body_set_space(b, get_world_3d().space)
	s.set_meta("b", b); return b

var clocks = null # a Dictionary while somebody wants to know where the time goes: what -> microseconds
var slow_log = null # an Array while the benchmark names the chapters it wants: [what, ms] of anything that took over 2 ms
func slow(t0: int, what: String) -> int: # returns now, so that calls can be chained
	var n := Time.get_ticks_usec(); if clocks != null: clocks[what] = clocks.get(what, 0) + n - t0
	if slow_log != null and n - t0 > 2000: slow_log.append([what, (n - t0) / 1000.])
	return n
var queued := {}
var last_focus := Vector3.ZERO
var scan_c := Vector2i(99999, 9)
var scan_i := -1 # next cell to look at, then 169 + next group to compare; -1 = nothing to do
var scan_a: Array = []
var scan_live := 0
var reach_ := PackedFloat32Array() # per group: how far off it must exist, and whether it is ever let go
var leaves_ := PackedByteArray()
var scan_w := {}
var hide_q: Array = []
var far_kept := {} # the few things seen from 9 km off, and how far off, while we are too far away for them to be in the picture at all
func abroad(on_: bool) -> void:
	if reach_.is_empty(): return
	var n: int = land.wilds.base_g if land and land.wilds else groups.size()
	if on_:
		for gi in n: if int(groups[gi][2]) > 0 and assets[int(groups[gi][0])].view > 4000: far_kept[gi] = reach_[gi]; reach_[gi] = -1.
	for gi in far_kept:
		if live.has(gi): for r in live[gi]: RenderingServer.instance_set_visible(r, not on_)
		if not on_: reach_[gi] = far_kept[gi]
	if not on_: far_kept.clear()
	scan_c = Vector2i(1 << 20, 0)
func stream(force := false) -> void:
	calm_in = force; _come(get_process_delta_time())
	if force: eye = focus
	if reach_.is_empty():
		for g in groups: var ga: Dictionary = assets[int(g[0])]; reach_.append((ga.imp * 1.5 if ga.imp > 0 else ga.view) + 190.); leaves_.append(1 if ga.view <= 1000 or ga.imp > 0 else 0)
	var c := Vector2i(floori(focus.x / CC), floori(focus.z / CC))
	if c != last_cell or force:
		last_cell = c
		var want := {}
		for y in range(-3, 4): for x in range(-3, 4): want[c + Vector2i(x, y)] = maxi(absi(x), absi(y))
		for k in col_live.keys(): if not want.has(k): for r in col_live[k]: PhysicsServer3D.free_rid(r)
		for k in col_live.keys(): if not want.has(k): col_live.erase(k)
		for k in want:
			if want[k] <= 1 and not ter_live.has(k):
				if want[k] == 0 or force: var z2 := Time.get_ticks_usec(); ter_live[k] = _terrain_body(k, _ground_of(k, land.org, land.got)); slow(z2, "ground body")
				elif not ter_ask.has(k): ter_ask[k] = WorkerThreadPool.add_task(_ground_ask.bind(k, land.org, land.got.duplicate()))
			if col_cells.has(k) and not col_live.has(k) and not queued.has(k): queued[k] = true; stream_q.append([want[k], 0, k])
		for k in ter_live.keys(): if maxi(absi(k.x - c.x), absi(k.y - c.y)) > 3: PhysicsServer3D.free_rid(ter_live[k]); ter_live.erase(k)
		stream_q.sort_custom(func(a, b): return a[0] < b[0])
	if ter_ask.size(): # one a frame; the row that is asked for lies 64 m ahead
		ter_mx.lock(); var td: Array = ter_done.pop_front() if ter_done.size() else []; ter_mx.unlock()
		if td.size():
			WorkerThreadPool.wait_for_task_completion(ter_ask[td[0]]); ter_ask.erase(td[0])
			if td[2] != land.org: last_cell = Vector2i(99999, 9)
			elif not ter_live.has(td[0]) and maxi(absi(td[0].x - c.x), absi(td[0].y - c.y)) <= 3: ter_live[td[0]] = _terrain_body(td[0], td[1])
	var sc := Vector2i(floori(focus.x / SC), floori(focus.z / SC))
	if sc != scan_c or force: scan_c = sc; scan_i = 0; scan_w = {}; scan_a = [] # what should exist only changes with the larger cell
	if scan_i >= 0: # looked up a cell at a time, then compared with what is there, never more than half a millisecond a frame: all at once is a visible stutter
		var s0 := Time.get_ticks_usec()
		while scan_i < 169 and (force or Time.get_ticks_usec() - s0 < 500):
			var o := Vector2i(scan_i % 13 - 6, scan_i / 13 - 6); var far_ := o.length() * SC; scan_i += 1
			for gi in stream_cells.get(scan_c + o, []): if far_ < reach_[gi]: scan_w[gi] = true
		if scan_i == 169 and scan_a.is_empty(): scan_a = live.keys(); scan_a.append_array(scan_w.keys()); scan_live = live.size()
		while scan_i >= 169 and (force or Time.get_ticks_usec() - s0 < 500):
			var k := scan_i - 169
			if k >= scan_a.size(): scan_i = -1; break
			var gi = scan_a[k]; scan_i += 1
			if k < scan_live:
				if not scan_w.has(gi) and leaves_[gi]: hide_q.append(gi)
			elif not live.has(gi) and not queued.has(gi): queued[gi] = true; stream_q.append([2, 1, gi])
	var h0 := Time.get_ticks_usec()
	while hide_q.size() > 0 and (force or Time.get_ticks_usec() - h0 < 350): var hg: int = hide_q.pop_back(); if live.has(hg) and not (scan_i < 0 and scan_w.has(hg)): _hide(hg) # what fell behind is let go a little at a time
	var t0 := Time.get_ticks_usec(); var bud := 500 + mini(stream_q.size() * 2, 700 if focus.distance_squared_to(last_focus) < 1.4 else 1700); last_focus = focus # under a millisecond keeps streaming invisible; a long queue behind a fast griffin may ask for more
	while stream_q.size() > 0 and (force or Time.get_ticks_usec() - t0 < bud):
		var q: Array = stream_q.pop_front(); queued.erase(q[2]); var z0 := Time.get_ticks_usec()
		if q[1] == 0:
			if not col_live.has(q[2]) and maxi(absi(q[2].x - last_cell.x), absi(q[2].y - last_cell.y)) <= 3:
				var arr := []
				var z1 := Time.get_ticks_usec()
				for id in col_cells[q[2]]:
					if not hidden.has(id): arr.append(_body(id, get_world_3d().space)); z1 = slow(z1, "body " + str(assets[inst_asset[id]].name))
				col_live[q[2]] = arr
		elif force or Vector2(inst[int(groups[q[2]][1]) * 8] - focus.x, inst[int(groups[q[2]][1]) * 8 + 2] - focus.z).length() < reach_[q[2]] + SC + 1.5 * float(assets[int(groups[q[2]][0])].cell): _show(q[2])
		z0 = slow(z0, ("bodies of cell %s" % q[2]) if q[1] == 0 else "show " + str(assets[int(groups[q[2]][0])].name))

func refresh_cell(id: int) -> void:
	var k := Vector2i(floori(inst[id * 8] / CC), floori(inst[id * 8 + 2] / CC))
	if col_live.has(k):
		for r in col_live[k]: PhysicsServer3D.free_rid(r)
		col_live.erase(k); var arr := []
		for i in col_cells[k]: if not hidden.has(i): arr.append(_body(i, get_world_3d().space))
		col_live[k] = arr

func nearest_gather(p: Vector3, fwd: Vector3, reach := 4.6) -> int:
	var c := Vector2i(floori(p.x / 16.), floori(p.z / 16.)); var best := -1; var bd := 1e9
	for y in range(-1, 2): for x in range(-1, 2):
		for id in gather_cells.get(c + Vector2i(x, y), PackedInt32Array()):
			if hidden.has(id): continue
			var d := Vector3(inst[id * 8] - p.x, 0, inst[id * 8 + 2] - p.z); var a: Dictionary = assets[inst_asset[id]]
			var l: float = d.length() - (a.r if a.r > 0 else .9) * inst[id * 8 + 7]
			if l > reach or absf(inst[id * 8 + 1] - p.y) > 4: continue
			var sc := l - 1.6 * d.normalized().dot(fwd)
			if sc < bd: bd = sc; best = id
	if best < 0 and land and land.away(p.x, p.z): # the wide world: whatever is solid in the squares we touch
		for cy in range(floori((p.z - 6.) / CC), floori((p.z + 6.) / CC) + 1): for cx in range(floori((p.x - 6.) / CC), floori((p.x + 6.) / CC) + 1):
			for id in col_cells.get(Vector2i(cx, cy), PackedInt32Array()):
				var dx := inst[id * 8] - p.x; var dz := inst[id * 8 + 2] - p.z; if absf(dx) > 7. or absf(dz) > 7. or hidden.has(id): continue
				var a: Dictionary = assets[inst_asset[id]]; if a.g == "" or absf(inst[id * 8 + 1] - p.y) > 4.: continue
				var d := Vector3(dx, 0, dz); var l: float = d.length() - (a.r if a.r > 0 else .9) * inst[id * 8 + 7]; if l > reach: continue
				var sc := l - 1.6 * d.normalized().dot(fwd); if sc < bd: bd = sc; best = id
	return best

# ---------------------------------------------------------------- ground meshes
func _ring_mesh(cs: float, hole: bool, tx: int, tz: int) -> ArrayMesh: # one of 4x4 tiles, so that the parts behind the camera and outside each shadow cascade are culled
	var v := PackedVector3Array(); var u := PackedVector2Array(); var ix := PackedInt32Array(); var x0 := tx * 48 - 96; var z0 := tz * 48 - 96
	for j in 49: for i in 49: v.append(Vector3((x0 + i) * cs, 0, (z0 + j) * cs)); u.append(Vector2(cs, 0))
	for j in 48: for i in 48:
		var gx := x0 + i; var gz := z0 + j
		if hole and absi(gx) < 46 and absi(gx + 1) < 46 and absi(gz) < 46 and absi(gz + 1) < 46: continue
		var a := j * 49 + i; ix.append_array([a, a + 1, a + 49, a + 1, a + 50, a + 49])
	var arr := []; arr.resize(Mesh.ARRAY_MAX); arr[Mesh.ARRAY_VERTEX] = v; arr[Mesh.ARRAY_TEX_UV2] = u; arr[Mesh.ARRAY_INDEX] = ix
	var nn := PackedVector3Array(); nn.resize(v.size()); nn.fill(Vector3.UP); arr[Mesh.ARRAY_NORMAL] = nn
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr, [], {}, 0); return m

const HC := 64 # height bounds, 64 m to a cell
const HX := NW / 32
var hmin := PackedFloat32Array()
var hmax := PackedFloat32Array()
var hmin4 := PackedFloat32Array() # the same, 256 m to a cell
var hmax4 := PackedFloat32Array()
func _clipmaps() -> void:
	hmin.resize(HX * HC); hmin.fill(1e9); hmax.resize(HX * HC); hmax.fill(-1e9); var q := N / HC
	for j in range(0, N, 4):
		for i in range(0, NW, 4): var c := (j / q) * HX + i / q; var h := hdata[j * NW + i]; hmin[c] = minf(hmin[c], h); hmax[c] = maxf(hmax[c], h)
	hmin4.resize(HX * HC / 16); hmin4.fill(1e9); hmax4.resize(HX * HC / 16); hmax4.fill(-1e9)
	for j in HC: for i in HX: var c := (j / 4) * (HX / 4) + i / 4; hmin4[c] = minf(hmin4[c], hmin[j * HX + i]); hmax4[c] = maxf(hmax4[c], hmax[j * HX + i])
	for l in 11:
		var T := []; var W := []
		for k in 16:
			var m := _ring_mesh(pow(2, l), l > 0, k % 4, k / 4)
			if l < 10:
				var t := MeshInstance3D.new(); t.mesh = m; t.material_override = mat("terrain"); t.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; t.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED if l < 4 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(t); T.append(t)
			var w := MeshInstance3D.new(); w.mesh = m; w.material_override = mat("water"); w.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; w.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; w.sorting_offset = -500; add_child(w); W.append(w)
		clip.append(T); wclip.append(W); cpos.append(Vector3.INF)

var cpos: Array[Vector3] = []
var ring_f := -1
var rlo: Array = [] # per ring: where its heights were last measured, land.org then, lowest and highest of each tile with some way round it
func _ring_heights(p: Vector3, cs: float, sz: float, e: float) -> PackedVector2Array:
	var out := PackedVector2Array(); var wide_: bool = cs >= 16.; var cell := SIZE / HC * (4. if wide_ else 1.); var hc := HC / 4 if wide_ else HC; var hx := HX / 4 if wide_ else HX; var A := hmin4 if wide_ else hmin; var B := hmax4 if wide_ else hmax
	for k in 16:
		var o := Vector3((k % 4 - 2) * sz, 0, (k / 4 - 2) * sz); var lo := 1e9; var hi := -1e9
		for z in range(clampi(floori((p.z + o.z - e + SIZE * .5) / cell), 0, hc - 1), clampi(floori((p.z + o.z + sz + e + SIZE * .5) / cell), 0, hc - 1) + 1):
			for x in range(clampi(floori((p.x + o.x - e - X0) / cell), 0, hx - 1), clampi(floori((p.x + o.x + sz + e - X0) / cell), 0, hx - 1) + 1): lo = minf(lo, A[z * hx + x]); hi = maxf(hi, B[z * hx + x])
		if land and (land.org != Vector2.ZERO or p.x + o.x - e < X0 or p.x + o.x + sz + e > 2048. or p.z + o.z - e < -2048. or p.z + o.z + sz + e > 2048.): # some of it is wide world
			if cs > 8.: lo = -70.; hi = maxf(hi, 3600.)
			else:
				if land.org != Vector2.ZERO: lo = 1e9; hi = -1e9
				for q in 25: var y := land.height(p.x + o.x + (q % 5) * (sz + e * 2.) * .25 - e, p.z + o.z + (q / 5) * (sz + e * 2.) * .25 - e); lo = minf(lo, y); hi = maxf(hi, y)
				var pad := (hi - lo) * .4 + cs * 8. + 4.; lo -= pad; hi += pad
		out.append(Vector2(lo, hi))
	return out
func _move_ring(l: int, p: Vector3) -> void: # tight bounds for culling; water tiles with no low ground under them are switched off
	cpos[l] = p; var cs := pow(2, l); var sz := cs * 48.; var og := land.org if land else Vector2.ZERO; var m := cs * 12.
	while rlo.size() <= l: rlo.append([Vector3.INF, og, PackedVector2Array()])
	var gone := INF if rlo[l][1] != og else maxf(absf(rlo[l][0].x - p.x), absf(rlo[l][0].z - p.z)) # one ring a frame ahead of time, or at once when it can wait no longer
	if gone > m or gone > m * .6 and ring_f != Engine.get_process_frames(): ring_f = Engine.get_process_frames(); rlo[l] = [p, og, _ring_heights(p, cs, sz, m + cs * 2.)]
	for k in 16:
		var o := Vector3((k % 4 - 2) * sz, 0, (k / 4 - 2) * sz); var e := cs * 2.; var b: Vector2 = rlo[l][2][k]; var lo := b.x; var hi := b.y
		if l < clip.size() and not clip[l].is_empty(): var t: MeshInstance3D = clip[l][k]; t.position = p; t.custom_aabb = AABB(Vector3(o.x - e, lo - 14., o.z - e), Vector3(sz + e * 2., hi - lo + 28., sz + e * 2.))
		var w: MeshInstance3D = wclip[l][k]; w.position = p; w.custom_aabb = AABB(Vector3(o.x - e, -8., o.z - e), Vector3(sz + e * 2., 16., sz + e * 2.)); w.visible = lo < 3.

func _blade_mesh(blades: int, wd: float, hh: float, seg: int) -> ArrayMesh:
	var v := PackedVector3Array(); var u := PackedVector2Array(); var nr := PackedVector3Array(); var ix := PackedInt32Array(); var r := RandomNumberGenerator.new(); r.seed = 5
	for b in blades:
		var a := r.randf() * TAU; var o := Vector3(cos(a), 0, sin(a)) * r.randf() * .24; var f := r.randf() * TAU; var s := Vector3(cos(f), 0, sin(f)); var d := Vector3(-s.z, 0, s.x); var h := hh * r.randf_range(.65, 1.2); var ln := r.randf_range(.08, .3); var k := v.size()
		for i in seg + 1:
			var t := float(i) / seg; var w := wd * (1. - t * .85); var c := o + Vector3.UP * h * t + d * ln * t * t
			if i < seg: v.append(c - s * w); u.append(Vector2(0, t)); nr.append(d); v.append(c + s * w); u.append(Vector2(1, t)); nr.append(d)
			else: v.append(c); u.append(Vector2(.5, 1)); nr.append(d)
		for i in seg:
			var q := k + i * 2
			if i < seg - 1: ix.append_array([q, q + 1, q + 2, q + 1, q + 3, q + 2])
			else: ix.append_array([q, q + 1, q + 2])
	var arr := []; arr.resize(Mesh.ARRAY_MAX); arr[Mesh.ARRAY_VERTEX] = v; arr[Mesh.ARRAY_NORMAL] = nr; arr[Mesh.ARRAY_TEX_UV] = u; arr[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr); return m

const GT := [6., 12., 28.]
func _grass() -> void:
	if FileAccess.file_exists("res://world/grassmap.bin"): gmap = FileAccess.get_file_as_bytes("res://world/grassmap.bin").decompress(512 * 512, FileAccess.COMPRESSION_DEFLATE)
	for lv in 3:
		var tile := GT[lv] as float; var ct := [600, 880, 1150][lv] as int; var rad := [3, 4, 4][lv] as int
		var m := (mat("grass") if lv == 0 else mat("grass").duplicate()) as ShaderMaterial
		m.set_shader_parameter("reach", [18.5, 46., 116.][lv]); m.set_shader_parameter("inner", [0., 15., 40.][lv]); m.set_shader_parameter("tall", [1., 1.05, 1.15][lv]); mats["grass%d" % lv] = m
		var mesh := _blade_mesh([7, 6, 5][lv], [.013, .026, .060][lv], .46, [3, 1, 1][lv]); mesh.surface_set_material(0, m)
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = mesh; mm.instance_count = ct; var r := RandomNumberGenerator.new(); r.seed = 9
		for i in ct: mm.set_instance_transform(i, Transform3D(Basis(), Vector3(r.randf() * tile, 0, r.randf() * tile)))
		for y in range(-rad, rad + 1): for x in range(-rad, rad + 1):
			if Vector2(x, y).length() > rad + .6: continue
			var g := MultiMeshInstance3D.new(); g.multimesh = mm; g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; g.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; g.set_meta("o", Vector2i(x, y)); add_child(g); g.set_meta("lv", lv); (grass_n if lv < 2 else grass_f).append(g)

	# low plants, the wide world only: seven cards to a rosette, each in two lengths so that it can droop. UV.x across, UV2 = which card, how far along it
	var cv := SurfaceTool.new(); cv.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in 7:
		for q: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, .5), Vector2(0, 0), Vector2(1, .5), Vector2(0, .5), Vector2(0, .5), Vector2(1, .5), Vector2(1, 1), Vector2(0, .5), Vector2(1, 1), Vector2(0, 1)]: cv.set_normal(Vector3.UP); cv.set_uv(Vector2(q.x, 0)); cv.set_uv2(Vector2(k / 7., q.y)); cv.add_vertex(Vector3(q.x, q.y, k * .1))
	mat("cover").set_shader_parameter("low_tex", load("res://textures/cover.png")); cv.set_material(mat("cover")); var cm := MultiMesh.new(); cm.transform_format = MultiMesh.TRANSFORM_3D; cm.mesh = cv.commit(); cm.instance_count = 170; var cr := RandomNumberGenerator.new(); cr.seed = 33
	for i in 170: cm.set_instance_transform(i, Transform3D(Basis(), Vector3(cr.randf() * CT, 0, cr.randf() * CT)))
	for y in range(-4, 5): for x in range(-4, 5):
		if Vector2(x, y).length() > 4.3: continue
		var g := MultiMeshInstance3D.new(); g.multimesh = cm; g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; g.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; g.set_meta("o", Vector2i(x, y)); g.visible = false; add_child(g); covers.append(g)

	# loose stones, near and nearer: same idea, a rock in place of a tuft
	for lv in 2:
		var rk := SphereMesh.new(); rk.radius = 1.; rk.height = 2.; rk.radial_segments = [9, 6][lv]; rk.rings = [5, 3][lv]; var st := SurfaceTool.new(); st.create_from(rk, 0); st.deindex(); var am := st.commit(); var md := MeshDataTool.new(); md.create_from_surface(am, 0); var nz := func(v: Vector3) -> Vector3: return v * (1. + .30 * sin(v.x * 3.1 + 1.) * cos(v.z * 2.7) + .16 * sin(v.y * 5. + v.x * 4.))
		for i in range(0, md.get_vertex_count(), 3):
			var a: Vector3 = nz.call(md.get_vertex(i)); var b: Vector3 = nz.call(md.get_vertex(i + 1)); var c: Vector3 = nz.call(md.get_vertex(i + 2)); var n := (c - a).cross(b - a).normalized()
			for k in 3: md.set_vertex(i + k, [a, b, c][k]); md.set_vertex_normal(i + k, (n * .75 + [a, b, c][k].normalized() * .6).normalized())
		am.clear_surfaces(); md.commit_to_surface(am); var m := mat("pebble").duplicate() as ShaderMaterial; m.set_shader_parameter("reach", PR[lv]); mats["pebble%d" % lv] = m; am.surface_set_material(0, m)
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = am; mm.instance_count = 420; var r := RandomNumberGenerator.new(); r.seed = 21 + lv
		for i in 420: mm.set_instance_transform(i, Transform3D(Basis(), Vector3(r.randf() * PT[lv], 0, r.randf() * PT[lv])))
		for y in range(-2, 3): for x in range(-2, 3):
			var g := MultiMeshInstance3D.new(); g.multimesh = mm; g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; g.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; g.set_meta("o", Vector2i(x, y)); g.set_meta("lv", lv); add_child(g); stones.append(g)

const CT := 13.
var covers := []
const PT := [10., 30.]
const PR := [20., 58.]
var stones := []
var grass_on := 2
var gmap: PackedByteArray # 8 m cells: does any grass grow here? lets whole tiles be skipped over streets, sea and snow
func _grassy(x: float, z: float, T: float) -> bool:
	if land and land.away(x, z): return land.look(0, x + land.org.x, z + land.org.y).a > .1
	if x < -2048.: return x > X0 and absf(z) < 2048. and maxf(maxf(height(x, z), height(x + T, z + T)), maxf(height(x + T, z), height(x, z + T))) > 1. # the second island keeps no such map
	if gmap.is_empty(): return true
	for i in range(floori((x + 2048.) / 8.), floori((x + T + 2048.) / 8.) + 1): for j in range(floori((z + 2048.) / 8.), floori((z + T + 2048.) / 8.) + 1): if i >= 0 and j >= 0 and i < 512 and j < 512 and gmap[j * 512 + i] > 0: return true
	return false
func set_grass(on: int) -> void:
	grass_on = on
	for q in [grass_n, grass_f, covers]: for g in q: g.set_meta("c", Vector2i(9999, 0))

var eye := Vector3.ZERO
func update(cam: Vector3, delta: float) -> void:
	var z := Time.get_ticks_usec(); eye = cam; land.update(delta, cam); z = slow(z, "land"); _canopies(); z = slow(z, "canopies")
	for l in cpos.size(): var s := pow(2, l + 1); var cp := Vector3(snappedf(cam.x, s), 0, snappedf(cam.z, s)); if cp != cpos[l]: _move_ring(l, cp)
	for q in [grass_n, grass_f]:
		for g in q:
			var T: float = GT[g.get_meta("lv")]; var c: Vector2i = Vector2i(floori(cam.x / T), floori(cam.z / T)) + (g.get_meta("o") as Vector2i)
			if g.get_meta("c", Vector2i(9999, 0)) != c: g.set_meta("c", c); var p := Vector3(c.x * T, 0, c.y * T); g.position = p; var h := height(p.x + T * .5, p.z + T * .5); g.custom_aabb = AABB(Vector3(-1, h - T * .7 - 3, -1), Vector3(T + 2, T * 1.4 + 6, T + 2)); g.visible = grass_on > (0 if g.get_meta("lv") < 2 else 1) and _grassy(p.x, p.z, T)
	for g in covers:
		var c: Vector2i = Vector2i(floori(cam.x / CT), floori(cam.z / CT)) + (g.get_meta("o") as Vector2i)
		if g.get_meta("c", Vector2i(9999, 0)) != c: g.set_meta("c", c); var p := Vector3(c.x * CT, 0, c.y * CT); g.position = p; var h := height(p.x + CT * .5, p.z + CT * .5); g.custom_aabb = AABB(Vector3(-2, h - CT * .8 - 3, -2), Vector3(CT + 4, CT * 1.6 + 6, CT + 4)); g.visible = grass_on > 0 and h > 1. and land != null and land.away(p.x, p.z)
	for g in stones:
		var T: float = PT[g.get_meta("lv")]; var c: Vector2i = Vector2i(floori(cam.x / T), floori(cam.z / T)) + (g.get_meta("o") as Vector2i)
		if g.get_meta("c", Vector2i(9999, 0)) != c: g.set_meta("c", c); var p := Vector3(c.x * T, 0, c.y * T); g.position = p; var h := height(p.x + T * .5, p.z + T * .5); g.custom_aabb = AABB(Vector3(-1, h - T * .8 - 3, -1), Vector3(T + 2, T * 1.6 + 6, T + 2)); g.visible = grass_on > 0 and h > -8.
	z = slow(z, "rings"); stream(); z = slow(z, "stream")
	time_acc -= delta
	if time_acc < 0: time_acc = .2; _lights(); z = slow(z, "lights")
	var t := Time.get_ticks_msec() * .001
	for l in pool:
		var tg: float = l.get_meta("t", 0.0); var e: float = move_toward(l.get_meta("e", 0.0), tg, delta * 3.0); l.set_meta("e", e); l.visible = e > .01
		if l.visible: l.light_energy = e * (1.0 if l.get_meta("k", "") not in ["fire", "beacon"] else .86 + .14 * sin(t * 11. + l.position.x) * sin(t * 7.3 + l.position.z))
		elif l.has_meta("next"): var nx: Array = l.get_meta("next"); l.remove_meta("next"); _assign(l, nx)

const LK := {holy = [Color(1, .84, .52), 24., 3.6], fel = [Color(.42, 1, .14), 24., 4.4], lava = [Color(1, .40, .10), 26., 4.6], deep = [Color(1, .60, .26), 40., 16.], beacon = [Color(1, .60, .30), 62., 9.], fire = [Color(1, .58, .26), 13., 3.4], warm = [Color(1, .72, .42), 15., 2.2], cool = [Color(.45, .85, 1), 17., 2.4], street = [Color(1, .82, .60), 15., 3.6], home = [Color(1, .76, .46), 9., 1.7], shop = [Color(1, .95, .86), 17., 1.7], stall = [Color(1, .55, .35), 9., 2.4], lantern = [Color(1, .8, .5), 9., 1.], hot = [Color(1, .55, .25), 20., 2.2], glow = [Color(.36, .78, 1), 13., .85], glim = [Color(.50, 1, .20), 17., 1.1]}
func _lit(k: String) -> float: # lanterns in the open are lit at dusk
	match k:
		"street": return night
		"beacon": return .12 + .88 * night
		"warm", "cool": return lerpf(.22, 1., maxf(smoothstep(.05, .45, night), indoor))
	return 1.
func _assign(l: OmniLight3D, q: Array) -> void:
	var k: Array = LK.get(q[1], LK.warm); l.position = q[0]; l.light_color = k[0]; l.omni_range = k[1]; l.set_meta("k", q[1]); l.set_meta("q", q); l.set_meta("t", k[2] * _lit(q[1]))

func _lights() -> void:
	var c := Vector2i(floori(focus.x / 32.), floori(focus.z / 32.)); var a := []
	for y in range(-2, 3): for x in range(-2, 3):
		for q in lights_cells.get(c + Vector2i(x, y), []):
			if q[1] == "street" and night < .05: continue
			a.append([focus.distance_squared_to(q[0]) * (1.0 if absf(q[0].y - focus.y) < 7 else 3.0), q])
	a.sort_custom(func(p, q): return p[0] < q[0]); a = a.slice(0, pool.size()); var want := {}
	for q in a: want[q[1]] = true
	var freep: Array[OmniLight3D] = []
	for l in pool:
		if l.get_meta("t", 0.0) > 0 and want.has(l.get_meta("q", [])): want.erase(l.get_meta("q")); l.set_meta("t", LK.get(l.get_meta("k"), LK.warm)[2] * _lit(l.get_meta("k")))
		else: l.set_meta("t", 0.0); l.remove_meta("next") if l.has_meta("next") else null; freep.append(l)
	for q in a:
		if want.has(q[1]) and freep.size() > 0:
			var l: OmniLight3D = freep.pop_back()
			if l.get_meta("e", 0.0) <= .01: _assign(l, q[1])
			else: l.set_meta("next", q[1])
