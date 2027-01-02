class_name Land extends Node3D
## The wide world around the two islands: 512 km by 512 km, made as it is needed. tools/zones.py says what lies where; shaders/land.glsl works out the ground on the
## graphics card, seven levels of it, each a tile that wraps round and is only ever refilled; two levels are read back so that feet, trees and cameras stand on the same ground.
##
## Far from the middle a position in single precision is too coarse to stand still on. So beyond 20 km the world is told a small lie: `org` is taken off every position
## (always whole multiples of 8192 m, which every pattern in the ground repeats on), and whoever travels stays 12 to 20 km from where the islands would be drawn.
const N := 1024
const LEVELS := 7
const HALF := 262144.
const STEP := 8192
var world: World
var org := Vector2.ZERO # what has been taken off: true position = position + org
var zones: Array = []
var form: PackedFloat32Array # height, rise, ridged, rough on the kilometre grid
var rest: PackedFloat32Array
var cols: Array[Image] = []
var own: PackedByteArray
var rd: RenderingDevice
var h_tex: RID; var l_tex: RID; var f_tex: RID; var samp: RID; var sh: RID; var pipe: RID; var uset: RID
var tex_h := Texture2DArrayRD.new(); var tex_l := Texture2DArrayRD.new()
var mid: Array[Vector2i] = [] # middle of each level, in its own cells; true position
var lit_at: Array[float] = [] # when each level was last lit
var got := {} # level -> [middle, heights]
var asked := {}
var sun := Vector3(.4, .6, .3)
var sites := {}
var own_models := []
var zone := {}; var zone_i := -1
var town := {} # the nearest within 6 km
var ok := false
var was := Vector3.ZERO
var clock := 0.; var turn := 0
var wilds: Wilds
var ways := Ways.new(); var w_buf: RID
var spent := 0. # for the tests: what the last frame cost here, ms

func setup(w: World) -> void:
	world = w; w.land = self; ways.setup(); Finds.setup(); var js: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://world/land.json")); zones = js.zones; sites = js.sites; own_models = js.own; var n := int(js.n); var q := n * n
	var raw := FileAccess.get_file_as_bytes("res://world/land.bin").decompress(q * 33, FileAccess.COMPRESSION_DEFLATE); var im: Array[Image] = []
	for i in 2: im.append(Image.create_from_data(n, n, false, Image.FORMAT_RGBAH, raw.slice(q * 8 * i, q * 8 * (i + 1))))
	for i in 4: cols.append(Image.create_from_data(n, n, false, Image.FORMAT_RGBA8, raw.slice(q * 16 + q * 4 * i, q * 16 + q * 4 * (i + 1))))
	own = raw.slice(q * 32); var a: Image = im[0].duplicate(); a.convert(Image.FORMAT_RGBAF); form = a.get_data().to_float32_array(); a = im[1].duplicate(); a.convert(Image.FORMAT_RGBAF); rest = a.get_data().to_float32_array()
	var ct := Texture2DArray.new(); ct.create_from_images(cols); world._refs.append(ct)
	for l in LEVELS: mid.append(Vector2i(1 << 28, 0)); lit_at.append(-99.)
	RenderingServer.global_shader_parameter_set("land_c", ct)
	var fa: Array[PackedByteArray] = [im[0].get_data(), im[1].get_data()]
	RenderingServer.call_on_render_thread(func():
		rd = RenderingServer.get_rendering_device()
		if not rd: return
		var f := RDTextureFormat.new(); f.width = N; f.height = N; f.array_layers = LEVELS; f.texture_type = RenderingDevice.TEXTURE_TYPE_2D_ARRAY; f.format = RenderingDevice.DATA_FORMAT_R32_SFLOAT
		f.usage_bits = RenderingDevice.TEXTURE_USAGE_STORAGE_BIT | RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_TO_BIT
		h_tex = rd.texture_create(f, RDTextureView.new()); f.format = RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM; l_tex = rd.texture_create(f, RDTextureView.new()); rd.texture_clear(l_tex, Color(1, 1, .5, 0), 0, 1, 0, LEVELS); rd.texture_clear(h_tex, Color(-40, 0, 0), 0, 1, 0, LEVELS)
		var g := RDTextureFormat.new(); g.width = n; g.height = n; g.array_layers = 2; g.texture_type = RenderingDevice.TEXTURE_TYPE_2D_ARRAY; g.format = RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT; g.usage_bits = RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_CAN_UPDATE_BIT; f_tex = rd.texture_create(g, RDTextureView.new(), fa)
		var ss := RDSamplerState.new(); ss.mag_filter = RenderingDevice.SAMPLER_FILTER_LINEAR; ss.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR; samp = rd.sampler_create(ss); w_buf = rd.storage_buffer_create(16 + Ways.MOST * 16)
		sh = rd.shader_create_from_spirv((load("res://shaders/land.glsl") as RDShaderFile).get_spirv()); pipe = rd.compute_pipeline_create(sh); var U := []
		for q_ in [[RenderingDevice.UNIFORM_TYPE_IMAGE, 0, [h_tex]], [RenderingDevice.UNIFORM_TYPE_IMAGE, 1, [l_tex]], [RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE, 2, [samp, f_tex]], [RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER, 3, [w_buf]]]:
			var u := RDUniform.new(); u.uniform_type = q_[0]; u.binding = q_[1]; for id in q_[2]: u.add_id(id)
			U.append(u)
		uset = rd.uniform_set_create(U, sh, 0); tex_h.texture_rd_rid = h_tex; tex_l.texture_rd_rid = l_tex; ok = true)
	RenderingServer.force_sync(); RenderingServer.global_shader_parameter_set("land_h", tex_h); RenderingServer.global_shader_parameter_set("land_l", tex_l); _tell(Vector3.ZERO)
func _notification(w: int) -> void:
	if w == NOTIFICATION_PREDELETE and rd: RenderingServer.global_shader_parameter_set("land_h", null); RenderingServer.global_shader_parameter_set("land_l", null)
	if w == NOTIFICATION_PREDELETE and rd: for r in [uset, pipe, sh, samp, h_tex, l_tex, f_tex, w_buf]: if r.is_valid(): rd.free_rid(r)

func _tell(p: Vector3) -> void: RenderingServer.global_shader_parameter_set("land_f", Vector4(org.x, org.y, p.x, p.z))
## Is this place outside the hand-made map?
func away(x: float, z: float) -> bool: return org != Vector2.ZERO or x < World.X0 + 1. or x > 2047. or absf(z) > 2047.

func _fill(k: int, c: Vector2i, job: int, read: bool) -> void:
	var pc := PackedByteArray(); pc.resize(32); pc.encode_s32(0, c.x); pc.encode_s32(4, c.y); pc.encode_s32(8, k); pc.encode_s32(12, job); pc.encode_float(16, sun.x); pc.encode_float(20, sun.y); pc.encode_float(24, sun.z)
	var near := ways.within(c.x * float(2 << k), c.y * float(2 << k), float(N / 2 * (2 << k)) + 140.) if k < 6 else PackedFloat32Array(); var hd := PackedByteArray(); hd.resize(16); hd.encode_s32(0, near.size() / 4); hd.append_array(near.to_byte_array())
	RenderingServer.call_on_render_thread(func():
		rd.buffer_update(w_buf, 0, hd.size(), hd)
		var l := rd.compute_list_begin(); rd.compute_list_bind_compute_pipeline(l, pipe); rd.compute_list_bind_uniform_set(l, uset, 0); rd.compute_list_set_push_constant(l, pc, 32); rd.compute_list_dispatch(l, N / 8, N / 8, 1); rd.compute_list_end()
		if read: rd.texture_get_data_async(h_tex, k, func(d: PackedByteArray): _got.call_deferred(k, c, d)))
func _got(k: int, c: Vector2i, d: PackedByteArray) -> void: got[k] = [c, d.to_float32_array()]; asked.erase(k)

const READ := {0: true, 2: true, 5: true}
## at: where the eye is. all = fill everything now and wait for it (after a jump, and for pictures)
func update(d: float, at: Vector3, all := false) -> void:
	if not ok: return
	var t0 := Time.get_ticks_usec(); clock += d; _tell(at); var near := all or org != Vector2.ZERO or absf(at.x + 3072.) > 4000. or absf(at.z) > 1000. or at.y > 200. or mid[6].x == 1 << 28
	var tx := roundi(at.x + org.x); var tz := roundi(at.z + org.y); var done := false
	for i in LEVELS:
		var k := LEVELS - 1 - i if all else (turn + i) % LEVELS; var cs := 2 << k; var c := Vector2i(roundi(tx / float(cs * 32)) * 32, roundi(tz / float(cs * 32)) * 32); var m := maxi(absi(c.x - mid[k].x), absi(c.y - mid[k].y))
		if m >= (32 if k > 1 or at.y < 900. else 64) and near and (all or not done and not asked.has(k)): 
			mid[k] = c; lit_at[k] = clock; var rb := READ.has(k)
			if rb: asked[k] = true
			_fill(k, c, 0, rb and not all); _fill(k, c, 1, false); done = true
	turn = (turn + 1) % LEVELS
	if not done and near: # the shadows of the hills follow the sun, a level at a time
		var o := 0
		for k in LEVELS: if lit_at[k] < lit_at[o]: o = k
		if clock - lit_at[o] > 3.:
			lit_at[o] = clock; _fill(o, mid[o], 1, false)
	if all:
		asked.clear(); var r := {}
		RenderingServer.call_on_render_thread(func():
			for k in READ: r[k] = rd.texture_get_data(h_tex, k))
		RenderingServer.force_sync(); for k in READ: got[k] = [mid[k], (r[k] as PackedByteArray).to_float32_array()]
	if not wilds: wilds = Wilds.new(); add_child(wilds); wilds.setup(world, self); world.stream(true)
	t0 = world.slow(t0, "ground levels"); wilds.update(at, 0. if all else at.distance_to(was) / maxf(d, .001), all); was = at
	var t = ways.town_at(at.x + org.x, at.z + org.y, 6000.); var paved := Vector4(t.x - org.x, t.q - org.y, t.a, t.r) if t != null else Vector4.ZERO
	for i: int in Finds.near(at.x + org.x, at.z + org.y, 900.): # a quay is paved like the towns of its country, if it is the nearer of the two
		var b: Array = Finds.all[i]; if b[0] == "harbour" and (t == null or Vector2(t.x - b[2], t.q - b[3]).length() > 1500. and Vector2(t.x - at.x - org.x, t.q - at.z - org.y).length() > 900.): paved = Vector4(b[2] - org.x, b[3] - org.y, b[4], 17.)
	var C: Dictionary = Surrounds.city.get(int(t.i), {}) if t != null else {}; RenderingServer.global_shader_parameter_set("city_v", Vector4(t.x - org.x, t.q - org.y, t.r, C.paint) if C.size() else Vector4.ZERO)
	RenderingServer.global_shader_parameter_set("land_v", paved); town = t if t != null else {}
	var z := zone_at(at.x, at.z); zone_i = z; zone = zones[z] if z >= 0 else {}
	spent = (Time.get_ticks_usec() - t0) / 1000.

## how high the ground is at a place outside the hand-made map; from the finest level that has been read back and reaches that far
func height(x: float, z: float) -> float:
	var y := hat(got, x + org.x, z + org.y); return y if not is_nan(y) else broad(x + org.x, z + org.y)[0]
func reads(tx: float, tz: float, r: float) -> bool: # has the ground for r metres round a true position been read back, finely enough to stand trees on?
	if not got.has(2): return false
	var c: Vector2i = got[2][0]; return maxf(absf(tx / 8. - c.x), absf(tz / 8. - c.y)) + r / 8. < 506.
static func hat(got: Dictionary, tx: float, tz: float) -> float: # the same for true positions, and safe for other threads with their own copy of `got`
	for k in READ:
		if not got.has(k): continue
		var g: Array = got[k]; var cs := float(2 << k); var u := tx / cs; var v := tz / cs; var c: Vector2i = g[0]
		if absf(u - c.x) > 508. or absf(v - c.y) > 508.: continue
		var i := floori(u); var j := floori(v); var f := u - i; var w := v - j; var h: PackedFloat32Array = g[1]; var j0 := (j & 1023) * N; var j1 := (j + 1 & 1023) * N; var i0 := i & 1023; var i1 := i + 1 & 1023
		return lerpf(lerpf(h[j0 + i0], h[j0 + i1], f), lerpf(h[j1 + i0], h[j1 + i1], f), w)
	return NAN
static var still := NAN # for tests without a graphics card, which makes the land: it is all this high
func broad(tx: float, tz: float) -> Array: # height, rise, ridged, rough from the kilometre grid
	if not is_nan(still): return [still, 0., 0., 0.]
	var u := clampf((tx + HALF) / 1024. - .5, 0., 510.99); var v := clampf((tz + HALF) / 1024. - .5, 0., 510.99); var i := int(u); var j := int(v); var f := u - i; var g := v - j; var r := []
	for c in 4: var o := (j * 512 + i) * 4 + c; r.append(lerpf(lerpf(form[o], form[o + 4], f), lerpf(form[o + 2048], form[o + 2052], f), g))
	return r
func zone_at(x: float, z: float) -> int: # which zone; -1 = the sea, or the islands' own country
	if not away(x, z): return -1
	var i := clampi(int((x + org.x + HALF) / 1024.), 0, 511); var j := clampi(int((z + org.y + HALF) / 1024.), 0, 511)
	return own[j * 512 + i] if form[(j * 512 + i) * 4] > -14. or height(x, z) > 1.5 else -1 # the square may be mostly sea and the place itself dry
static func sewn(tx: float, tz: float) -> float: return smoothstep(600., 1800., maxf(absf(tx - 2048.), absf(tz - 8192.)) - 3072.) # 0 on the Patchwork, as in common.gdshaderinc
func look(i: int, tx: float, tz: float) -> Color: # one of the four maps of colours: grown over + how much; soil + woods; rock + snow line; leaves
	var u := clampf((tx + HALF) / 1024. - .5, 0., 510.); var v := clampf((tz + HALF) / 1024. - .5, 0., 510.); var a := int(u); var b := int(v); var m := cols[i]; var s := sewn(tx, tz); if s < 1.: u = lerpf(a + clampf((u - a - .5) * 9. + .5, 0., 1.), u, s); v = lerpf(b + clampf((v - b - .5) * 9. + .5, 0., 1.), v, s)
	return m.get_pixel(a, b).lerp(m.get_pixel(a + 1, b), u - a).lerp(m.get_pixel(a, b + 1).lerp(m.get_pixel(a + 1, b + 1), u - a), v - b)

## what `org` should be for someone whose true position this is. Nothing within 20 km of the middle; beyond that they are kept 12 to 20 km out along their longer axis, and near nought on the other
func want(tx: float, tz: float) -> Vector2:
	var big := maxf(absf(tx), absf(tz)); if big < 20480.: return Vector2.ZERO
	var o := Vector2.ZERO; var xl := absf(tx) >= absf(tz)
	for a in 2:
		var t := tx if a == 0 else tz
		if (a == 0) == xl: o[a] = signf(t) * floorf((absf(t) - 12288.) / STEP) * STEP
		else: o[a] = roundf(t / STEP) * STEP
	return o
## called each frame with the traveller; returns how much to take off every position, or nought
func settle(p: Vector3) -> Vector3:
	var l := Vector2(p.x, p.z); var big := maxf(absf(l.x), absf(l.y)); var small := minf(absf(l.x), absf(l.y)); var t := l + org
	if org == Vector2.ZERO:
		if big < 21000.: return Vector3.ZERO
	elif maxf(absf(t.x), absf(t.y)) > 20000. and big > 11800. and big < 21500. and small < 6500.: return Vector3.ZERO
	var n := want(t.x, t.y); if n == org: return Vector3.ZERO
	return shift(n)
func shift(n: Vector2) -> Vector3:
	var by := Vector3(n.x - org.x, 0, n.y - org.y); org = n; was -= by
	if by != Vector3.ZERO and wilds: wilds.moved(by)
	return by
