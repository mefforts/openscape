class_name People extends Node3D
## The townsfolk. tools/people.py makes the figures, tools/crowd.py decides who is where and lays the footpaths, shaders/people.gdshader does the walking.
## All this has to do is hand the graphics card everyone who could be in view, and only when the player has moved on a little.
const BAND := [Vector4(-2., -1., 25., 27.5), Vector4(25., 27.5, 38., 45.), Vector4(38., 45., 97., 103.), Vector4(97., 103., 400., 470.)] # the full figure, the simple one with a shadow, the same without, the plainest: metres between which each comes and goes. They dissolve into one another (people.gdshader)
const FAR := 106. # as far as people are handed over one by one. Beyond it stand the plainest, by squares, and the card itself leaves out whom one cannot see
const SQUARE := 256.
const STRIDE := 25 # numbers per person in crowd.bin
const CAP := [48, 96, 160]
var w: World
var names: Array[String] = []
var mats := [] # per figure [near, far]
var mms := []
var folk: PackedFloat32Array
var blocks := []
var way: PackedFloat32Array # the footpaths, x y z and how much room there is
var wide := 0
var clock := 0.
var last := Vector3(INF, 0, 0)
var wet := 0. # set by main: how hard it is raining
var share := 1. # how much of the town is out: fewer by night and in the rain
var when := 0.
var had := 1. # the share when they were last handed over
var at_home := true # the islands' own people are on the islands, and nowhere else
var count := 0 # how many are in reach just now
var close := PackedInt32Array() # those near enough to matter to the ear and to talk to, as places in folk
var din := 0. # how full of voices the air is, 0 to 1

func setup(world: World) -> void:
	w = world; var got := load_meshes("res://models/people.bin"); var head: Array = got[0]; var b: PackedByteArray = got[1]
	var paths: ImageTexture = null
	if FileAccess.file_exists("res://world/crowd.bin"):
		var g := FileAccess.get_file_as_bytes("res://world/crowd.bin").decompress_dynamic(64000000, FileAccess.COMPRESSION_DEFLATE); var pw := g.decode_u32(0); var ph := g.decode_u32(4); var e := 12 + pw * ph * 16; way = g.slice(12, e).to_float32_array(); wide = pw; paths = ImageTexture.create_from_image(Image.create_from_data(pw, ph, false, Image.FORMAT_RGBAF, g.slice(12, e))); folk = g.slice(e, e + g.decode_u32(8) * STRIDE * 4).to_float32_array()
	for i in range(0, head.size(), 2):
		names.append(head[i][0]); var ms := []; var mm := []
		plain.append(_plainer(b, head[i + 1]))
		for k in 4:
			var mt := ShaderMaterial.new(); mt.shader = load("res://shaders/people.gdshader"); mt.set_shader_parameter("band", BAND[k]); mt.set_shader_parameter("always", head[i][0] == "guard"); mt.set_shader_parameter("arms", {guard = Vector2(0, 0), suit = Vector2(1, .35), goodwife = Vector2(.12, 1)}.get(head[i][0], Vector2.ONE)); mt.set_shader_parameter("paths", paths)
			if k == 3: ms.append(mt); continue
			var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.use_custom_data = true; m.mesh = _mesh(b, head[i + mini(k, 1)]); m.instance_count = CAP[k]; m.visible_instance_count = 0
			var mi := MultiMeshInstance3D.new(); mi.multimesh = m; mi.material_override = mt; mi.custom_aabb = AABB(Vector3(-FAR, -60, -FAR), Vector3(FAR * 2, 160, FAR * 2)); mi.top_level = true; mi.visible = false; if k != 1: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(mi); ms.append(mt); mm.append(mi)
		mats.append(ms); mms.append(mm)

# ---- people of the wide world's towns: rows of their own for the paths, and a fixed stretch of folk for each town
const GROW := 80 # paths a town may have
const GMAX := 440 # and people
const GS := 6 # as many towns at once as towns.gd keeps up, and one place of quarters.gd
const GW := 128 # points to a path
var g_img: Image; var g_tex: ImageTexture; var g_way := PackedFloat32Array(); var g_at := -1
func guests(slot: int, rows: Array, who: Array, at: Vector3, wide := 150.) -> void: # rows: PackedFloat32Array of GW points (x y z room); who: rows of STRIDE numbers, path numbers counted from this town's first. Nobody = the town has gone
	if g_at < 0:
		if blocks.is_empty(): _sort()
		g_at = folk.size(); folk.resize(g_at + GS * GMAX * STRIDE); g_img = Image.create_empty(GW, GS * GROW, false, Image.FORMAT_RGBAF); g_way.resize(GW * GS * GROW * 4); g_tex = ImageTexture.create_from_image(g_img)
		for i in GS: blocks.append([0., 0., -1e9, []])
		for m in mats: for mt in m: mt.set_shader_parameter("guests", g_tex)
	if rows.size(): # whole stretches at once: number by number this took several thousandths of a second
		var A := PackedFloat32Array(); for r in mini(rows.size(), GROW): A.append_array(rows[r])
		var o := slot * GROW * GW * 4; var W_ := g_way.slice(0, o); W_.append_array(A); W_.append_array(g_way.slice(o + A.size())); g_way = W_
	g_img.set_data(GW, GS * GROW, false, Image.FORMAT_RGBAF, g_way.to_byte_array()); g_tex.update(g_img); var ids := []; var n := mini(who.size(), GMAX)
	if n:
		var F := PackedFloat32Array()
		for i in n: F.append_array(PackedFloat32Array(who[i])); ids.append(g_at + (slot * GMAX + i) * STRIDE)
		for i in n: if F[i * STRIDE + 4] >= 0.: F[i * STRIDE + 4] += 100000. + slot * GROW
		var o := g_at + slot * GMAX * STRIDE; var W_ := folk.slice(0, o); W_.append_array(F); W_.append_array(folk.slice(o + F.size())); folk = W_
	blocks[blocks.size() - GS + slot] = [at.x, at.z, wide if n else -1e9, ids]; last = Vector3(INF, 0, 0); _stand("g%d" % slot, ids)
func moved(by: Vector3) -> void: # the world has been moved under everyone by this much: the towns' people go with it, and nobody is sent away
	last = Vector3(INF, 0, 0); if g_at < 0: return
	for i in range(0, g_way.size(), 4): if g_way[i + 3] != 0. or g_way[i] != 0. or g_way[i + 2] != 0.: g_way[i] -= by.x; g_way[i + 2] -= by.z
	g_img.set_data(GW, GS * GROW, false, Image.FORMAT_RGBAF, g_way.to_byte_array()); g_tex.update(g_img)
	for s in GS:
		var b: Array = blocks[blocks.size() - GS + s]; if b[3].is_empty(): continue
		b[0] -= by.x; b[1] -= by.z
		for o: int in b[3]: folk[o + 1] -= by.x; folk[o + 2] -= by.z; folk[o + 7] -= by.x; folk[o + 15] -= by.z
		_stand("g%d" % s, b[3])
# ---- from afar: everyone at once, a square at a time, never touched again
var plain := [] # the plainest mesh of each figure
var far_mm := {} # square or "gN" -> [instances]
func _plainer(b: PackedByteArray, h: Array) -> ArrayMesh: # the simple figure again, with a seventh of its triangles
	var full := _mesh(b, h); var A := full.surface_get_arrays(0); var im := ImporterMesh.new(); var q := []; q.resize(Mesh.ARRAY_MAX); for k in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_INDEX]: q[k] = A[k]
	im.add_surface(Mesh.PRIMITIVE_TRIANGLES, q); im.generate_lods(60., 25., []); var best: PackedInt32Array = A[Mesh.ARRAY_INDEX]
	for k in im.get_surface_lod_count(0): var ix := im.get_surface_lod_indices(0, k); if ix.size() >= 360 and ix.size() < best.size(): best = ix
	A[Mesh.ARRAY_INDEX] = best; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A, [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT); return m
func _stand(key, ids: Array) -> void:
	for mi: Node in far_mm.get(key, []): mi.queue_free()
	far_mm.erase(key); if ids.is_empty(): return
	var by := {}; var lo := Vector3(1e9, 1e9, 1e9); var hi := -lo
	for i: int in ids:
		var k := int(folk[i]); if not by.has(k): by[k] = PackedFloat32Array()
		by[k].append_array(folk.slice(i + 4, i + 20)); var r := folk[i + 3] + 2.; var y := folk[i + 11]; if folk[i + 4] > -.5: y = _way(int(folk[i + 4]), 0).y
		lo = lo.min(Vector3(folk[i + 1] - r, y - 40., folk[i + 2] - r)); hi = hi.max(Vector3(folk[i + 1] + r, y + 40., folk[i + 2] + r))
	var L := []
	for k: int in by:
		var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.use_custom_data = true; m.mesh = plain[k]; m.instance_count = by[k].size() / 16; m.buffer = by[k]
		var mi := MultiMeshInstance3D.new(); mi.multimesh = m; mi.material_override = mats[k][3]; mi.custom_aabb = AABB(lo, hi - lo); mi.top_level = true; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(mi); L.append(mi)
	far_mm[key] = L
func _way(row: int, i: int) -> Vector3:
	if row >= 100000: var a := ((row - 100000) * GW + i % GW) * 4; return Vector3(g_way[a], g_way[a + 1], g_way[a + 2])
	var o := (row * wide + i % wide) * 4; return Vector3(way[o], way[o + 1], way[o + 2])
static func load_meshes(path: String) -> Array: # [what each mesh is, all of them unpacked]; the form is set down in tools/meshbin.py
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null: return [[], PackedByteArray()]
	var n := f.get_32(); var raw := f.get_32(); var head: Array = JSON.parse_string(f.get_buffer(n).get_string_from_utf8()); return [head, f.get_buffer(f.get_length() - 8 - n).decompress(raw, FileAccess.COMPRESSION_DEFLATE)]
func _mesh(b: PackedByteArray, h: Array) -> ArrayMesh: # position 3, normal 3, uv 2, layer and glow 2, colour 4, joints 4, each as one run
	var nv := int(h[1]); var o := int(h[3])
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = b.slice(o, o + nv * 12).to_vector3_array(); a[Mesh.ARRAY_NORMAL] = b.slice(o + nv * 12, o + nv * 24).to_vector3_array(); a[Mesh.ARRAY_TEX_UV] = b.slice(o + nv * 24, o + nv * 32).to_vector2_array(); a[Mesh.ARRAY_TEX_UV2] = b.slice(o + nv * 32, o + nv * 40).to_vector2_array()
	a[Mesh.ARRAY_COLOR] = b.slice(o + nv * 40, o + nv * 56).to_color_array(); a[Mesh.ARRAY_CUSTOM0] = b.slice(o + nv * 56, o + nv * 72).to_float32_array(); a[Mesh.ARRAY_INDEX] = b.slice(o + nv * 72, o + nv * 72 + int(h[2]) * 4).to_int32_array()
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT); return m

## crowd.bin, per person: 0 figure, 1 middle x, 2 middle z, 3 reach, 4..15 the instance transform, 16..19 the dyes, 20 walking, 21 height, 22..24 spare
func update(d: float, eye: Vector3) -> void:
	clock += d
	for m in mats:
		for mt in m: mt.set_shader_parameter("clock", clock); mt.set_shader_parameter("share", share)
	var town := 1. - smoothstep(420., 640., Vector2(eye.x - 1180., eye.z - 330.).length()); var s := clampf(lerpf(1., lerpf(.38, .86, town), w.night) - .3 * wet, .2, 1.) # the city never learned to sleep
	share = s if d <= 0. or last.x == INF or eye.distance_to(last) > 300. else move_toward(share, s, d * .02) # they go home one by one
	if folk.is_empty(): return
	var home_: bool = w.land == null or w.land.org == Vector2.ZERO
	if home_ != at_home: at_home = home_; last = Vector3(INF, 0, 0); for k in far_mm: if k is Vector2i: for mi: Node3D in far_mm[k]: mi.visible = home_
	if eye.distance_to(last) < 7. and absf(had - share) < .02 and absf(clock - when) < 2.: return
	last = eye; when = clock; had = share; _gather(eye)

func _sort() -> void: # by squares of 128 m, so that a step in the castle does not ask after everyone in the city: middle, how far its people may be from it, who
	var d := {}
	for i in range(0, folk.size(), STRIDE): var k := Vector2i(floori(folk[i + 1] / 128.), floori(folk[i + 2] / 128.)); if not d.has(k): d[k] = [k.x * 128. + 64., k.y * 128. + 64., 0., []]
	for i in range(0, folk.size(), STRIDE): var q: Array = d[Vector2i(floori(folk[i + 1] / 128.), floori(folk[i + 2] / 128.))]; q[2] = maxf(q[2], Vector2(folk[i + 1] - q[0], folk[i + 2] - q[1]).length() + folk[i + 3]); q[3].append(i)
	blocks = d.values(); var S := {}
	for k: Vector2i in d: (S.get_or_add(Vector2i(floori(k.x * 128. / SQUARE), floori(k.y * 128. / SQUARE)), []) as Array).append_array(d[k][3])
	for k in S: _stand(k, S[k])
func _gather(eye: Vector3) -> void:
	var bufs := []; var n := []; count = 0; close.clear(); var hum := 0.
	for i in names.size(): bufs.append([PackedFloat32Array(), PackedFloat32Array(), PackedFloat32Array()]); n.append([0, 0, 0])
	if blocks.is_empty(): _sort()
	for bi in blocks.size():
		var b: Array = blocks[bi]; if not at_home and (g_at < 0 or bi < blocks.size() - GS): continue
		if Vector2(b[0] - eye.x, b[1] - eye.z).length() > FAR + 10. + b[2]: continue
		for i: int in b[3]:
			var far_ := Vector2(folk[i + 1] - eye.x, folk[i + 2] - eye.z).length() - folk[i + 3]
			if far_ > FAR + 10.: continue
			if folk[i + 14] > share + .07 and folk[i + 10] != 6. and folk[i] != 12.: continue # gone home
			if folk[i + 4] > -.5: # a walker: where along the path are they now?
				var u := fposmod(folk[i + 12] + folk[i + 5] * clock, folk[i + 8]) / folk[i + 8]; var row := int(folk[i + 4]); var wn := GW if row >= 100000 else wide; var o := _way(row, mini(int(u * wn), wn - 1)); far_ = Vector2(o.x - eye.x, o.z - eye.z).length()
				if far_ > FAR + 10.: continue
			if far_ < 42. and (folk[i + 14] <= share or folk[i + 10] == 6. or folk[i] == 12.): close.append(i); hum += 1. - far_ / 42.
			var k := int(folk[i]); count += 1; var row := folk.slice(i + 4, i + 20)
			if far_ > 28. and n[k][2] < CAP[2]: bufs[k][2].append_array(row); n[k][2] += 1
			if far_ < 55. and n[k][1] < CAP[1]: bufs[k][1].append_array(row); n[k][1] += 1
			if far_ < 37. and n[k][0] < CAP[0]: bufs[k][0].append_array(row); n[k][0] += 1
	din = clampf(hum / 16., 0., 1.)
	for k in names.size(): for q in 3:
		var mi: MultiMeshInstance3D = mms[k][q]; mi.visible = n[k][q] > 0
		if n[k][q] == 0: continue
		var bf: PackedFloat32Array = bufs[k][q]; bf.resize(CAP[q] * 16); mi.multimesh.buffer = bf; mi.multimesh.visible_instance_count = n[k][q]; mi.global_position = Vector3.ZERO; mi.custom_aabb = AABB(eye - Vector3(FAR, 80, FAR), Vector3(FAR * 2, 200, FAR * 2))

## where someone's feet are now
func spot(i: int) -> Vector3:
	if folk[i + 4] < -.5: return Vector3(folk[i + 7], folk[i + 11], folk[i + 15])
	var u := fposmod(folk[i + 12] + folk[i + 5] * clock, folk[i + 8]) / folk[i + 8]; var row := int(folk[i + 4]); u *= GW if row >= 100000 else wide; return _way(row, int(u)).lerp(_way(row, int(u) + 1), u - floorf(u))
## the person within arm's reach whom the player is most nearly facing, or -1
func beside(p: Vector3, yaw: float) -> int:
	var best := -1; var score := 2.6; var f := Vector3(-sin(yaw), 0, -cos(yaw))
	for i in close:
		var v := spot(i) - p; if absf(v.y) > 1.6: continue
		v.y = 0; var l := v.length(); var s := l - .8 * f.dot(v / maxf(l, .05)); if l < 2.8 and s < score: score = s; best = i
	return best

static func pack(c: String) -> float: return float(c.hex_to_int())
## for pictures: one of each, side by side
func parade(at: Vector3, pose: int, from := 0, to := 99) -> void:
	var p0 := w.height(at.x, at.z) + .16 if at.y < -900. else at.y; folk = PackedFloat32Array(); blocks.clear(); g_at = -1; for k in far_mm.keys(): _stand(k, [])
	var dy := [["c23b3b", "2c3444", "3a2418", "e0ac86"], ["e8a33c", "3c5a78", "14100e", "8a5a3c"], ["b08a5c", "8a3040", "7a3a1c", "f0c8a8"], ["3f8f8a", "2c3a5a", "c89858", "f2cdb0"], ["2f3a52", "262e40", "241a16", "c98f68"], ["e0c048", "4a6a8a", "1a1210", "6e4630"], ["2e78c8", "30343e", "4a2c1c", "dca47c"], ["6a5a48", "7a4a3a", "c8c4bc", "e4b896"], ["7a5a9a", "384058", "a85a2c", "f0c4a4"], ["7a6a4c", "8a3a28", "5a3220", "c48a62"], ["d8cbb0", "4a6a7a", "6a3c20", "ecbc98"], ["6a2436", "c8a050", "3a3634", "d8a27c"], ["a8303c", "3a3a42", "2a1c14", "b87c56"], ["6e5a44", "8a7a5c", "3a2a20", "dca888"], ["4c7a5c", "e0d4b8", "8a4a24", "f0c8a8"]]
	var ks := range(from, mini(to, names.size())); for q in ks.size(): var k: int = ks[q]; var d_: Array = dy[k % dy.size()]; var x := at.x + (q - (ks.size() - 1) * .5) * .95; var p := Vector3(x, p0, at.z); folk.append_array(PackedFloat32Array([k, x, at.z, 1., -1, 0, pose, p.x, 1., 0, PI + .15 * sin(q * 2.), p.y, 0, 1., q * .137, p.z, pack(d_[0]), pack(d_[1]), pack(d_[2]), pack(d_[3]), 0, 0, 0, 0, 0]))
	_gather(get_viewport().get_camera_3d().global_position)
