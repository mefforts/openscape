class_name Ways extends RefCounted
## The towns of the wide world and the roads between them, as tools/ways.py laid them. Everything here is in true metres.
## A point of a road is x, height, z, half its width; width 0 ends a run, below 0 means a bridge from this point to the next.
const MOST := 6000 # points sent to the graphics card for one tile
const HALF := 262144.
var towns: Array = []
var pts: PackedFloat32Array
var piece: PackedInt32Array # start, count of each piece of road
var box: PackedFloat32Array # and the box round it: x0 z0 x1 z1
var off: PackedInt32Array # by squares of 8 km: where its list of pieces starts
var ids: PackedInt32Array
var near_towns := {} # square of 16 km -> towns

func setup() -> void:
	if not FileAccess.file_exists("res://world/ways.bin"): off.resize(4097); return
	towns = JSON.parse_string(FileAccess.get_file_as_string("res://world/ways.json")).towns
	var f := FileAccess.get_file_as_bytes("res://world/ways.bin"); var b := f.slice(4).decompress(f.decode_s32(0), FileAccess.COMPRESSION_DEFLATE); var n := b.decode_s32(0); var c := b.decode_s32(4); var o := 16
	pts = b.slice(o, o + n * 16).to_float32_array(); o += n * 16; piece = b.slice(o, o + c * 8).to_int32_array(); o += c * 8; box = b.slice(o, o + c * 16).to_float32_array(); o += c * 16; off = b.slice(o, o + 4097 * 4).to_int32_array(); ids = b.slice(o + 4097 * 4).to_int32_array()
	for i in towns.size(): towns[i].i = i; towns[i].ends = int(towns[i].ends); near_towns.get_or_add(Vector2i(floori(towns[i].x / 16384.), floori(towns[i].q / 16384.)), []).append(towns[i])
func pieces(x: float, z: float, r: float) -> Dictionary: # those whose box comes within r of a place
	var out := {}; if ids.is_empty(): return out
	for j in range(clampi(floori((z - r + HALF) / 8192.), 0, 63), clampi(floori((z + r + HALF) / 8192.), 0, 63) + 1): for i in range(clampi(floori((x - r + HALF) / 8192.), 0, 63), clampi(floori((x + r + HALF) / 8192.), 0, 63) + 1):
		var q := j * 64 + i
		for k in range(off[q], off[q + 1]): var p := ids[k]; if box[p * 4] < x + r and box[p * 4 + 2] > x - r and box[p * 4 + 1] < z + r and box[p * 4 + 3] > z - r: out[p] = true
	return out
func within(x: float, z: float, r: float) -> PackedFloat32Array: # what shaders/land.glsl needs for a tile
	var out := PackedFloat32Array()
	for t in towns: if absf(t.x - x) < r + 200. and absf(t.q - z) < r + 200.: out.append_array([t.x, t.y, t.q, 1000. + t.r])
	for p: int in pieces(x, z, r):
		if out.size() / 4 + piece[p * 2 + 1] >= MOST: break
		out.append_array(pts.slice(piece[p * 2] * 4, (piece[p * 2] + piece[p * 2 + 1]) * 4)); out[out.size() - 1] = 0.
	return out
## how far a place is from the nearest road's middle, out to r; and from the edge of the nearest town, below nought inside it. Give it what within() found
static func clear(near: PackedFloat32Array, x: float, z: float) -> float:
	var best := 1e6; var n := near.size() / 4
	for i in n:
		var o := i * 4; var w := near[o + 3]
		if w == 0.: continue
		var dx := x - near[o]; var dz := z - near[o + 2]
		if w >= 1000.: best = minf(best, sqrt(dx * dx + dz * dz) - w + 1000.); continue
		var ax := near[o + 4] - near[o]; var az := near[o + 6] - near[o + 2]; var t := clampf((dx * ax + dz * az) / maxf(ax * ax + az * az, .01), 0., 1.); dx -= ax * t; dz -= az * t; best = minf(best, sqrt(dx * dx + dz * dz) - absf(w))
	return best
func town_at(x: float, z: float, r: float): # the nearest town within r, or null
	var best = null; var bd := r; var c := Vector2i(floori(x / 16384.), floori(z / 16384.))
	for j in range(-1, 2): for i in range(-1, 2): for t in near_towns.get(c + Vector2i(i, j), []):
		var d := Vector2(t.x - x, t.q - z).length(); if d < bd: bd = d; best = t
	return best
