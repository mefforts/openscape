class_name Ships extends Node3D
## Sails near the shores, skyships over the roads, and one moored above every first town. tools/lanes.py says where; where each is now follows from the clock alone, so nothing has to be kept
const SPEED := [3.4, 5.2, 17., 2.1] # sloop, galleon, skyship, gondola, in metres a second
const SEE := [1500., 3600., 6500., 900.]
const GAP := 7000. # metres between skyships on one line
const HOME := [[1180., 330., 720., 285., 0.], [1180., 330., 720., 285., .5]] # the Round Ferry: two ships about the tall city, middle, radius, height, how far round when the clock starts. They stop once in each round
const STOP := [3.0605, 31., 70., 25., 14.] # where (angle, 175 degrees: the open rise west of the city gate), how high above the ground, how long, how long it takes them to get going, metres a second
const TURN := 130. # at the end of its line a skyship swings round in a half circle this wide
const HULL := [[1.7, 4.2, .6], [5.9, 19.3, 4.], [4.8, 16.3, 3.2], [.85, 3.1, .1]] # what can be stood on: half width, half length, height of the main deck
const CRADLE := Vector3(6.15, 6.9, -13.) # where the cradle hangs when it is up, and where the foot of its arm stands
const ARM := Vector3(3.4, 5.7, -13.)
const NAMES := ["The Patient Heron", "Second Helping", "The Long Way Round", "Nobody's Hurry", "The Borrowed Tuesday", "Warm Bread", "The Late Apology", "Ask Me Tomorrow", "The Unsent Letter", "Mostly Weather", "Gentle Argument", "The Ninth Attempt", "Auntie's Opinion", "Plenty of Room", "The Quiet Majority", "Good Enough"]
var w: World
var clock := 0.
var sea := {} # square of 4 km -> rings
var air: Array = []
var moor: Array = []
var up := {} # name -> [node, propeller, kind, number, solid hull, [cradle, its solid floor, rope, arm] or [], metres a second, the same for the cradle]
var by_no := {} # number -> the above; the number after it is its cradle
var serial := 100
var want := {}
var idle: Array = [[], [], [], []]
var next := 0.
func setup(world: World) -> void:
	w = world; if not FileAccess.file_exists("res://world/lanes.json") or not w.land: set_process(false); return
	var js: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://world/lanes.json")); air = js.air; clock = 400.
	for q in js.sea: sea.get_or_add(Vector2i(floori(q[0] / 4096.), floori(q[1] / 4096.)), []).append(q)
	for q in js.moor: moor.append(w.land.ways.towns[int(q)])
	for s in [-3., 3.]: # somewhere to wait for the ferry
		var a: Dictionary = w.load_asset("wy_bench"); var at_ := stop(13., -13. + s); var n := StaticBody3D.new(); for c in a.shapes: var cs := CollisionShape3D.new(); cs.shape = c; n.add_child(cs)
		var m := MeshInstance3D.new(); m.mesh = a.mesh; n.add_child(m); m.visibility_range_end = 260.; add_child(n); n.position = Vector3(at_.x, w.height(at_.x, at_.y), at_.y); n.rotation.y = atan2(-cos(STOP[0]), -sin(STOP[0])); bench.append(n)
var bench := []
func stop(x := CRADLE.x, z := CRADLE.z) -> Vector2: # where things are when the ferry lies at its stop, as the ship sees them
	var c := Vector2(cos(STOP[0]), sin(STOP[0])); var go := Vector2(-c.y, c.x); return Vector2(HOME[0][0], HOME[0][1]) + c * HOME[0][2] + Vector2(go.y, -go.x) * x + go * z
func _make(kind: int) -> Array:
	if idle[kind].size(): var o: Array = idle[kind].pop_back(); o[0].visible = true; return o
	var n := Node3D.new(); add_child(n); var a := w.load_asset(["sh_sloop", "sh_galleon", "sh_skyship", "rl_gild_boat"][kind]); var near: float = [150., 260., 320., 90.][kind]; var prop: MeshInstance3D = null
	for part in [["mesh", 0., near], ["det", 0., near * .4], ["far", near, 0.]]:
		if a[part[0]] == null: continue
		var m := MeshInstance3D.new(); m.mesh = a[part[0]]; m.visibility_range_begin = part[1]; m.visibility_range_end = part[2] if a.far or part[0] != "mesh" else 0.; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if part[0] == "mesh" else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.add_child(m)
	if kind == 2:
		for an in a.anchors: if an[0] == "prop": prop = MeshInstance3D.new(); prop.mesh = w.load_asset("sh_skyship_prop").mesh; prop.position = an[1]; prop.visibility_range_end = 700.; n.add_child(prop)
	var b := StaticBody3D.new(); for s in a.shapes: var cs := CollisionShape3D.new(); cs.shape = s; b.add_child(cs)
	n.add_child(b)
	if kind == 1: # a ladder over either side
		for s in [-1., 1.]: var l := MeshInstance3D.new(); l.mesh = w.load_asset("wy_ladder").mesh; l.transform = Transform3D(Basis(Vector3.UP, s * PI / 2), Vector3(s * 5.9, 5.25, 0.)); l.visibility_range_end = 150.; n.add_child(l)
	return [n, prop, kind, 0, b, [], Vector3.ZERO, Vector3.ZERO]
func _rig(u: Array) -> void: # what a ship that stops has to let people up
	var out_ := []; var c := Node3D.new(); add_child(c); var a: Dictionary = w.load_asset("wy_cradle"); var b := StaticBody3D.new()
	for part in [["mesh", 0., 60.], ["det", 0., 45.], ["far", 60., 700.]]: var m := MeshInstance3D.new(); m.mesh = a[part[0]]; m.visibility_range_begin = part[1]; m.visibility_range_end = part[2]; c.add_child(m)
	for s in a.shapes: var cs := CollisionShape3D.new(); cs.shape = s; b.add_child(cs)
	c.add_child(b); var r := MeshInstance3D.new(); var cy := CylinderMesh.new(); cy.top_radius = .045; cy.bottom_radius = .045; cy.height = 1.; cy.radial_segments = 6; cy.rings = 1; var mt := StandardMaterial3D.new(); mt.albedo_color = Color("6e5638"); mt.roughness = .95; cy.material = mt; r.mesh = cy; r.visibility_range_end = 700.; add_child(r)
	var d := MeshInstance3D.new(); d.mesh = w.load_asset("wy_davit").mesh; d.position = ARM; d.visibility_range_end = 400.; (u[0] as Node3D).add_child(d); u[5] = [c, b, r, d]
## true place and heading of a ship: [x, height, z, dir x, dir z]
func at(q: Array) -> Array:
	match int(q[0]):
		0, 1: var s: Array = q[1]; var way := 1. if int(s[0]) & 256 else -1.; var an: float = way * clock * SPEED[q[0]] / s[2] + s[0] * .01; return [s[0] + cos(an) * s[2], 0., s[1] + sin(an) * s[2], -sin(an) * way, cos(an) * way]
		2:
			var a: Array = q[1]; var d := Vector2(a[2] - a[0], a[3] - a[1]); var L := d.length(); d /= L; var e := Vector2(-d.y, d.x); var R := PI * TURN; var P := 2. * (L + R); var s := fposmod(clock * SPEED[2] + q[2] * P / many(a), P); var o := Vector2(a[0], a[1]); var go := d; var u := s
			if s < L: o += d * s + e * TURN
			elif s < L + R: var f := (s - L) / TURN; u = L; o += d * (L + sin(f) * TURN) + e * cos(f) * TURN; go = d * cos(f) - e * sin(f)
			elif s < 2. * L + R: u = 2. * L + R - s; o += d * u - e * TURN; go = -d
			else: var f := (s - 2. * L - R) / TURN; u = 0.; o += -d * sin(f) * TURN - e * cos(f) * TURN; go = e * sin(f) - d * cos(f)
			var v := u / L * 16.; var i := mini(int(v), 15); return [o.x, lerpf(a[4][i], a[4][i + 1], v - i) - 25. * (1. - smoothstep(0., 700., minf(u, L - u))), o.y, go.x, go.y]
		7: var g: Array = q[1]; var way: float = 1. if int(q[2]) % 2 else -1.; var R: float = g[2] + way * 3.6; var an: float = way * clock * SPEED[3] / R + q[2] * 2.399; return [g[0] + sin(an) * R, g[1], g[3] + cos(an) * R, cos(an) * way, -sin(an) * way]
		5, 6: var b: Array = q[1]; var s := sin(b[4]); var c := cos(b[4]); var out_: float = 24. + b[6] * 8. + (6. if q[0] == 5 else -4.); var sd: float = q[2] * (9.6 if q[0] == 5 else 4.6); return [b[2] + s * out_ + c * sd, 0., b[3] + c * out_ - s * sd, -s if q[0] == 5 else s, -c if q[0] == 5 else c]
		3: var t: Dictionary = q[1]; var s := sin(t.a); var c := cos(t.a); var off: float = t.r + 24.; return [t.x + c * off, t.y + 40., t.q - s * off, s, c]
	var h: Array = q[1]; var k := ferry(h); var an: float = STOP[0] + k[0] * TAU; return [h[0] + cos(an) * h[2], k[1], h[1] + sin(an) * h[2], -sin(an), cos(an)]
func many(a: Array) -> int: return maxi(1, roundi(2. * (Vector2(a[2] - a[0], a[3] - a[1]).length() + PI * TURN) / GAP))
func ferry(h: Array) -> Array: # how far round, how high, and how long it has been at its stop, or -1
	var way: float = TAU * h[2]; var run: float = way / STOP[4] + STOP[3]; var all: float = run + STOP[2]; var t := fposmod(clock + h[4] * all, all); var low: float = w.height(h[0] + cos(STOP[0]) * h[2], h[1] + sin(STOP[0]) * h[2]) + STOP[1] if w.land.org == Vector2.ZERO else STOP[1] + 6.
	if t < STOP[2]: return [0., low, t]
	t -= STOP[2]; var g: float = STOP[3]; var s: float = .5 * STOP[4] / g * t * t if t < g else (STOP[4] * (t - g * .5) if t < run - g else way - .5 * STOP[4] / g * (run - t) * (run - t))
	return [s / way, lerpf(low, h[3], smoothstep(0., 75., minf(t, run - t))), -1.]
func lowered(q: Array, no: int) -> float: # the cradle: 1 on the ground, 0 up at the rail
	var t := -1.
	if int(q[0]) == 4: t = ferry(q[1])[2]; return 0. if t < 0. else smoothstep(0., 12., t) - smoothstep(50., 62., t)
	t = fposmod(clock + no * 7., 48.); return smoothstep(0., 12., t) - smoothstep(24., 36., t)
# ---- standing on them: player.gd asks who carries a person here, where that is now, and how fast it goes
const ROUND := 11. # metres about a ship in which whoever is flying goes along with it
func deck(p: Vector3, griffin := false, ground := false, now := -1) -> int: # on the griffin: anywhere about it, under a wing, over the mast, behind the stern. now: what carries us already, which lets go a little later than it takes hold
	for k in up:
		var u: Array = up[k]; var n: Node3D = u[0]; if not n.visible or n.position.distance_squared_to(p) > 9000.: continue
		if griffin and not (ground and u[2] < 2) or now == u[3] and u[2] == 2: # not from a beach, as a boat goes by
			var all: AABB = (n.get_child(0) as MeshInstance3D).mesh.get_aabb(); var q := n.transform.affine_inverse() * p; if q.distance_to(q.clamp(all.position, all.end)) < (ROUND + (4. if now == u[3] else 0.) if griffin else 1.5): return u[3]
			continue
		if u[5].size() and u[5][0].visible: var c: Vector3 = (u[5][0] as Node3D).transform.affine_inverse() * p; if absf(c.x) < 2. and absf(c.z) < 1.9 and c.y > -.3 and c.y < 3.2: return u[3] + 1
		var h: Array = HULL[u[2]]; var l := n.transform.affine_inverse() * p; if absf(l.x) < h[0] + .2 and absf(l.z) < h[1] + .2 and l.y > h[2] - .6 and l.y < h[2] + 9.: return u[3]
	return -1
func carries(no: int) -> bool: return by_no.has(no & ~1)
func carrier(no: int) -> Transform3D: var u: Array = by_no[no & ~1]; return (u[5][0] as Node3D).transform if no & 1 else (u[0] as Node3D).transform
func drift(no: int) -> Vector3: return by_no[no & ~1][7 if no & 1 else 6] if carries(no) else Vector3.ZERO
func called(no: int) -> Array:
	var k: String = up.find_key(by_no[no & ~1]); var t := int(want[k][0]) if want.has(k) else 0
	if t == 7: return [NAMES[hash(k) % NAMES.size()], "round and round, and never late for anything"]
	return ["The Round Ferry", "twice about the tall city, and nobody has ever asked why"] if t == 4 else [NAMES[hash(k) % NAMES.size()], ["she knows the way", "bound for the next town, and the one after", "waiting, and not minding it"][0 if t < 2 else (1 if t == 2 else 2)]]
func seek(p: Vector3) -> int: # a boat one could climb from here
	for k in up:
		var u: Array = up[k]; if u[2] == 2 or not u[0].visible: continue
		var h: Array = HULL[u[2]]; var l: Vector3 = (u[0] as Node3D).transform.affine_inverse() * p; if absf(l.x) < h[0] + 7. and absf(l.z) < h[1] + 2. and l.y < h[2] - .2 and l.y > -6.: return u[3]
	return -1
func aboard(no: int, p: Vector3) -> Array: # the way up: [from, over the rail, where one stands], as the ship sees it
	var u: Array = by_no[no]; var h: Array = HULL[u[2]]; var tf: Transform3D = u[0].transform; var l := tf.affine_inverse() * p; var s := 1. if l.x > 0. else -1.; var z := 0. if u[2] == 1 else clampf(l.z, -h[1] * .3, h[1] * .2)
	return [l, Vector3(s * (h[0] + .55), h[2] + (1.5 if u[2] else .6), z), Vector3(s * (h[0] - (1.5 if u[2] else .55)), h[2] + .1, z)]
func _look(tx: float, tz: float) -> void: # who could be seen from here
	want.clear(); var g := Vector2i(floori(tx / 4096.), floori(tz / 4096.))
	for i in range(-1, 2): for j in range(-1, 2): for s in sea.get(g + Vector2i(i, j), []): if Vector2(s[0] - tx, s[1] - tz).length() < SEE[int(s[3])] + s[2]: want["s%d,%d" % [s[0], s[1]]] = [int(s[3]), s]
	for i: int in Finds.near(tx, tz, 3400.): var b: Array = Finds.all[i]; if b[0] == "harbour": want["q%d" % i] = [5 if int(b[6]) > 4 else 6, b, 1. if i % 2 else -1.] # one lies alongside
	var rm: Realms = w.get_parent().realms if w.get_parent() and "realms" in w.get_parent() else null
	if rm: for q: Dictionary in rm.at: for v: Array in q.get("rings", []): if Vector2(q.x - tx, q.z - tz).length() < SEE[3] + v[0]: for i in int(v[0] / 30.): want["g%d,%d" % [v[0], i]] = [7, [q.x, q.y - 1.35, v[0], q.z], i] # boats on the canals
	for t in moor: if absf(t.x - tx) < 7000. and absf(t.q - tz) < 7000.: want["m" + String(t.n)] = [3, t]
	for k in air.size():
		var a: Array = air[k]; if minf(a[0], a[2]) - tx > 7000. or tx - maxf(a[0], a[2]) > 7000. or minf(a[1], a[3]) - tz > 7000. or tz - maxf(a[1], a[3]) > 7000.: continue
		for i in many(a): var p := at([2, a, i]); if p.size() and Vector2(p[0] - tx, p[2] - tz).length() < SEE[2]: want["a%d,%d" % [k, i]] = [2, a, i]
	if absf(tx) < 9000. and absf(tz) < 6000.: for i in HOME.size(): want["h%d" % i] = [4, HOME[i]]
func update(d: float, eye: Vector3) -> void:
	if not w or not w.land: return
	clock += d; next -= d; var o := w.land.org; for b in bench: b.visible = o == Vector2.ZERO; b.collision_layer = 1 if b.visible else 0
	if next < 0.:
		next = .7; _look(eye.x + o.x, eye.z + o.y)
		for k in up.keys(): if not want.has(k): var u: Array = up[k]; u[0].visible = false; (u[4] as StaticBody3D).collision_layer = 0; by_no.erase(u[3]); _stow(u); idle[u[2]].append(u); up.erase(k)
		for k in want: if not up.has(k): var fresh := _make([0, 1, 2, 2, 2, 1, 0, 3][int(want[k][0])]); serial += 2; fresh[3] = serial; up[k] = fresh; by_no[serial] = fresh; next = .05; break # one at a time
	for k in up:
		var p := at(want[k]) if want.has(k) else []; var u: Array = up[k]; if p.is_empty(): u[0].visible = false; continue
		var n: Node3D = u[0]; n.visible = true; var ph := float(hash(k) & 1023); var kind: int = u[2]; var t: float = clock * [.9, .55, .32, 1.1][kind] + ph; var amp: float = [.05, .035, .018, .022][kind]
		var was := n.position; n.position = Vector3(p[0] - o.x, p[1] + sin(t) * [.16, .30, 1.1, .04][kind] - (.1 if kind < 2 else 0.), p[2] - o.y); n.basis = Basis(Vector3.UP, atan2(p[3], p[4])) * Basis(Vector3.RIGHT, sin(t * 1.3) * amp) * Basis(Vector3.BACK, sin(t * .8 + 1.) * amp * 1.6)
		var by := n.position - was; u[6] = by / d if d > .0001 and by.length() < 40. * d + .5 else Vector3.ZERO; var near := n.position.distance_squared_to(eye) < 90000.; var b: StaticBody3D = u[4]; b.collision_layer = 1 if near else 0
		if near: b.force_update_transform() # whoever stands on it moves later in this same frame
		if int(want[k][0]) in [3, 4]: _hang(u, want[k], d, eye)
		if u[1]: u[1].rotation.z += d * (7.5 if int(want[k][0]) != 3 else .5)
func _stow(u: Array) -> void:
	if u[5].size(): u[5][0].visible = false; u[5][1].collision_layer = 0; u[5][2].visible = false; u[5][3].visible = false
func _hang(u: Array, q: Array, d: float, eye: Vector3) -> void: # the cradle: down to the ground and up to the rail, on its own clock
	var n: Node3D = u[0]; if n.position.distance_squared_to(eye) > 640000.: _stow(u); return
	if u[5].is_empty(): _rig(u)
	var c: Node3D = u[5][0]; var b: StaticBody3D = u[5][1]; var r: MeshInstance3D = u[5][2]; var e := lowered(q, u[3]); var hung: Transform3D = n.transform * Transform3D(Basis.IDENTITY, CRADLE); var tip: Vector3 = n.transform * (ARM + Vector3(2.75, 6.72, 0.)); var g := w.height(hung.origin.x, hung.origin.z) + .31
	var at_ := hung.origin; at_.y = lerpf(at_.y, maxf(g, .6), e); var sway := minf(e * 4., 1.); var was := c.position; var hid := not c.visible; c.visible = true; r.visible = true; u[5][3].visible = true
	c.transform = Transform3D(Basis(Vector3.UP, hung.basis.get_euler().y).slerp(hung.basis, 1. - sway), at_); var by := at_ - was; u[7] = by / d if d > .0001 and not hid and by.length() < 40. * d + .5 else Vector3.ZERO
	var pl: Player = get_parent().pl; b.collision_layer = 1 if pl and c.position.distance_squared_to(pl.global_position) < 40000. and (c.transform.affine_inverse() * pl.global_position).y > -.33 else 0; b.force_update_transform() # never down on somebody's head
	var ring := c.transform * Vector3(0., 5.6, 0.); var l := maxf(ring.distance_to(tip), .05); var y := (tip - ring) / l; var x := y.cross(Vector3.FORWARD).normalized(); r.transform = Transform3D(Basis(x, y * l, x.cross(y)), (ring + tip) * .5)
