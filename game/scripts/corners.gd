class_name Corners extends Node3D
## One small place in every square of the Patchwork, stood up from models that were there already (world/corners.json, tools/corners.py says which and where). Nothing happens in them. They are for coming upon.
const SEEN := 1700. # how far off one is stood up at all
const CLOSE := 300. # solid, lamps lit
static var D: Array = []
static var seen := {}
var main; var w: World
var rows: Array = [] # what this one looks after: the corners, or the small places along the trails of the first two islands (world/nooks.json, tools/nooks.py)
var isle := false
var up := {} # which -> {node, body, lamps, todo: what is still to be stood up, parts: [node, entry, row], sat: whether on the fine ground yet}
var org := Vector2.INF
var t := 0.
var at := -1 # the one we are in

static func load_() -> Array:
	if D.is_empty() and FileAccess.file_exists("res://world/corners.json"): D = JSON.parse_string(FileAccess.get_file_as_string("res://world/corners.json"))
	return D
static var I: Array = []
static func isles() -> Array: # rows without a name are waymarks
	if I.is_empty() and FileAccess.file_exists("res://world/nooks.json"): I = JSON.parse_string(FileAccess.get_file_as_string("res://world/nooks.json"))
	return I
static func on_map() -> Array: # as Quarters.on_map: name, what is said of it, x, z, which way it faces, how far off one arrives, been there
	return load_().map(func(q): return [q.name, q.sub, q.x, q.z, q.yaw, float(q.r) + 7., seen.has(q.id)])
static func in_way(x: float, z: float) -> bool: # of somebody who has just turned off the road towards one
	return load_().any(func(q): return absf(q.x - x) < 200. and absf(q.z - z) < 200. and (q.track as Array).any(func(v): return Vector2(v[0] - x, v[2] - z).length() < 7.5))
static func named(n: String) -> bool: return D.any(func(q): return q.name == n and seen.has(q.id))
func setup(m) -> void:
	main = m; w = m.world; rows = isles() if isle else load_(); var c := ConfigFile.new()
	if not Letters.quiet and c.load("user://corners.cfg") == OK: seen = c.get_value("c", "seen", {})
func save_() -> void:
	if Letters.quiet: return
	var c := ConfigFile.new(); c.set_value("c", "seen", seen); c.save("user://corners.cfg")
func update(d: float) -> void:
	visible = w.land != null and main.env.beyond.is_empty(); if not visible or rows.is_empty(): return
	var pl: Player = main.pl; var p: Vector3 = pl.cam.global_position if pl.cam_free else pl.global_position
	if org != w.land.org:
		org = w.land.org; for i in up.keys(): _down(i)
	var t0 := Time.get_ticks_usec() # the nearest first, and as much of it as a millisecond and a half allows
	while Time.get_ticks_usec() - t0 < 1500:
		var best := -1; var bd := 1e9
		for i in up: if up[i].todo.size(): var l := Vector2(rows[i].x - org.x - p.x, rows[i].z - org.y - p.z).length(); if l < bd: bd = l; best = i
		if best < 0 or not _more(best): break
	t -= d; if t > 0.: return
	t = .2; at = -1
	for i in rows.size():
		var q: Dictionary = rows[i]; var l := Vector2(q.x - org.x - p.x, q.z - org.y - p.z).length()
		if not up.has(i):
			if l < (SEEN if q.r > 2 else 260.): _up(i)
			continue
		if l > (SEEN if q.r > 2 else 260.) + 200.: _down(i); continue
		var U: Dictionary = up[i]
		if U.todo.size(): continue
		if l < CLOSE and U.body == null: _solid(i)
		elif l > CLOSE + 80. and U.body != null: _soft(i)
		if l < float(q.r) + 4. and absf(p.y - w.height(p.x, p.z)) < 12.: at = i
	if at >= 0 and not isle and not pl.cam_free and not seen.has(rows[at].id): seen[rows[at].id] = true; save_(); main.ui.announce(rows[at].name, rows[at].sub, 54); main.ui.look_t = 6.
func _up(i: int) -> void:
	var n := Node3D.new(); add_child(n); var q: Dictionary = rows[i]; n.position = Vector3(q.x - org.x, 0., q.z - org.y)
	up[i] = {node = n, body = null, lamps = [], todo = (q.put as Array).duplicate(), parts = []}
	for r: Array in q.put: if not w.lib.has(r[0]): ResourceLoader.load_threaded_request("res://models/%s.glb" % r[0])
func _down(i: int) -> void:
	_soft(i); up[i].node.queue_free(); up.erase(i)
func _tf(i: int, r: Array) -> Transform3D: # from the middle of its corner, on the ground as it is
	var q: Dictionary = rows[i]; var c := cos(q.yaw); var s := sin(q.yaw); var x: float = r[1] * c + r[2] * s; var z: float = -r[1] * s + r[2] * c
	return Transform3D(Basis(Vector3.UP, q.yaw + r[3]).scaled(Vector3.ONE * r[4]), Vector3(x, w.height(q.x - org.x + x, q.z - org.y + z) + r[5], z))
func _more(i: int) -> bool: # stands up the next thing there; false = it is still being read
	var U: Dictionary = up[i]; var r: Array = U.todo[0]; var f := "res://models/%s.glb" % r[0]
	if not w.lib.has(r[0]):
		if ResourceLoader.load_threaded_get_status(f) == ResourceLoader.THREAD_LOAD_IN_PROGRESS: U.todo.push_back(U.todo.pop_front()); return false
		if ResourceLoader.load_threaded_get_status(f) == ResourceLoader.THREAD_LOAD_LOADED: ResourceLoader.load_threaded_get(f)
	U.todo.pop_front(); var e := Greats.model(w, r[0]); var h := Node3D.new(); U.node.add_child(h); h.transform = _tf(i, r); U.parts.append([h, e, r])
	var big: float = 4.; if e.mesh: big = e.mesh.get_aabb().size.length() * r[4]
	var end := clampf(big * 75., 160., SEEN); var half := clampf(big * 9., 45., 260.) if e.far else end
	var m := _mi(h, e.mesh); if m: m.visibility_range_end = half; m.visibility_range_end_margin = 0.
	if e.far: var g := _mi(h, e.far); g.visibility_range_begin = half; g.visibility_range_end = end; g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if half < 120. else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if e.det: var k := _mi(h, e.det); k.visibility_range_end = 45.; k.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return true
func _mi(h: Node3D, m: Mesh) -> MeshInstance3D:
	if m == null: return null
	var q := MeshInstance3D.new(); q.mesh = m; h.add_child(q); return q
func _solid(i: int) -> void:
	var U: Dictionary = up[i]; var b := StaticBody3D.new(); U.node.add_child(b); U.body = b; var L := []
	for q: Array in U.parts:
		q[0].transform = _tf(i, q[2]) # the ground is finer here than when it was first put down
		for s in q[1].shapes: var c := CollisionShape3D.new(); c.shape = s; c.transform = q[0].transform; b.add_child(c)
		for a in q[1].anchors: if World.LK.has(a[0]): L.append([U.node.transform * q[0].transform * a[1], a[0]])
	_lamps(L, true); U.lamps = L
func _soft(i: int) -> void:
	var U: Dictionary = up[i]; if U.body == null: return
	_lamps(U.lamps, false); U.lamps = []; U.body.queue_free(); U.body = null
func _lamps(L: Array, on: bool) -> void:
	for q in L:
		var c := Vector2i(floori(q[0].x / 32.), floori(q[0].z / 32.))
		if on: w.lights_cells.get_or_add(c, []).append(q)
		elif w.lights_cells.has(c): w.lights_cells[c].erase(q)
