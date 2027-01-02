class_name Ways extends RefCounted
## The towns of the wide world and the roads between them, as tools/ways.py laid them. Everything here is in true metres.
## A point of a road is x, height, z, half its width; width 0 ends a run, below 0 means a bridge from this point to the next.
const MOST := 6000 # points sent to the graphics card for one tile
const HALF := 262144.
var towns: Array = []
var styles: Array = [] # how each zone builds
var doors := [] # those of gates.gd: country, x, z, height, turned
var span: Array = [-1, 0] # the bridge to the Patchwork: its first piece, and how many
var pts: PackedFloat32Array
var piece: PackedInt32Array # start, count of each piece of road
var box: PackedFloat32Array # and the box round it: x0 z0 x1 z1
var off: PackedInt32Array # by squares of 8 km: where its list of pieces starts
var ids: PackedInt32Array
var near_towns := {} # square of 16 km -> towns

func setup() -> void:
	if not FileAccess.file_exists("res://world/ways.bin"): off.resize(4097); return
	var js: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://world/ways.json")); towns = js.towns; styles = js.ways; span = js.get("span", [-1, 0])
	var f := FileAccess.get_file_as_bytes("res://world/ways.bin"); var b := f.slice(4).decompress(f.decode_s32(0), FileAccess.COMPRESSION_DEFLATE); var n := b.decode_s32(0); var c := b.decode_s32(4); var o := 16
	pts = b.slice(o, o + n * 16).to_float32_array(); o += n * 16; piece = b.slice(o, o + c * 8).to_int32_array(); o += c * 8; box = b.slice(o, o + c * 16).to_float32_array(); o += c * 16; off = b.slice(o, o + 4097 * 4).to_int32_array(); ids = b.slice(o + 4097 * 4).to_int32_array()
	Surrounds.load_()
	for i: int in Surrounds.city: # the fields its houses now stand on are gone
		var C: Dictionary = Surrounds.city[i]; towns[i].sprawl = C.r; var F := []; for k in towns[i].f.size(): if not C.nof.has(float(k)): F.append(towns[i].f[k])
		towns[i].f = F
	if FileAccess.file_exists("res://world/patchwork.json"): var J: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://world/patchwork.json")); doors = J.here + J.there + J.get("more", [])
	for i in towns.size(): towns[i].i = i; towns[i].ends = int(towns[i].ends); near_towns.get_or_add(Vector2i(floori(towns[i].x / 16384.), floori(towns[i].q / 16384.)), []).append(towns[i])
func pieces(x: float, z: float, r: float) -> Dictionary: # those whose box comes within r of a place
	var out := {}; if ids.is_empty(): return out
	for j in range(clampi(floori((z - r + HALF) / 8192.), 0, 63), clampi(floori((z + r + HALF) / 8192.), 0, 63) + 1): for i in range(clampi(floori((x - r + HALF) / 8192.), 0, 63), clampi(floori((x + r + HALF) / 8192.), 0, 63) + 1):
		var q := j * 64 + i
		for k in range(off[q], off[q + 1]): var p := ids[k]; if box[p * 4] < x + r and box[p * 4 + 2] > x - r and box[p * 4 + 1] < z + r and box[p * 4 + 3] > z - r: out[p] = true
	return out
func within(x: float, z: float, r: float) -> PackedFloat32Array: # what shaders/land.glsl needs for a tile
	var out := PackedFloat32Array()
	for t in towns: if absf(t.x - x) < r + t.r + 300. and absf(t.q - z) < r + t.r + 300.: 
		out.append_array([t.x, t.y, t.q, 1000. + t.r]); for q in t.f: out.append_array([q[0], q[2], q[1], q[5], q[3], q[2], q[4], 0.]) # a field is a short, wide, level road
	if r < 1000.: for p: int in pieces(x, z, r + 30.): for s in spots(p): out.append_array([s[1], 0., s[2], 1000. + s[5] * .5]) # trees keep off what stands by the road; the ground is not told
	for q: Array in doors: if absf(q[1] - x) < r + 320. and absf(q[2] - z) < r + 320.: out.append_array([q[1] + sin(q[4]) * 3., q[3], q[2] + cos(q[4]) * 3., (1000. if r < 1000. else 3000.) + 11.]) # level ground before every door, and no tree in the way
	if r < 1000.: for i in range(12, 16): var L: Vector2 = Fray.OLD[i][0]; if absf(L.x - x) < r + 60. and absf(L.y - z) < r + 60.: out.append_array([L.x, 0., L.y, 1036.]) # room to fight in, round the lamps of the lords
	if r < 1000.: for i: int in Finds.near(x, z, r + 560.):
		if Finds.all[i][0] in ["cave", "realm"]: continue
		if Finds.great(i): var g: Array = Finds.all[i]; for q in Greats.FOOT[g[0]]: out.append_array([g[2] + cos(g[4]) * q[0] + sin(g[4]) * q[1], 0., g[3] - sin(g[4]) * q[0] + cos(g[4]) * q[1], 1000. + q[2]]) # along its own outline
		elif Surrounds.at.has(i): # close up to its foot, but not in front of it, nor on the path
			var q: Array = Finds.all[i]; var s: Dictionary = Surrounds.at[i]; var f: float = s.foot; out.append_array([q[2], 0., q[3], 1003. + f]); for e in [[f + 8., 13.], [f + 24., 11.], [f + 42., 11.]]: out.append_array([q[2] + sin(q[4]) * e[0], 0., q[3] + cos(q[4]) * e[0], 1000. + e[1]])
			for e: Array in s.put: if absf(e[1] - x) < r + 20. and absf(e[2] - z) < r + 20.: out.append_array([e[1], 0., e[2], 1001.5])
			out.append_array(s.track)
		else: out.append_array([Finds.all[i][2], 0., Finds.all[i][3], 1018. + Finds.room(i)])
	else: for i: int in Finds.near(x, z, r * 1.5 + 480.): var q: Array = Finds.all[i]; if not q[0] in ["cave", "realm"]:
		out.append_array([q[2], q[5], q[3], 3000. + Finds.room(i)]) # level ground, and nothing said about it
		if Surrounds.at.has(i) and r < 4300.: out.append_array(Surrounds.at[i].swell); out.append_array(Surrounds.at[i].track)
	Surrounds.about(x, z, r, out)
	if r < 1000.: for c: Dictionary in Caves.load_(): if c.has("wide") and absf(c.org[0] - x) < r + 900. and absf(c.org[2] - z) < r + 900.: # nothing grows over a gap in the land, nor before the mouth, nor on the trail
		for h: Array in c.holes: out.append_array([h[0], 0., h[1], 1005. + h[2]])
		for m: Array in c.mouths: for l in [0., 14., 30.]: out.append_array([m[0] - sin(deg_to_rad(m[3])) * l, 0., m[2] - cos(deg_to_rad(m[3])) * l, 1000. + 11.])
		for p: Array in c.put: if p[0] == "wy_cairn": out.append_array([p[1], 0., p[3], 1004.])
	var H := Hold.load_(); if not H.is_empty() and absf(H.x - x) < r + 1700. and absf(H.z - z) < r + 1700.: # the great fortress: level ground under it, and a track up to it
		if r < 1000.: for q in [[118., 30.], [152., 27.], [184., 24.], [-60., 60.]]: out.append_array([H.x + sin(H.yaw) * q[0], H.y, H.z + cos(H.yaw) * q[0], 1000. + q[1]]) # nothing grows where one first sees it
		out.append_array([H.x - sin(H.yaw) * 21., H.level, H.z - cos(H.yaw) * 21., (3000. if r >= 1000. else 1000.) + 135.]); for q in H.track: out.append_array(q)
	if r < 1000.: for i: int in Vistas.near(x, z, r + 90.): var q: Array = Vistas.at[i]; out.append_array([q[1], 0., q[2], 1000. + 44. * float(q[5])]); if q.size() > 7: out.append_array([q[6], 0., q[7], 1030.]) # no trees inside the shapes of the land
	for q: Dictionary in Corners.load_(): if absf(q.x - x) < r + 480. and absf(q.z - z) < r + 480.: # the corners of the Patchwork: level ground, a trodden yard, and the path to it
		out.append_array([q.x, q.y, q.z, (3000. if r >= 1000. else 1000.) + float(q.r) * .92]); if r >= 1000.: out.append_array([q.x, q.y, q.z, 1000. + float(q.r) * .34])
		for v in q.track: out.append_array(v)
	for q: Dictionary in Quarters.load_(): if absf(q.x - x) < r + 480. and absf(q.z - z) < r + 480.: # the six places
		out.append_array([q.x, q.y - .14, q.z, (3000. if r >= 1000. else 1000.) + (q.r if q.up <= 0. else 18.)]); if q.up <= 0. and r >= 1000.: out.append_array([q.x, q.y - .14, q.z, 1056.]) # a hand lower than the paving, or the soil shows through it; # and nothing grows inside it
		for v in q.track: out.append_array(v)
		if r >= 1000.: for v in Quarters.PIT.get(q.id, []): out.append_array([q.x + v[0] * cos(q.yaw) + v[1] * sin(q.yaw), q.y - v[3], q.z - v[0] * sin(q.yaw) + v[1] * cos(q.yaw), 5000. + v[2]]) # cellars and foundry pits: the ground makes room
	for p: int in pieces(x, z, r + 170.):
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
## what stands along one piece of road: [model, x, z, turned, height of the road there, room it needs]. Always the same for the same piece
const HERO := ["wy_inn", "wy_wagon", "wy_tower", "wy_troll", "wy_balloon"]
## places where something happened, and nobody says what (tools/scenes.py). A stretch of country keeps to five of them
const TOLD := ["laststand", "cart", "gauntlet", "duel", "table", "ram", "furrow", "wellhouse", "graves", "gallows", "pyre", "watch", "boat", "mirrorstone", "bridgehead", "throne"]
const SMALL := ["wy_mile", "wy_bench", "wy_cairn", "wy_shrine", "wy_mile", "wy_broken", "wy_cairn", "wy_bench"]
const ROOM := {wy_inn = 13., wy_wagon = 9., wy_tower = 9., wy_troll = 12., wy_balloon = 14., wy_shrine = 5., wy_sign = 4.}
func spots(p: int) -> Array:
	var a := piece[p * 2]; var n := piece[p * 2 + 1]; var out := []; if n < 8: return out
	var h := Wilds.hs(p, 7, 3); var put := func(nm: String, i: int, side: float, off: float) -> void:
		if i < 1 or i >= n - 1: return
		var o := (a + i) * 4; if pts[o + 3] <= 0. or pts[o - 1] < 0.: return
		var d := Vector2(pts[o + 4] - pts[o - 4], pts[o + 6] - pts[o - 2]).normalized(); var c := Vector2(d.y, -d.x) * side; var at := Vector2(pts[o], pts[o + 2]) + c * off
		var t = town_at(at.x, at.y, 760.); if t != null and Vector2(t.x - at.x, t.q - at.y).length() < maxf(t.r, t.get("sprawl", 0.)) + 34.: return
		if Corners.in_way(at.x, at.y): return
		out.append([nm, at.x, at.y, atan2(-c.x, -c.y), pts[o + 1], 13. if nm.begins_with("sc_") else ROOM.get(nm, 3.)])
	if a > 0 and pts[a * 4 - 1] == 0. and h & 1: put.call("wy_sign", 1, 1., 5.2) # where a road begins, others meet it
	if (h >> 2 & 7) < 3: var k: String = HERO[(h >> 5 & 255) % HERO.size()]; put.call(k, 6 + (h >> 13 & 15), 1. if h >> 17 & 1 else -1., ROOM[k] * .5 + 5.4)
	elif (h >> 2 & 7) < 6: # by day or by night, about one to every kilometre and a half of road
		var o := a * 4; var g := Wilds.hs(floori(pts[o] / 36000.), floori(pts[o + 2] / 36000.), 17); put.call("sc_" + TOLD[(g + (h >> 5 & 255) % 5 * 3) % 16], 6 + (h >> 13 & 15), 1. if h >> 17 & 1 else -1., 12.5)
	for i in 3: var g := Wilds.hs(p, i, 5); put.call(SMALL[(g & 255) % SMALL.size()], 2 + i * 9 + (g >> 8 & 7), 1. if g >> 12 & 1 else -1., 4.7 + (g >> 13 & 7) * .16)
	for i in range(2, n, 3): # lamps, close to the towns
		var o := (a + i) * 4; var t = town_at(pts[o], pts[o + 2], 520.); if t != null and Vector2(t.x - pts[o], t.q - pts[o + 2]).length() < t.r + 330.: put.call("wy_lamp", i, 1. if i & 1 else -1., 4.1)
	return out
func town_at(x: float, z: float, r: float): # the nearest town within r, or null
	var best = null; var bd := r; var c := Vector2i(floori(x / 16384.), floori(z / 16384.))
	for j in range(-1, 2): for i in range(-1, 2): for t in near_towns.get(c + Vector2i(i, j), []):
		var d := Vector2(t.x - x, t.q - z).length(); if d < bd: bd = d; best = t
	return best
