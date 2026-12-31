class_name People extends Node3D
## The townsfolk. tools/people.py makes the figures, tools/crowd.py decides who is where and lays the footpaths, shaders/people.gdshader does the walking.
## All this has to do is hand the graphics card everyone who could be in view, and only when the player has moved on a little.
const NEAR := 17. # metres: nearer than this, the full figure
const SHADE := 42. # and beyond this, nobody could make out a shadow
const FAR := 170.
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
var count := 0 # how many are in reach just now
var close := PackedInt32Array() # those near enough to matter to the ear and to talk to, as places in folk
var din := 0. # how full of voices the air is, 0 to 1

func setup(world: World) -> void:
	w = world; var f := FileAccess.open("res://models/people.bin", FileAccess.READ); var n := f.get_32(); var head: Array = JSON.parse_string(f.get_buffer(n).get_string_from_utf8()); var b := f.get_buffer(f.get_length() - 4 - n)
	var paths: ImageTexture = null
	if FileAccess.file_exists("res://world/crowd.bin"):
		var g := FileAccess.get_file_as_bytes("res://world/crowd.bin").decompress_dynamic(64000000, FileAccess.COMPRESSION_DEFLATE); var pw := g.decode_u32(0); var ph := g.decode_u32(4); var e := 12 + pw * ph * 16; way = g.slice(12, e).to_float32_array(); wide = pw; paths = ImageTexture.create_from_image(Image.create_from_data(pw, ph, false, Image.FORMAT_RGBAF, g.slice(12, e))); folk = g.slice(e, e + g.decode_u32(8) * STRIDE * 4).to_float32_array()
	for i in range(0, head.size(), 2):
		names.append(head[i][0]); var ms := []; var mm := []
		for k in 3: # the full figure, the simple one with a shadow, the simple one without
			var mt := ShaderMaterial.new(); mt.shader = load("res://shaders/people.gdshader"); mt.set_shader_parameter("near_far", [Vector2(0, NEAR), Vector2(NEAR, SHADE), Vector2(SHADE, FAR)][k]); mt.set_shader_parameter("arms", {guard = Vector2(0, 0), suit = Vector2(1, .35), goodwife = Vector2(.12, 1)}.get(head[i][0], Vector2.ONE)); mt.set_shader_parameter("paths", paths)
			var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.use_custom_data = true; m.mesh = _mesh(b, head[i + mini(k, 1)]); m.instance_count = CAP[k]; m.visible_instance_count = 0
			var mi := MultiMeshInstance3D.new(); mi.multimesh = m; mi.material_override = mt; mi.custom_aabb = AABB(Vector3(-FAR, -60, -FAR), Vector3(FAR * 2, 160, FAR * 2)); mi.top_level = true; mi.visible = false; if k == 2: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(mi); ms.append(mt); mm.append(mi)
		mats.append(ms); mms.append(mm)

# ---- people of the wide world's towns: rows of their own for the paths, and a fixed stretch of folk for each town
const GROW := 12 # paths a town may have
const GMAX := 70 # and people
const GS := 5 # as many towns at once as towns.gd keeps up, and one place of quarters.gd
const GW := 128 # points to a path
var g_img: Image; var g_tex: ImageTexture; var g_way := PackedFloat32Array(); var g_at := -1
func guests(slot: int, rows: Array, who: Array, at: Vector3) -> void: # rows: PackedFloat32Array of GW points (x y z room); who: rows of STRIDE numbers, path numbers counted from this town's first. Nobody = the town has gone
	if g_at < 0:
		if blocks.is_empty(): _sort()
		g_at = folk.size(); folk.resize(g_at + GS * GMAX * STRIDE); g_img = Image.create_empty(GW, GS * GROW, false, Image.FORMAT_RGBAF); g_way.resize(GW * GS * GROW * 4); g_tex = ImageTexture.create_from_image(g_img)
		for i in GS: blocks.append([0., 0., -1e9, []])
		for m in mats: for mt in m: mt.set_shader_parameter("guests", g_tex)
	for r in mini(rows.size(), GROW): var o := (slot * GROW + r) * GW * 4; for i in GW * 4: g_way[o + i] = rows[r][i]
	g_img.set_data(GW, GS * GROW, false, Image.FORMAT_RGBAF, g_way.to_byte_array()); g_tex.update(g_img); var ids := []; var n := mini(who.size(), GMAX)
	for i in n:
		var o := g_at + (slot * GMAX + i) * STRIDE; ids.append(o)
		for k in STRIDE: folk[o + k] = who[i][k]
		if who[i][4] >= 0.: folk[o + 4] = 100000. + slot * GROW + who[i][4]
	blocks[blocks.size() - GS + slot] = [at.x, at.z, 150. if n else -1e9, ids]; last = Vector3(INF, 0, 0)
func _way(row: int, i: int) -> Vector3:
	if row >= 100000: var a := ((row - 100000) * GW + i % GW) * 4; return Vector3(g_way[a], g_way[a + 1], g_way[a + 2])
	var o := (row * wide + i % wide) * 4; return Vector3(way[o], way[o + 1], way[o + 2])
func _mesh(b: PackedByteArray, h: Array) -> ArrayMesh: # position 3, normal 3, uv 2, layer and glow 2, colour 4, joints 4
	var nv := int(h[1]); var ni := int(h[2]); var at := int(h[3]); var d := b.slice(at, at + nv * 72).to_float32_array(); var ix := b.slice(at + nv * 72, at + nv * 72 + ni * 4).to_int32_array()
	var p := PackedVector3Array(); var nn := PackedVector3Array(); var uv := PackedVector2Array(); var u2 := PackedVector2Array(); var c := PackedColorArray(); var j := PackedFloat32Array(); p.resize(nv); nn.resize(nv); uv.resize(nv); u2.resize(nv); c.resize(nv); j.resize(nv * 4)
	for i in nv: var o := i * 18; p[i] = Vector3(d[o], d[o + 1], d[o + 2]); nn[i] = Vector3(d[o + 3], d[o + 4], d[o + 5]); uv[i] = Vector2(d[o + 6], d[o + 7]); u2[i] = Vector2(d[o + 8], d[o + 9]); c[i] = Color(d[o + 10], d[o + 11], d[o + 12], d[o + 13]); j[i * 4] = d[o + 14]; j[i * 4 + 1] = d[o + 15]; j[i * 4 + 2] = d[o + 16]; j[i * 4 + 3] = d[o + 17]
	for i in range(0, ni, 3): var q := ix[i]; ix[i] = ix[i + 2]; ix[i + 2] = q
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = p; a[Mesh.ARRAY_NORMAL] = nn; a[Mesh.ARRAY_TEX_UV] = uv; a[Mesh.ARRAY_TEX_UV2] = u2; a[Mesh.ARRAY_COLOR] = c; a[Mesh.ARRAY_CUSTOM0] = j; a[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT); return m

## crowd.bin, per person: 0 figure, 1 middle x, 2 middle z, 3 reach, 4..15 the instance transform, 16..19 the dyes, 20 walking, 21 height, 22..24 spare
func update(d: float, eye: Vector3) -> void:
	clock += d
	for m in mats:
		for mt in m: mt.set_shader_parameter("clock", clock)
	var town := 1. - smoothstep(420., 640., Vector2(eye.x - 1180., eye.z - 330.).length()); var s := clampf(lerpf(1., lerpf(.38, .86, town), w.night) - .3 * wet, .2, 1.) # the city never learned to sleep
	if (eye.distance_to(last) < 7. and absf(s - share) < .04 and absf(clock - when) < 2.) or folk.is_empty(): return
	last = eye; share = s; when = clock; _gather(eye)

func _sort() -> void: # by squares of 128 m, so that a step in the castle does not ask after everyone in the city: middle, how far its people may be from it, who
	var d := {}
	for i in range(0, folk.size(), STRIDE): var k := Vector2i(floori(folk[i + 1] / 128.), floori(folk[i + 2] / 128.)); if not d.has(k): d[k] = [k.x * 128. + 64., k.y * 128. + 64., 0., []]
	for i in range(0, folk.size(), STRIDE): var q: Array = d[Vector2i(floori(folk[i + 1] / 128.), floori(folk[i + 2] / 128.))]; q[2] = maxf(q[2], Vector2(folk[i + 1] - q[0], folk[i + 2] - q[1]).length() + folk[i + 3]); q[3].append(i)
	blocks = d.values()
func _gather(eye: Vector3) -> void:
	var bufs := []; var n := []; count = 0; close.clear(); var hum := 0.
	for i in names.size(): bufs.append([PackedFloat32Array(), PackedFloat32Array(), PackedFloat32Array()]); n.append([0, 0, 0])
	if blocks.is_empty(): _sort()
	for b in blocks:
		if Vector2(b[0] - eye.x, b[1] - eye.z).length() > FAR + 10. + b[2]: continue
		for i: int in b[3]:
			var far_ := Vector2(folk[i + 1] - eye.x, folk[i + 2] - eye.z).length() - folk[i + 3]
			if far_ > FAR + 10.: continue
			if folk[i + 14] > share and folk[i + 10] != 6. and folk[i] != 12.: continue # gone home
			if folk[i + 4] > -.5: # a walker: where along the path are they now?
				var u := fposmod(folk[i + 12] + folk[i + 5] * clock, folk[i + 8]) / folk[i + 8]; var row := int(folk[i + 4]); var wn := GW if row >= 100000 else wide; var o := _way(row, mini(int(u * wn), wn - 1)); far_ = Vector2(o.x - eye.x, o.z - eye.z).length()
				if far_ > FAR + 10.: continue
			if far_ < 42.: close.append(i); hum += 1. - far_ / 42.
			var k := int(folk[i]); count += 1; var row := folk.slice(i + 4, i + 20)
			if far_ > SHADE - 10. and n[k][2] < CAP[2]: bufs[k][2].append_array(row); n[k][2] += 1
			if far_ < SHADE + 10. and n[k][1] < CAP[1]: bufs[k][1].append_array(row); n[k][1] += 1
			if far_ < NEAR + 10. and n[k][0] < CAP[0]: bufs[k][0].append_array(row); n[k][0] += 1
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
	var p0 := w.height(at.x, at.z) + .16 if at.y < -900. else at.y; folk = PackedFloat32Array(); blocks.clear(); var dy := [["c23b3b", "2c3444", "3a2418", "e0ac86"], ["e8a33c", "3c5a78", "14100e", "8a5a3c"], ["b08a5c", "8a3040", "7a3a1c", "f0c8a8"], ["3f8f8a", "2c3a5a", "c89858", "f2cdb0"], ["2f3a52", "262e40", "241a16", "c98f68"], ["e0c048", "4a6a8a", "1a1210", "6e4630"], ["2e78c8", "30343e", "4a2c1c", "dca47c"], ["6a5a48", "7a4a3a", "c8c4bc", "e4b896"], ["7a5a9a", "384058", "a85a2c", "f0c4a4"], ["7a6a4c", "8a3a28", "5a3220", "c48a62"], ["d8cbb0", "4a6a7a", "6a3c20", "ecbc98"], ["6a2436", "c8a050", "3a3634", "d8a27c"], ["a8303c", "3a3a42", "2a1c14", "b87c56"], ["6e5a44", "8a7a5c", "3a2a20", "dca888"], ["4c7a5c", "e0d4b8", "8a4a24", "f0c8a8"]]
	var ks := range(from, mini(to, names.size())); for q in ks.size(): var k: int = ks[q]; var d_: Array = dy[k % dy.size()]; var x := at.x + (q - (ks.size() - 1) * .5) * .95; var p := Vector3(x, p0, at.z); folk.append_array(PackedFloat32Array([k, x, at.z, 1., -1, 0, pose, p.x, 1., 0, PI + .15 * sin(q * 2.), p.y, 0, 1., q * .137, p.z, pack(d_[0]), pack(d_[1]), pack(d_[2]), pack(d_[3]), 0, 0, 0, 0, 0]))
	_gather(Vector3(at.x, p0, at.z))
