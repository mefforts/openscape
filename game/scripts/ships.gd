class_name Ships extends Node3D
## Sails near the shores, skyships over the roads, and one moored above every first town. tools/lanes.py says where; where each is now follows from the clock alone, so nothing has to be kept
const SPEED := [3.4, 5.2, 17.] # sloop, galleon, skyship, in metres a second
const SEE := [1500., 3600., 6500.]
const GAP := 7000. # metres between skyships on one line
const HOME := [[1180., 330., 620., 285.]] # and round the tall city: middle, radius, height
var w: World
var clock := 0.
var sea := {} # square of 4 km -> rings
var air: Array = []
var moor: Array = []
var up := {} # name -> [node, propeller, kind]
var want := {}
var idle: Array = [[], [], []]
var next := 0.
func setup(world: World) -> void:
	w = world; if not FileAccess.file_exists("res://world/lanes.json") or not w.land: set_process(false); return
	var js: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://world/lanes.json")); air = js.air; clock = 400.
	for q in js.sea: sea.get_or_add(Vector2i(floori(q[0] / 4096.), floori(q[1] / 4096.)), []).append(q)
	for q in js.moor: moor.append(w.land.ways.towns[int(q)])
func _make(kind: int) -> Array:
	if idle[kind].size(): var o: Array = idle[kind].pop_back(); o[0].visible = true; return o
	var n := Node3D.new(); add_child(n); var a := w.load_asset(["sh_sloop", "sh_galleon", "sh_skyship"][kind]); var near: float = [150., 260., 320.][kind]; var prop: MeshInstance3D = null
	for part in [["mesh", 0., near], ["det", 0., near * .4], ["far", near, 0.]]:
		if a[part[0]] == null: continue
		var m := MeshInstance3D.new(); m.mesh = a[part[0]]; m.visibility_range_begin = part[1]; m.visibility_range_end = part[2] if a.far or part[0] != "mesh" else 0.; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if part[0] == "mesh" else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.add_child(m)
	if kind == 2:
		for an in a.anchors: if an[0] == "prop": prop = MeshInstance3D.new(); prop.mesh = w.load_asset("sh_skyship_prop").mesh; prop.position = an[1]; prop.visibility_range_end = 700.; n.add_child(prop)
	return [n, prop, kind]
## true place and heading of a ship: [x, height, z, dir x, dir z]
func at(q: Array) -> Array:
	match int(q[0]):
		0, 1: var s: Array = q[1]; var way := 1. if int(s[0]) & 256 else -1.; var an: float = way * clock * SPEED[q[0]] / s[2] + s[0] * .01; return [s[0] + cos(an) * s[2], 0., s[1] + sin(an) * s[2], -sin(an) * way, cos(an) * way]
		2:
			var a: Array = q[1]; var d := Vector2(a[2] - a[0], a[3] - a[1]); var L := d.length(); d /= L; var s := fposmod(clock * SPEED[2] + q[2] * GAP, ceilf(L * 2. / GAP) * GAP); if s > L * 2.: return []
			var back := s > L; var u := s if not back else L * 2. - s; var v := u / L * 16.; var i := mini(int(v), 15); var h := lerpf(a[4][i], a[4][i + 1], v - i) - 60. * (1. - smoothstep(0., 700., minf(u, L - u))); var side := 130. if not back else -130.
			return [a[0] + d.x * u - d.y * side, h, a[1] + d.y * u + d.x * side, -d.x if back else d.x, -d.y if back else d.y]
		5, 6: var b: Array = q[1]; var s := sin(b[4]); var c := cos(b[4]); var out_: float = 24. + b[6] * 8. + (6. if q[0] == 5 else -4.); var sd: float = q[2] * (9.6 if q[0] == 5 else 4.6); return [b[2] + s * out_ + c * sd, 0., b[3] + c * out_ - s * sd, -s if q[0] == 5 else s, -c if q[0] == 5 else c]
		3: var t: Dictionary = q[1]; var s := sin(t.a); var c := cos(t.a); var off: float = t.r + 24.; return [t.x + c * off, t.y + 40., t.q - s * off, s, c]
	var h: Array = q[1]; var an: float = clock * SPEED[2] * .8 / h[2]; return [h[0] + cos(an) * h[2], h[3], h[1] + sin(an) * h[2], -sin(an), cos(an)]
func _look(tx: float, tz: float) -> void: # who could be seen from here
	want.clear(); var g := Vector2i(floori(tx / 4096.), floori(tz / 4096.))
	for i in range(-1, 2): for j in range(-1, 2): for s in sea.get(g + Vector2i(i, j), []): if Vector2(s[0] - tx, s[1] - tz).length() < SEE[int(s[3])] + s[2]: want["s%d,%d" % [s[0], s[1]]] = [int(s[3]), s]
	for i: int in Finds.near(tx, tz, 3400.): var b: Array = Finds.all[i]; if b[0] == "harbour": want["q%d" % i] = [5 if int(b[6]) > 4 else 6, b, 1. if i % 2 else -1.] # one lies alongside
	for t in moor: if absf(t.x - tx) < 7000. and absf(t.q - tz) < 7000.: want["m" + String(t.n)] = [3, t]
	for k in air.size():
		var a: Array = air[k]; if minf(a[0], a[2]) - tx > 7000. or tx - maxf(a[0], a[2]) > 7000. or minf(a[1], a[3]) - tz > 7000. or tz - maxf(a[1], a[3]) > 7000.: continue
		for i in int(ceilf(Vector2(a[2] - a[0], a[3] - a[1]).length() * 2. / GAP)): var p := at([2, a, i]); if p.size() and Vector2(p[0] - tx, p[2] - tz).length() < SEE[2]: want["a%d,%d" % [k, i]] = [2, a, i]
	if absf(tx) < 9000. and absf(tz) < 6000.: for i in HOME.size(): want["h%d" % i] = [4, HOME[i]]
func update(d: float, eye: Vector3) -> void:
	if not w or not w.land: return
	clock += d; next -= d; var o := w.land.org
	if next < 0.:
		next = .7; _look(eye.x + o.x, eye.z + o.y)
		for k in up.keys(): if not want.has(k): var u: Array = up[k]; u[0].visible = false; idle[u[2]].append(u); up.erase(k)
		for k in want: if not up.has(k): up[k] = _make([0, 1, 2, 2, 2, 1, 0][int(want[k][0])]); next = .05; break # one at a time
	for k in up:
		var p := at(want[k]) if want.has(k) else []; var u: Array = up[k]; if p.is_empty(): u[0].visible = false; continue
		var n: Node3D = u[0]; n.visible = true; var ph := float(hash(k) & 1023); var kind: int = u[2]; var t: float = clock * [.9, .55, .32][kind] + ph; var amp: float = [.05, .035, .018][kind]
		n.position = Vector3(p[0] - o.x, p[1] + sin(t) * [.16, .30, 1.1][kind] - (.1 if kind < 2 else 0.), p[2] - o.y); n.basis = Basis(Vector3.UP, atan2(p[3], p[4])) * Basis(Vector3.RIGHT, sin(t * 1.3) * amp) * Basis(Vector3.BACK, sin(t * .8 + 1.) * amp * 1.6)
		if u[1]: u[1].rotation.z += d * (7.5 if int(want[k][0]) != 3 else .5)
