class_name Towns extends Node3D
## Puts up the towns of the wide world (places: ways.gd) when somebody comes near, always the same way for the same town, and what stands beside the roads and over the rivers.
## A town is a street through a square. `s` runs along the street, `c` across it. Pieces: hm_<way>_* (tools/hamlet.py), tk_* (tools/townkit.py), fa_* (tools/farm.py); by the road br_* (tools/bridges.py) and wy_* (tools/wayside.py).
const POOL := [[3, 260, 70], [30, 48, 12]] # towns, stretches of road: how many at once, things in one, kinds in one
const TOWN_R := 3600.
const ROAD_R := 2300.
var w: World; var land: Land; var wl: Wilds
var base := [] # per pool: first instance, first group
var free_ := [[], []]
var up := {} # "t12" or "r3401" -> what has been put up
var todo := [] # what is being put up, a little each frame
var idx := {}
var size := {} # model -> its box
var names: Array = []

func setup(world: World, l: Land, wilds: Wilds) -> void:
	w = world; land = l; wl = wilds
	for f in DirAccess.get_files_at("res://models"):
		var n := f.get_slice(".", 0); if not (n.begins_with("hm_") or n.begins_with("tk_") or n.begins_with("fa_") or n.begins_with("br_") or n.begins_with("wy_")) or names.has(n): continue
		names.append(n)
	names.sort()
	for n: String in names:
		var e := w.load_asset(n); var b: AABB = e.mesh.get_aabb(); size[n] = b; var big := maxf(b.size.x, maxf(b.size.y, b.size.z)); var field: bool = n.substr(3) in ["wheat", "cabbage", "corn", "pumpkin", "lavender", "vines"]
		idx[n] = w.assets.size(); w.assets.append({name = n, cell = 128, view = 900. if field else clampf(big * 260., 420., 3600.), far = clampf(big * 7., 34., 110.) if not field else 40., imp = 0, r = 0, col = "mesh" if e.shapes.size() else "", g = "", shadow = 0 if field else 1})
	for i in w.assets.size(): if not idx.has(w.assets[i].name): idx[w.assets[i].name] = i
	for p in 2:
		var ni := w.inst_asset.size(); var ng := w.groups.size(); base.append([ni, ng]); var q: Array = POOL[p]; ni += q[0] * q[1]; w.inst.resize(ni * 8); w.inst_asset.resize(ni); w.inst_group.resize(ni)
		for k in q[0] * q[2]: w.groups.append([0, wl.base_i, 0])
		for k in q[0]: free_[p].append(k)

# ---------------------------------------------------------------- what stands where
## [model, s, c, turned (0 = its front looks along +s), size, sunk]
func plan(t: Dictionary) -> Array:
	var r := RandomNumberGenerator.new(); r.seed = int(t.i) * 7919 + 13; var P := []; var B: Array[Rect2] = []; var hm: String = "hm_%s_0" % t.way; var R: float = t.r; var big := bool(t.main)
	var put := func(n: String, s: float, c: float, a: float, k := 1., gap := .8, sink := .06) -> bool: # false if something is already there
		if not idx.has(n): return false
		var b: AABB = size[n] if size.has(n) else w.lib[n].mesh.get_aabb(); var hx := b.size.x * .5 * k; var hz := b.size.z * .5 * k; var ox := (b.position.x + b.size.x * .5) * k; var oz := (b.position.z + b.size.z * .5) * k; var ca := cos(a); var sa := sin(a)
		var es := absf(ca) * hz + absf(sa) * hx + gap; var ec := absf(ca) * hx + absf(sa) * hz + gap; var ms := s + ca * oz - sa * ox; var mc := c + sa * oz + ca * ox; var q := Rect2(ms - es, mc - ec, es * 2., ec * 2.)
		for o in B: if o.intersects(q): return false
		B.append(q); P.append([n, s, c, a, k, sink]); return true
	# the square
	put.call("tk_statue" if big and t.i % 2 == 0 else hm + "3", 0., 0., 0. if r.randf() < .5 else PI)
	var side := 1. if r.randf() < .5 else -1.; var front := func(n: String) -> float: return size[n].end.z if size.has(n) else 4.
	put.call(hm + "2", 0., side * (17.5 + front.call(hm + "2")), -side * PI / 2.)
	var other := hm + ("2" if big else "1"); put.call(other, r.randf_range(-3., 3.), -side * (17.5 + front.call(other)), side * PI / 2.)
	var n_st := 6 if big else 3
	for i in n_st:
		var an := PI / 4. + (i % 4) * PI / 2. + r.randf_range(-.22, .22) + (.42 if i > 3 else 0.); var rr := 12.6 + (1.5 if i > 3 else 0.); var s := cos(an) * rr; var c := sin(an) * rr; put.call(hm + "4", s, c, atan2(-c, -s), 1., .3)
	put.call("tk_waystone", 17.5 * (1. if t.ends & 1 else -1.), -side * 8.2, PI if t.ends & 1 else 0., 1., .3); put.call("tk_quest", -15.5, side * 7.4, -side * PI / 2., 1., .2); put.call("tk_loaded", 16., side * 8.4, r.randf() * TAU, 1., .2)
	if hm + "3" != P[0][0]: put.call("tk_well", -17., -side * 9., r.randf() * TAU, 1., .3)
	# the street, and behind it the lanes
	for e in 2: if t.ends & (1 << e): put.call("tk_gate_" + t.way, (R + 1.) * (1. if e == 0 else -1.), 0., 0. if e == 0 else PI, 1., 0., .1)
	var rows: Array = [6.4, 27., 46.] if big else [6.4, 27.]
	for row in rows.size(): for sd in [1., -1.]: for dr in [1., -1.]:
		var s := 23. + r.randf() * 3. if row == 0 else r.randf_range(4., 12.) + (24. if row == 1 else 0.)
		while s < R:
			var n := hm + ("1" if r.randf() < (.55 if s < 52. and row == 0 else .18) else "0"); if row == 0 and r.randf() < .10: n = "tk_forge" if s > 40. and not P.any(func(q): return q[0] == "tk_forge") else n
			if not idx.has(n): break
			var b: AABB = size[n]; var wd := b.size.x; s += wd * .5; var c: float = sd * (rows[row] + r.randf_range(0., 1.6 if row == 0 else 5.) + b.end.z)
			if Vector2(s + wd * .5, absf(c)).length() < R - 3.: put.call(n, dr * s, c, -sd * PI / 2. + (r.randf_range(-.08, .08) if row == 0 else r.randf_range(-.25, .25)), r.randf_range(.94, 1.06))
			s += wd * .5 + (r.randf_range(1.6, 5.) if row == 0 else r.randf_range(4., 11.))
	# trees, and whatever the fields give
	var tr: Array = land.zones[int(t.z)].trees
	for i in (26 if big else 16):
		var an := r.randf() * TAU; var rr := R * sqrt(r.randf_range(.10, 1.02)); if tr.size() and absf(rr * sin(an)) > 7.: put.call(tr[r.randi() % tr.size()], cos(an) * rr, sin(an) * rr, r.randf() * TAU, r.randf_range(.55, .85), -1.2, .1)
	return P
func where_(t: Dictionary, s: float, c: float) -> Vector2: return Vector2(t.x + sin(t.a) * s + cos(t.a) * c, t.q + cos(t.a) * s - sin(t.a) * c)

# ---------------------------------------------------------------- up and down again
func _start(key: String, pool: int, items: Array, extra: Dictionary) -> void: # items: [model, true x, true z, yaw, size, sunk, height or NAN, pitch]
	if free_[pool].is_empty(): return
	var by := {}
	for q in items: by.get_or_add(q[0], []).append(q)
	var slot: int = free_[pool].pop_back(); var u := {pool = pool, slot = slot, at = base[pool][0] + slot * POOL[pool][1], g0 = base[pool][1] + slot * POOL[pool][2], n = 0, gs = [], show = [], lamps = [], turn = [], kinds = by.keys(), by = by, done = false}; u.merge(extra); up[key] = u; todo.append(key)
func _step(key: String) -> bool: # one kind of thing, or two of them shown; true when all of it stands
	var u: Dictionary = up[key]; var o := land.org
	if u.kinds.size():
		var nm: String = u.kinds.pop_back(); var L: Array = u.by[nm]; var P: Array = POOL[u.pool]; var ct := mini(L.size(), P[1] - u.n); if ct <= 0 or u.gs.size() >= P[2]: return false
		var ai: int = idx[nm]; var gi: int = u.g0 + u.gs.size(); var b: AABB = w.lib[nm].mesh.get_aabb(); var solid: bool = w.assets[ai].col != ""
		for i in ct:
			var q: Array = L[i]; var id: int = u.at + u.n + i; var x: float = q[1] - o.x; var z: float = q[2] - o.y; var y: float = q[6]
			if is_nan(y):
				y = 1e9; var ca := cos(q[3]); var sa := sin(q[3])
				for e in 5: var lx: float = [0., b.position.x, b.end.x, b.position.x, b.end.x][e] * .8 * q[4]; var lz: float = [0., b.position.z, b.position.z, b.end.z, b.end.z][e] * .8 * q[4]; y = minf(y, land.height(x + ca * lx + sa * lz, z - sa * lx + ca * lz))
			var qt := Quaternion(Vector3.UP, q[3]) * Quaternion(Vector3.RIGHT, q[7]); var v := id * 8; w.inst[v] = x; w.inst[v + 1] = y - q[5]; w.inst[v + 2] = z; w.inst[v + 3] = qt.x; w.inst[v + 4] = qt.y; w.inst[v + 5] = qt.z; w.inst[v + 6] = qt.w; w.inst[v + 7] = q[4]; w.inst_asset[id] = ai; w.inst_group[id] = gi
			if solid: wl._solid(id, true)
			var tf := w.xform(id)
			for an in w.lib[nm].anchors:
				if World.LK.has(an[0]): u.lamps.append([tf * an[1], an[0]])
				elif an[0] == "core" and idx.has("tk_waystone_core"): u.turn.append(_part("tk_waystone_core", tf * an[1], "y", .42, u))
				elif an[0] == "hub" and idx.has("fa_mill_sails"): u.turn.append(_part("fa_mill_sails", tf * an[1], "z", .5, u, tf.basis))
		w.groups[gi] = [ai, u.at + u.n, ct]; w.reach_[gi] = 99999.; w.leaves_[gi] = 0; u.gs.append(gi); u.show.append(gi); u.n += ct; return false
	for i in 2: if u.show.size(): w._show(u.show.pop_back())
	if u.show.size(): return false
	wl._lamps(u.lamps, true); u.done = true; u.by = {}; return true
func _part(n: String, p: Vector3, axis: String, rate: float, u: Dictionary, turned := Basis.IDENTITY) -> Node3D: # something that turns
	var h := Node3D.new(); h.basis = turned.orthonormalized(); h.position = p; add_child(h); var m := MeshInstance3D.new(); m.mesh = w.lib[n].mesh; h.add_child(m); m.set_meta("axis", axis); m.set_meta("rate", rate); return h
func _drop(key: String) -> void:
	var u: Dictionary = up[key]; up.erase(key); todo.erase(key)
	for gi in u.gs:
		if w.live.has(gi): w._hide(gi)
		w.can_ids.erase(gi); w.groups[gi] = [0, wl.base_i, 0]
	for id in range(u.at, u.at + u.n):
		w.hidden.erase(id); if w.assets[w.inst_asset[id]].col != "": _unsolid(id)
	if u.done: wl._lamps(u.lamps, false)
	for n in u.turn: n.queue_free()
	free_[u.pool].append(u.slot)
func _unsolid(id: int) -> void: # take one thing out of its square and leave the others
	var cc := Vector2i(floori(w.inst[id * 8] / World.CC), floori(w.inst[id * 8 + 2] / World.CC)); if not w.col_cells.has(cc): return
	var a: PackedInt32Array = w.col_cells[cc]; var i := a.find(id); if i >= 0: a.remove_at(i)
	if a.is_empty(): w.col_cells.erase(cc)
	else: w.col_cells[cc] = a
	if w.col_live.has(cc):
		for b in w.col_live[cc]: PhysicsServer3D.free_rid(b)
		w.col_live.erase(cc); w.last_cell = Vector2i(99999, 9)

var tick := 0
func update(tx: float, tz: float, all := false) -> void:
	tick += 1
	if tick % 13 == 0 or all:
		for key: String in up.keys(): if Vector2(up[key].x - tx, up[key].z - tz).length() > up[key].far: _drop(key)
		for j in range(-1, 2): for i in range(-1, 2): for t: Dictionary in land.ways.near_towns.get(Vector2i(floori(tx / 16384.) + i, floori(tz / 16384.) + j), []):
			var key := "t%d" % t.i; if up.has(key) or Vector2(t.x - tx, t.q - tz).length() > TOWN_R or not land.reads(t.x, t.q, t.r + 40.): continue
			var L := []
			for q in plan(t): var p := where_(t, q[1], q[2]); L.append([q[0], p.x, p.y, t.a + q[3], q[4], q[5], NAN, 0.])
			_start(key, 0, L, {x = t.x, z = t.q, far = TOWN_R + 500., town = t})
	var t0 := Time.get_ticks_usec()
	while todo.size() and (all or Time.get_ticks_usec() - t0 < 600): if _step(todo[0]): todo.pop_front()
func _process(d: float) -> void:
	for k in up: for h: Node3D in up[k].turn: var m: Node3D = h.get_child(0); m.rotate_object_local(Vector3.UP if m.get_meta("axis") == "y" else Vector3.BACK, d * float(m.get_meta("rate")))

func moved(by: Vector3) -> void: # after land.org has changed; w.col_live has been emptied by then
	for k in up:
		var u: Dictionary = up[k]; if u.done: wl._lamps(u.lamps, false)
		for q in u.lamps: q[0] -= by
		if u.done: wl._lamps(u.lamps, true)
		for h in u.turn: h.position -= by
		for id in range(u.at, u.at + u.n):
			var solid: bool = w.assets[w.inst_asset[id]].col != ""; if solid: _unsolid(id)
			w.inst[id * 8] -= by.x; w.inst[id * 8 + 2] -= by.z; if solid: wl._solid(id, true)
		for gi in u.gs: if w.live.has(gi):
			var st := int(w.groups[gi][1]) * 8; var o := Vector3(w.inst[st], w.inst[st + 1], w.inst[st + 2])
			for r in w.live[gi]: RenderingServer.instance_set_transform(r, Transform3D(Basis(), o))
			if w.canopy.has(gi): var c: Dictionary = w.canopy[gi]; c.o -= by; c.c -= by; c.at -= by
