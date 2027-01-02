class_name Towns extends Node3D
## Puts up the towns of the wide world (places: ways.gd) when somebody comes near, always the same way for the same town, and what stands beside the roads and over the rivers.
## A town is a street through a square. `s` runs along the street, `c` across it. Pieces: hm_<way>_*, hs_<way>_* and tk_gate_<way> (tools/town_<way>.py), tk_* (tools/streetware.py), fa_* (tools/farm.py); by the road br_* (tools/bridges3.py) and wy_* (tools/wayside2.py).
const GIANTS := ["rl_elf_tree", "rl_ice_crown", "rl_ice_necro", "rl_void_ship", "rl_void_shard_a", "rl_void_shard_b", "rl_void_bridge", "rl_war_hall", "rl_gild_palace", "rl_sun_pyramid"] # these come up with realms.gd
const LEANS := ["wy_wagon", "wy_bench", "wy_broken", "fa_fence", "fa_wall", "fa_gate", "fa_bales", "fa_trough", "fa_hay", "ow_paving"]
const POOL := [[3, 800, 112], [30, 140, 14], [5, 110, 34], [78, 100, 26], [72, 300, 44]] # towns, stretches of road, wonders, the land of the great ruins by the square: how many at once, things in one, kinds in one
const TOWN_R := 3600.
const ROAD_R := 2300.
var w: World; var land: Land; var wl: Wilds
var base := [] # per pool: first instance, first group
var free_ := [[], [], [], [], []]
var up := {} # "t12" or "r3401" -> what has been put up
var todo := [] # what is being put up, a little each frame
var idx := {}
var size := {} # model -> its box
var names: Array = []

var lodged := false # somebody is in one of the houses, and the seats kept for a harbour are taken
var halls := {} # what stands inside the great buildings (tools/halls.py)
func setup(world: World, l: Land, wilds: Wilds) -> void:
	world.load_asset("sh_crane_wheel")
	w = world; land = l; wl = wilds
	for f in DirAccess.get_files_at("res://models"):
		var n := f.get_slice(".", 0); if not (n.begins_with("hm_") or n.begins_with("tk_") or n.begins_with("fa_") or n.begins_with("br_") or n.begins_with("wy_") or n.begins_with("sc_") or n.begins_with("hs_") or n.begins_with("wo_") or n.begins_with("gt_") or n.begins_with("rm_") or n.begins_with("lo_") or n.begins_with("ow_") or n.begins_with("cy_") or n.begins_with("rl_") and not n in GIANTS or n in ["sh_pier", "sh_pier_end", "sh_crane", "sh_lighthouse_small", "sh_barge", "sh_skiff"]) or names.has(n): continue
		names.append(n)
	names.sort()
	for n: String in names:
		var e := w.load_asset(n); var b: AABB = e.mesh.get_aabb(); size[n] = b; var big := maxf(b.size.x, maxf(b.size.y, b.size.z)); var field: bool = n.substr(3) in ["wheat", "cabbage", "corn", "pumpkin", "lavender", "vines"]
		idx[n] = w.assets.size(); w.assets.append({name = n, cell = 128, view = 900. if field else clampf(big * 260., 420., 3600.), far = clampf(big * 7., 34., 110.) if not field else 40., imp = 0, r = 0, col = "mesh" if e.shapes.size() else "", g = "", shadow = 0 if field else 1})
	for n in names: if n.begins_with("cy_") and not n.ends_with("a") and not n.ends_with("tb"): w.assets[idx[n]].far = 420. if n.ends_with("_mark") else 60. if n.ends_with("_wall") else 150.
	for n in names: if n.begins_with("rl_"): w.assets[idx[n]].far = clampf(size[n].size.length() * 4.2, 60., 340.)
	for n in names: if n.begins_with("rm_"): var a: Dictionary = w.assets[idx[n]]; a.view = 75. if n != "rm_chandelier" else 130.; a.far = 22.; a.shadow = 0 # indoors
	if FileAccess.file_exists("res://world/halls.json"): halls = JSON.parse_string(FileAccess.get_file_as_string("res://world/halls.json"))
	for i in w.assets.size(): if not idx.has(w.assets[i].name): idx[w.assets[i].name] = i
	for p in POOL.size():
		var ni := w.inst_asset.size(); var ng := w.groups.size(); base.append([ni, ng]); var q: Array = POOL[p]; ni += q[0] * q[1]; w.inst.resize(ni * 8); w.inst_asset.resize(ni); w.inst_group.resize(ni)
		for k in q[0] * q[2]: w.groups.append([0, wl.base_i, 0])
		for k in q[0]: free_[p].append(k)

# ---------------------------------------------------------------- what stands where
## [model, s, c, turned (0 = its front looks along +s), size, sunk]
const YARD := ["tk_cart", "tk_loaded", "tk_stack", "tk_casks", "tk_logs", "tk_rack", "tk_plot", "tk_trough", "tk_awning", "tk_bench", "tk_sacks", "tk_coop", "tk_stack", "tk_logs", "tk_plot"]
func plan(t: Dictionary) -> Array:
	var r := RandomNumberGenerator.new(); r.seed = int(t.i) * 7919 + 13; var P := []; var B: Array[Rect2] = []; var hm: String = "hm_%s_0" % t.way; var R: float = t.r; var big := bool(t.main)
	var put := func(n: String, s: float, c: float, a: float, k := 1., gap := .8, sink := .06) -> bool: # false if something is already there
		if not idx.has(n): return false
		var b: AABB = size[n] if size.has(n) else w.lib[n].mesh.get_aabb(); var hx := b.size.x * .5 * k; var hz := b.size.z * .5 * k; var ox := (b.position.x + b.size.x * .5) * k; var oz := (b.position.z + b.size.z * .5) * k; var ca := cos(a); var sa := sin(a)
		var es := maxf(absf(ca) * hz + absf(sa) * hx + gap, .02); var ec := maxf(absf(ca) * hx + absf(sa) * hz + gap, .02); var ms := s + ca * oz - sa * ox; var mc := c + sa * oz + ca * ox; var q := Rect2(ms - es, mc - ec, es * 2., ec * 2.)
		for o in B: if o.intersects(q): return false
		B.append(q); P.append([n, s, c, a, k, sink]); return true
	# the square
	put.call("tk_statue" if big and t.i % 2 == 0 else hm + "3", 0., 0., 0. if r.randf() < .5 else PI)
	var side := 1. if r.randf() < .5 else -1.; var front := func(n: String) -> float: return size[n].end.z if size.has(n) else 4.
	var hall: String = "gt_" + t.way if big and idx.has("gt_" + t.way) else hm + "2" # the first town of a zone has something to ride towards
	put.call(hall, 0., side * (17.5 + front.call(hall)), -side * PI / 2.)
	for q in halls.get(hall, []): # x and z of the building are across and out of its front
		P.append([q[0], q[1] * side, side * (17.5 + front.call(hall)) - side * q[3], -side * PI / 2. + q[4], 1., 0., t.y - .06 + q[2]])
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
			var hs_ := r.randf(); var o2: String = "hs_%s_" % t.way
			if n != "tk_forge": # neighbours of other shapes; the odd one (d) stands once in a town, near the square
				var u_ := hs_ / (.66 if row == 0 else .42); if u_ < 1.: n = o2 + ("a" if u_ < .20 else "b" if u_ < .40 else "c" if u_ < .66 else "e" if u_ < .94 else "a")
				if row == 0 and s > 40. and idx.has(o2 + "d") and not P.any(func(q): return q[0] == o2 + "d"): n = o2 + "d"
				if not idx.has(n): n = o2 + "b"
			if not idx.has(n): break
			var b: AABB = size[n]; var wd := b.size.x; s += wd * .5; var c: float = sd * (rows[row] + r.randf_range(0., 1.6 if row == 0 else 5.) + b.end.z)
			if Vector2(s + wd * .5, absf(c)).length() < R - 3.: put.call(n, dr * s, c, -sd * PI / 2. + (r.randf_range(-.08, .08) if row == 0 else r.randf_range(-.25, .25)), r.randf_range(.94, 1.06))
			s += wd * .5 + (r.randf_range(1.6, 5.) if row == 0 else r.randf_range(4., 11.))
	# lanterns down both sides of the street, and in the gaps between the houses what people leave standing about
	var ls := 21.
	while ls < R - 4.:
		for e in 2: if t.ends & (1 << e) or ls < R - 16.: var sg := 1. if (int(ls / 13.) + e) & 1 else -1.; put.call("wy_lamp", ls * (1. if e == 0 else -1.), sg * 5.5, PI if sg > 0. else 0., .92, .05)
		ls += 13.
	var yard := YARD.duplicate(); var yi := 0
	for i in (40 if big else 24): # round the square, backs to the houses
		var an := r.randf() * TAU; var rr := r.randf_range(15.5, 21.); if absf(rr * sin(an)) > 6.6 and put.call(yard[yi % yard.size()], cos(an) * rr, sin(an) * rr, atan2(-sin(an), -cos(an)) + r.randf_range(-.25, .25), r.randf_range(.92, 1.05), .3): yi += 1
		if yi > (9 if big else 6): break
	for sg in [1., -1.]: for dr in [1., -1.]: # along the street, wherever two houses leave room
		var s := 20.
		while s < R - 6.:
			if r.randf() < .8 and put.call(yard[yi % yard.size()], dr * s, sg * r.randf_range(7.4, 8.8), -sg * PI / 2. + r.randf_range(-.2, .2), r.randf_range(.92, 1.05), .12): yi += 1; s += 3.
			s += 1.1
	for i in (70 if big else 30): # and behind them
		var cs := r.randf_range(8., R - 5.) * (1. if r.randf() < .5 else -1.); var cc := (1. if r.randf() < .5 else -1.) * r.randf_range(14., 50. if big else 32.)
		if Vector2(cs, cc).length() < R - 3. and put.call(yard[yi % yard.size()], cs, cc, [0., PI / 2., PI, -PI / 2.][r.randi() % 4] + r.randf_range(-.3, .3), r.randf_range(.92, 1.05), .3): yi += 1
	# trees, and whatever the fields give
	var tr: Array = land.zones[int(t.z)].trees
	for i in (26 if big else 16):
		var an := r.randf() * TAU; var rr := R * sqrt(r.randf_range(.10, 1.02)); if tr.size() and absf(rr * sin(an)) > 7.: put.call(tr[r.randi() % tr.size()], cos(an) * rr, sin(an) * rr, r.randf() * TAU, r.randf_range(.55, .85), -1.2, .1)
	return P
## people: loops to walk, and who stands where. In the town's own s and c; P is what plan() put up
const LOOKS := {down = [["6a4630", "6f5c3c", "4c5638", "7c4634"], ["b0a58e", "3f4a55", "54402f"]], north = [["34485a", "5a3436", "3f4a42", "6f695c"], ["282e3a", "4a3a2e", "9a9284"]], sand = [["b08a54", "b0a68c", "3a5a66", "96563a"], ["c4b496", "6e4a30", "2e4658"]], lamp = [["4c3248", "6a2c34", "34405a", "8a6470"], ["26242e", "3e3440", "b0a48e"]], kiln = [["6a3424", "34302e", "84583a", "4c4038"], ["262322", "56402f", "403f42"]], glow = [["3c5a50", "4c465e", "3a4c3c", "5e5068"], ["2a332e", "3c3a4a", "8c937a"]], steppe = [["6e3a2c", "3a4a5e", "8a7044", "4a5844"], ["63503a", "a89a7c", "642c28"]]} # dyes made of roots, rust and bark
const HAIR := ["14100e", "2a1c14", "3a2418", "5a3220", "7a4a28", "a86a34", "c89858", "8a8478"]
const SKIN := ["f2cdb0", "ecbc98", "e0ac86", "d29a72", "b87c56", "9a6240", "7a4c30", "5a3622"]
const WHO := [9, 10, 11, 13, 14, 7, 10, 9, 7, 14, 13] # figures of people.py. Each way of living has its own dress, and a few strangers passing through
const OWN := {north = [15, 16, 15, 16, 15, 16, 9, 10, 13, 7], sand = [17, 18, 17, 18, 17, 18, 11, 13, 14], lamp = [19, 20, 19, 20, 19, 20, 11, 13, 7], kiln = [21, 22, 21, 22, 22, 21, 9, 13, 11], glow = [23, 24, 23, 24, 23, 24, 13, 14, 7], steppe = [25, 26, 25, 26, 25, 26, 13, 11, 9]}
func souls(t: Dictionary, P: Array) -> Array: # [paths, people]; a harbour is a town with a pier for a street
	var r := RandomNumberGenerator.new(); r.seed = int(t.i) * 104729 + 5; var o := land.org; var R: float = t.r; var big := bool(t.main); var rows := []; var out := []; var len_ := []; var mid := []
	var pier := int(t.get("pier", 0)); var who_: Array = OWN.get(t.way, WHO)
	var place := func(s: float, c: float) -> Vector3: var p := where_(t, s, c); var y := land.height(p.x - o.x, p.y - o.y) + .02; return Vector3(p.x - o.x, maxf(y, 1.62) if pier and s > 18. and absf(c) < 2.3 else y, p.y - o.y)
	var lay := func(L: PackedVector2Array) -> void: # a closed line, made into evenly spaced points
		var ds := PackedFloat32Array([0.]); for i in L.size(): ds.append(ds[i] + L[i].distance_to(L[(i + 1) % L.size()]))
		var tot := ds[ds.size() - 1]; var row := PackedFloat32Array(); var k := 0; var lo := Vector2(1e9, 1e9); var hi := -lo
		for i in People.GW:
			var at := tot * i / People.GW
			while ds[k + 1] < at: k += 1
			var q := L[k].lerp(L[(k + 1) % L.size()], (at - ds[k]) / maxf(ds[k + 1] - ds[k], .01)); var v: Vector3 = place.call(q.x, q.y); row.append_array([v.x, v.y, v.z, 1.]); lo = lo.min(Vector2(v.x, v.z)); hi = hi.max(Vector2(v.x, v.z))
		rows.append(row); len_.append(tot); mid.append([(lo.x + hi.x) * .5, (lo.y + hi.y) * .5, (hi - lo).length() * .5])
	if pier: var far_ := 21. + pier * 8.; lay.call(PackedVector2Array([Vector2(-19., 1.6), Vector2(17., .8), Vector2(far_, .7), Vector2(far_ + 1., 0.), Vector2(far_, -.7), Vector2(17., -.8), Vector2(-19., -1.6), Vector2(-20.5, 0.)]))
	var a := R - 7.; var L := PackedVector2Array(); var e1 := a if t.ends & 1 else a - 14.; var e2 := a if t.ends & 2 else a - 14.
	if not pier: for sg in [1., -1.]: # out along one side, round the square, back along the other
		var A: float = e1 if sg > 0. else e2
		L.append(Vector2(-sg * (e2 if sg > 0. else e1), sg * 3.9)); L.append(Vector2(-sg * 22., sg * 4.4))
		for i in 9: var an := lerpf(PI - .42, .42, i / 8.); L.append(Vector2(sg * cos(an), sg * sin(an)) * 8.6)
		L.append(Vector2(sg * 22., sg * 4.4)); L.append(Vector2(sg * A, sg * 3.9)); L.append(Vector2(sg * (A + 2.), 0.))
	if not pier: lay.call(L)
	L = PackedVector2Array()
	for i in 24: var an := i * TAU / 24.; L.append(Vector2(cos(an), sin(an)) * 9.4)
	lay.call(L)
	if big: for sd in [1., -1.]:
		var lane := PackedVector2Array([Vector2(-R * .62, sd * 22.6), Vector2(R * .62, sd * 22.6), Vector2(R * .62 + 1., sd * 24.), Vector2(R * .62, sd * 25.2), Vector2(-R * .62, sd * 25.2), Vector2(-R * .62 - 1., sd * 24.)])
		lay.call(lane)
	var dress := func(k: int) -> Array: var Q: Array = LOOKS[t.way]; return [People.pack(Q[0][r.randi() % 4] if k != 12 else "9a2c34"), People.pack(Q[1][r.randi() % 3] if k != 12 else "3a3a42"), People.pack(HAIR[r.randi() % 8] if k != 7 else "c8c4bc"), People.pack(SKIN[r.randi() % 8])]
	var walk := func(row: int, n: int, lane: float) -> void:
		for i in n: var k: int = who_[r.randi() % who_.size()]; var d := 1. if r.randf() < .5 else -1.; out.append([k, mid[row][0], mid[row][1], mid[row][2], row, d * r.randf_range(1.0, 1.4), 0., 0., len_[row], lane * r.randf_range(.3, 1.), 0., 0., len_[row] * (i + r.randf() * .8) / n, r.randf_range(.9, 1.05), r.randf(), 0.] + dress.call(k) + [1., t.y, 0., 0., 0.])
	var stand := func(s: float, c: float, look: Vector2, pose: float, k := -1, up_ := 0.) -> void: # look: the way they face, in s and c
		if k < 0: k = who_[r.randi() % who_.size()]
		var v: Vector3 = place.call(s, c) + Vector3.UP * up_; var f := where_(t, s + look.x, c + look.y) - where_(t, s, c); out.append([k, v.x, v.z, .6, -1., 0., pose, v.x, 1., 0., atan2(-f.x, -f.y), v.y, 0., r.randf_range(.9, 1.05), r.randf() * (0. if pose == 6. else .8), v.z] + dress.call(k) + [0., v.y, 0., 0., 0.])
	walk.call(0, 22 if big else 9 if not pier else 6, .55 if not pier else .25); walk.call(1, 6 if big else 3, .5)
	if pier: stand.call(20. + pier * 8., 1.2, Vector2(.3, 1.), 2.); stand.call(28., -1.3, Vector2(0., -1.), 1.); stand.call(15., 5.4 * t.m, Vector2(1., .3), 5.)
	if big: walk.call(2, 5, .4); walk.call(3, 5, .4)
	if Surrounds.city.has(int(t.i)) and not pier: # and through the quarters: up one side of a street and down the other
		var C: Dictionary = Surrounds.city[int(t.i)]; var own := func(x: float, z: float) -> Vector2: var v := Vector2(x - t.x, z - t.q); return Vector2(v.x * sin(t.a) + v.y * cos(t.a), v.x * cos(t.a) - v.y * sin(t.a))
		for p: Array in C.walks:
			if rows.size() >= People.GROW: break
			var A := PackedVector2Array(); var B := PackedVector2Array()
			for i in p.size():
				var q: Vector2 = own.call(p[i][0], p[i][1]); var n: Vector2 = (own.call(p[mini(i + 1, p.size() - 1)][0], p[mini(i + 1, p.size() - 1)][1]) - own.call(p[maxi(i - 1, 0)][0], p[maxi(i - 1, 0)][1])).normalized().orthogonal(); A.append(q + n * 1.3); B.append(q - n * 1.3)
			B.reverse(); A.append_array(B); lay.call(A); walk.call(rows.size() - 1, clampi(int(len_[-1] / 46.), 4, 14), .8)
		for q: Array in C.squares: # talking on the squares
			var m: Vector2 = own.call(q[0], q[2])
			for i in (9 if q[3] > 15. else 5): var an := r.randf() * TAU; var at: Vector2 = m + Vector2(cos(an), sin(an)) * q[3] * r.randf_range(.45, .62); var to := Vector2(-sin(an), cos(an)); stand.call(at.x, at.y, to, 1.); stand.call(at.x + to.x * 1.3, at.y + to.y * 1.3, -to, 1. if r.randf() < .6 else 2.)
	for q in P:
		var f := Vector2(cos(q[3]), sin(q[3])) # its front looks this way, in s and c
		if q[0].begins_with("hm_") and q[0].ends_with("4"):
			stand.call(q[1] - f.x * .9, q[2] - f.y * .9, f, 2., 11 if t.way == "down" else who_[r.randi() % 4])
			if r.randf() < .7: stand.call(q[1] + f.x * 2.3, q[2] + f.y * 2.3, -f, 1.)
		elif q[0].begins_with("hs_") and q[0].ends_with("_b") and r.randf() < .7: stand.call(q[1] + f.x * (size[q[0]].end.z + .9) - f.y * 1.2, q[2] + f.y * (size[q[0]].end.z + .9) + f.x * 1.2, -f, 1.)
		elif q[0] in ["rm_bar", "rm_postbox", "rm_desk", "rm_anvil", "rm_shelf_books", "rm_harp", "rm_workbench"]:
			if q[0] != "rm_shelf_books" or r.randf() < .3: stand.call(q[1] + f.x * 1.5, q[2] + f.y * 1.5, -f, 5. if q[0] in ["rm_anvil", "rm_workbench"] else 2., (21 if t.way == "kiln" else 9) if q[0] == "rm_anvil" else -1, .54)
		elif q[0] == "tk_quest": stand.call(q[1] + f.x * 1.9, q[2] + f.y * 1.9, -f, 1.)
		elif q[0] == "tk_forge": stand.call(q[1] + f.x * 2.6, q[2] + f.y * 2.6, -f, 5., 9)
		elif q[0].begins_with("tk_gate"): for sg in [1., -1.]: stand.call(q[1] + f.x * 2.6, q[2] + sg * 3.3, f, 6., 12)
		elif q[0].begins_with("hm_") and q[0].ends_with("2"): for sg in [-.4, .4]: stand.call(q[1] + f.x * (size[q[0]].end.z + 1.6) - f.y * sg, q[2] + f.y * (size[q[0]].end.z + 1.6) + f.x * sg, Vector2(-f.y, f.x) * -signf(sg), 2.)
	if pier: R = 0.
	for i in (7 if big else 3): # two or three with something to discuss
		var s := r.randf_range(24., R - 14.) * (1. if r.randf() < .5 else -1.) if not pier else r.randf_range(-16., 10.); var c := 5.5 * (1. if r.randf() < .5 else -1.); var n := r.randi_range(2, 3); var tn := r.randf() * TAU
		for j in n: var an := tn + j * TAU / n; var v := Vector2(cos(an), sin(an)); stand.call(s + v.x * .62, c + v.y * .62, -v, 2. if j else 1.)
	return [rows, out]
func where_(t: Dictionary, s: float, c: float) -> Vector2: return Vector2(t.x + sin(t.a) * s + cos(t.a) * c, t.q + cos(t.a) * s - sin(t.a) * c)

func fields(t: Dictionary) -> Array: # pieces of farmland, as _start wants them
	var L := []; var r := RandomNumberGenerator.new(); r.seed = int(t.i) * 31 + 7; var first := true; var mill := false
	for q in t.f:
		var a := Vector2(q[0], q[1]); var b := Vector2(q[3], q[4]); var ln := a.distance_to(b); var u := (b - a) / ln; var c := Vector2(u.y, -u.x); var turn := atan2(c.x, c.y); var w2: float = q[5]; var crop: String = "fa_" + q[6]; var from := 0.
		if first and ln > 50. and idx.has("fa_barn"): var p := a + u * 9.; L.append(["fa_barn", p.x, p.y, atan2(u.x, u.y), 1., .1, q[2], 0.]); from = 19.; first = false
		elif not mill and ln > 38. and idx.has("fa_mill") and t.way in ["down", "north", "steppe", "lamp"]: var p := a + u * 6.; L.append(["fa_mill", p.x, p.y, turn, 1., .1, q[2], 0.]); from = 13.; mill = true
		var n := maxi(int((ln - from + 5.) / 12.), 1); var gap := (ln - from - 12.) / maxi(n - 1, 1); var m := int(w2 * 2. / 4.) # the last plot reaches the fence, laid a little over its neighbour if need be
		if crop == "fa_vines": m = int(w2 * 2. / 2.8)
		for i in n: for j in m: var p: Vector2 = a + u * (from + 6. + i * gap) + c * (-w2 + (j + .5) * w2 * 2. / m); if idx.has(crop): L.append([crop, p.x, p.y, turn, 1., .03, q[2], 0.])
		if idx.has("fa_scare") and r.randf() < .5: var p := a + u * (from + 12.); L.append(["fa_scare", p.x, p.y, r.randf() * TAU, 1., 0., q[2], 0.])
		var ex: String = ["fa_hay", "fa_bales", "fa_hives", "fa_trough", "fa_silo", "fa_orchard"][r.randi() % 6]; var e := a - u * 3. + c * w2 * r.randf_range(-.7, .7); if idx.has(ex): L.append([ex, e.x, e.y, r.randf() * TAU, 1., .05, NAN, 0.])
		var fen := "fa_wall" if t.way in ["north", "sand", "kiln"] else "fa_fence"; if idx.has(fen):
			for sd in [-1., 1.]: for i in int((ln + 1.) / 6.): var p: Vector2 = a + u * (3. + i * 6.) + c * sd * (w2 + .5); L.append([fen, p.x, p.y, turn, 1., .06, NAN, 0.])
	return L
func quay(q: Array, i: int) -> Array: # [as plan() has it, and a height; the town it would be]
	# a little harbour: s runs out to sea from the middle of its level ground, the water starts at 24
	var L := []; var r := RandomNumberGenerator.new(); r.seed = i * 77 + 5; var a: float = q[4]; var way: String = land.ways.styles[wl.zone_of(q[2], q[3])]; var m := 1. if r.randf() < .5 else -1.; var n := int(q[6])
	var put := func(nm: String, s: float, c: float, turn := 0., h := NAN, sink := .06) -> void: if idx.has(nm): L.append([nm, s, c * m, turn * m, 1., sink, h])
	for k in n: put.call("sh_pier", 22. + k * 8., 0., 0., 0., 0.)
	put.call("sh_pier_end", 22. + n * 8., 0., 0., 0., 0.); put.call("sh_crane", 18., 7.5, 0.); put.call("sh_lighthouse_small", 13., -17., PI, NAN, .12)
	put.call("sh_barge", 24. + n * 4., 5.4, PI, 0., 0.); put.call("sh_skiff", 24. + n * 8. - 10., -4.6, .2, 0., 0.); put.call("sh_skiff", 33., -5.6, 2.7, 0., 0.)
	put.call("hs_%s_%s" % [way, "ab"[r.randi() % 2]], -10., 15., -PI / 2.); put.call("hm_%s_0%d" % [way, r.randi() % 2], -12., -14.5, PI / 2.); put.call("hm_%s_04" % way, 6., 11.5, -PI / 2.); put.call("hm_%s_04" % way, 4., -9., PI / 2.); put.call("hs_%s_a" % way, -30., -9., PI * .5); put.call("tk_loaded", -4., 6.5, 1.1); put.call("tk_waystone", -20., 7., PI)
	# what has come off the ships and what waits to go on them, lamps for those who work late, and somewhere to sit and wait
	for s in [-16., -4., 8., 19.]: put.call("wy_lamp", s, -4.9, PI / 2.)
	var load_ := ["tk_casks", "tk_sacks", "tk_stack", "tk_logs", "tk_casks", "tk_sacks"]
	for g in [[20.5, -7.5, 3], [14.5, 4.9, 2], [-2.5, -6.2, 2], [13., -7.4, 2], [1.5, 17.5, 2]]: # in heaps, as they were set down
		for k in g[2]: put.call(load_[r.randi() % load_.size()], g[0] - k * 2.3 + r.randf() * .5, g[1] - (k % 2) * 1.7 - r.randf() * .5, r.randf_range(-.5, .5) + (PI / 2. if k == 1 else 0.))
	put.call("tk_rack", 20., 13., -PI / 2. + .2); put.call("tk_rack", 16.2, 14.6, -PI / 2. - .25); put.call("wy_bench", -8., -6.3, PI / 2.); put.call("tk_cart", 9.5, 6.2, .5)
	return [L, {i = 5000 + i, x = q[2], y = q[5], q = q[3], a = a, r = 24., way = way, main = false, ends = 0, pier = n, m = m}]
func _under(q: Vector3, k: int) -> bool: # does the same road pass below this place?
	var P := land.ways.pts
	for i in range(maxi(k - 40, 0), mini(k + 40, P.size() / 4 - 1)):
		if absi(i - k) < 4 or P[i * 4 + 3] >= 0. or P[i * 4 + 1] > q.y - 15.: continue
		if Geometry2D.get_closest_point_to_segment(Vector2(q.x, q.z), Vector2(P[i * 4], P[i * 4 + 2]), Vector2(P[i * 4 + 4], P[i * 4 + 6])).distance_to(Vector2(q.x, q.z)) < 8.6: return true
	return false
func stretch(p: int) -> Array: # what belongs to one piece of road: bridges, and what stands beside it
	var W := land.ways; var a := W.piece[p * 2]; var n := W.piece[p * 2 + 1]; var o := a * 4; var L := []; var br := "br_" + String(W.styles[wl.zone_of(W.pts[o], W.pts[o + 2])]); var P := W.pts; var long: bool = p >= int(W.span[0]) and p < int(W.span[0]) + int(W.span[1])
	var at := func(i: int) -> Vector3: var e := (a + i) * 4; return Vector3(P[e], P[e + 1], P[e + 2])
	var i := 0
	while i < n - 1: # a run of spans at a time
		if P[(a + i) * 4 + 3] >= 0.: i += 1; continue
		var N := [i]; while i < n - 1 and P[(a + i) * 4 + 3] < 0.: i += 1; N.append(i)
		var k := 1
		while k < N.size() - 1: # a span is built to one shape and only its size changes: nobody builds one of three metres between two of thirty
			var l0: float = at.call(N[k]).distance_to(at.call(N[k - 1])); var l1: float = at.call(N[k]).distance_to(at.call(N[k + 1]))
			if minf(l0, l1) < 17. and at.call(N[k - 1]).distance_to(at.call(N[k + 1])) < 44.: N.remove_at(k)
			else: k += 1
		var before := Vector3.ZERO; var first: int = (a + N[0]) * 4; if N[0] == 0 and a > 0 and P[first - 1] < 0.: before = at.call(0) - at.call(-1)
		for j in N.size() - 1:
			if long: br = "br_" + ["down", "sand", "lamp", "north", "steppe", "glow", "kiln"][(p * 32 + N[j]) / 15 % 7] # the long bridge: seven peoples came, and each built as they always had
			var f: Vector3 = at.call(N[j]); var g: Vector3 = at.call(N[j + 1]); var d := g - f; var l := d.length(); if l < 1. or not idx.has(br): continue
			var yaw := atan2(d.x, d.z); var c := (f + g) * .5; var pit := -asin(d.y / l); var s_ := l / 32.; var dir := d / l; var legs := []; var kind := br
			for z: float in ([0.] if br in ["br_steppe", "br_kiln"] else [-8., 8.]): # over a drop the piers go on down
				var q := c + dir * z * s_; if q.y - 33. * s_ > land.height(q.x - land.org.x, q.z - land.org.y): legs.append(q)
			if legs.size() and legs.any(func(q: Vector3) -> bool: return _under(q, a + N[j])): # not through a road that goes by underneath: there it takes one long stride
				kind = "br_steppe"; legs = [c]; if _under(c, a + N[j]): legs = []
			L.append([kind, c.x, c.z, yaw, s_, -.03, c.y, pit])
			if before != Vector3.ZERO and idx.has("br_turn"): # where two spans meet at an angle, or are not of a size
				var b0 := atan2(before.x, before.z); var turn := wrapf(yaw - b0, -PI, PI); var s0 := before.length() / 32.
				if absf(turn) > .07 or absf(s0 - s_) > .12: L.append(["br_turn", f.x, f.z, b0 + turn * .5, maxf(s0, s_), -.03, f.y, -(asin(before.y / before.length()) + asin(d.y / l)) * .5])
			if idx.has("br_leg"): for q: Vector3 in legs:
				L.append(["br_leg", q.x, q.z, yaw, s_, -.03, q.y, pit]); var dn := Vector3(sin(yaw) * sin(pit), cos(pit), cos(yaw) * sin(pit)) * -s_; var q2 := q + dn * 30.6
				if q.y - 70. * s_ > land.height(q.x + dn.x * 70. - land.org.x, q.z + dn.z * 70. - land.org.y): L.append(["br_leg", q2.x, q2.z, yaw, s_ * 1.34, -.03, q2.y, pit]) # and on down again
			if idx.has("br_end"):
				if j == 0 and before == Vector3.ZERO: L.append(["br_end", f.x, f.z, yaw, 1., 0., f.y, 0.])
				if j == N.size() - 2 and P[(a + N[j + 1]) * 4 + 3] >= 0.: L.append(["br_end", g.x, g.z, yaw + PI, 1., 0., g.y, 0.])
			before = d
	for s in W.spots(p):
		if not idx.has(s[0]): continue
		var y := land.height(s[1] - land.org.x, s[2] - land.org.y); if y < 2.6 or absf(y - s[4]) > (2.2 if s[5] < 7. else 3.4): continue
		L.append([s[0], s[1], s[2], s[3], 1., .10, NAN, 0.])
	return L

# ---------------------------------------------------------------- up and down again
func _start(key: String, pool: int, items: Array, extra: Dictionary) -> void: # items: [model, true x, true z, yaw, size, sunk, height or NAN, pitch]
	if free_[pool].is_empty(): return
	var by := {}
	for q in items: by.get_or_add(q[0], []).append(q)
	var slot: int = free_[pool].pop_back(); var u := {pool = pool, slot = slot, at = base[pool][0] + slot * POOL[pool][1], g0 = base[pool][1] + slot * POOL[pool][2], n = 0, gs = [], show = [], lamps = [], fires = [], turn = [], kinds = by.keys(), by = by, told = items.filter(func(q): return String(q[0]).begins_with("sc_")), done = false}; u.merge(extra); up[key] = u; todo.append(key)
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
			var qt := Quaternion(Vector3.UP, q[3]) * Quaternion(Vector3.RIGHT, q[7])
			if nm in LEANS: # low, light things lie along the slope instead of standing level in it
				var hx := maxf(b.size.x * .5, .5); var hz := maxf(b.size.z * .5, .5); var X := Vector3(cos(q[3]), 0, -sin(q[3])) * hx; var Z := Vector3(sin(q[3]), 0, cos(q[3])) * hz; var g := func(d: Vector3) -> float: return land.height(x + d.x, z + d.z)
				var gx: float = clampf((g.call(X) - g.call(-X)) / (2. * hx), -.7, .7); var gz: float = clampf((g.call(Z) - g.call(-Z)) / (2. * hz), -.7, .7)
				qt = Quaternion(Vector3.UP, q[3]) * Quaternion(Vector3.UP, Vector3(-gx, 1., -gz).normalized()); y = (g.call(X) + g.call(-X) + g.call(Z) + g.call(-Z)) * .25
			var v := id * 8; w.inst[v] = x; w.inst[v + 1] = y - q[5]; w.inst[v + 2] = z; w.inst[v + 3] = qt.x; w.inst[v + 4] = qt.y; w.inst[v + 5] = qt.z; w.inst[v + 6] = qt.w; w.inst[v + 7] = q[4]; w.inst_asset[id] = ai; w.inst_group[id] = gi
			if solid: wl._solid(id, true)
			var tf := w.xform(id)
			if nm == "wo_spindle" and idx.has("wo_spindle_outer"): u.turn.append(_part("wo_spindle_outer", tf * Vector3(0, 16, 0), "z", .22, u, tf.basis)); u.turn.append(_part("wo_spindle_inner", tf * Vector3(0, 16, 0), "z", -.61, u, tf.basis * Basis(Vector3.UP, 1.1)))
			if nm == "wo_carousel": u.turn.append(_part("wo_carousel_spin", tf * Vector3(-.6363, 0, -1.6664), "y", .12, u, tf.basis))
			if nm == "wo_balloonwood": var bw := _part("wo_balloonwood_bob", tf * Vector3(.4764, 2, .7119), "y", 0., u, tf.basis); bw.get_child(0).set_meta("bob", .5); u.turn.append(bw)
			for an in w.lib[nm].anchors:
				if World.LK.has(an[0]): u.lamps.append([tf * an[1], an[0]])
				elif an[0].ends_with("e") and an[0].substr(1, 1).is_valid_int(): var wh: PackedStringArray = an[0].trim_prefix("f").trim_suffix("e").split("x"); u.fires.append([tf * an[1], float(wh[0]) * .01 * q[4], float(wh[1]) * .01 * q[4]])
				elif an[0] == "core" and idx.has("tk_waystone_core"): u.turn.append(_part("tk_waystone_core", tf * an[1], "y", .42, u))
				elif an[0] == "wheel" and nm in ["tk_cart", "tk_loaded"]: u.turn.append(_part("tk_cart_wheel", tf * an[1], "x", 0., u, tf.basis)) # a parked cart stands still
				elif an[0] == "wheel": u.turn.append(_part("sh_crane_wheel", tf * an[1], "x", .25, u, tf.basis))
				elif an[0] == "hub" and idx.has("fa_mill_sails"): u.turn.append(_part("fa_mill_sails", tf * an[1], "z", .5, u, tf.basis))
		w.groups[gi] = [ai, u.at + u.n, ct]; w.reach_[gi] = 99999.; w.leaves_[gi] = 0; u.gs.append(gi); u.show.append(gi); u.n += ct; return false
	for i in 2: if u.show.size(): w._show(u.show.pop_back())
	if u.show.size(): return false
	wl._lamps(u.lamps, true); u.done = true; u.by = {}
	if u.fires.size(): _burn()
	return true
var fires := MultiMesh.new(); var fire_n: MultiMeshInstance3D
func _burn() -> void: # every hearth, torch and great brazier that stands just now
	if fire_n == null:
		fires.transform_format = MultiMesh.TRANSFORM_3D; fires.use_custom_data = true; var qm := QuadMesh.new(); qm.center_offset = Vector3(0, .5, 0); fires.mesh = qm; fires.instance_count = 240
		fire_n = MultiMeshInstance3D.new(); fire_n.multimesh = fires; fire_n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; fire_n.custom_aabb = AABB(Vector3(-30000, -500, -30000), Vector3(60000, 5000, 60000)); add_child(fire_n)
	fire_n.material_override = w.flame_mat; var n := 0
	for k in up: for f in up[k].get("fires", []): if n < 240: fires.set_instance_transform(n, Transform3D(Basis.IDENTITY, f[0])); fires.set_instance_custom_data(n, Color(f[1], f[2], fposmod(f[0].x * .37 + f[0].z * .71, 1.), 0.)); n += 1
	fires.visible_instance_count = n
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
	if u.get("fires", []).size(): _burn()
	for n in u.turn: n.queue_free()
	if u.get("people", -1) >= 0: w.folk.guests(u.people, [], [], Vector3.ZERO)
	if u.slot >= 0: free_[u.pool].append(u.slot)
func _unsolid(id: int) -> void: # take one thing out of its square and leave the others
	var cc := Vector2i(floori(w.inst[id * 8] / World.CC), floori(w.inst[id * 8 + 2] / World.CC)); if not w.col_cells.has(cc): return
	var a: PackedInt32Array = w.col_cells[cc]; var i := a.find(id); if i >= 0: a.remove_at(i)
	if a.is_empty(): w.col_cells.erase(cc)
	else: w.col_cells[cc] = a
	if w.col_live.has(cc):
		for b in w.col_live[cc]: PhysicsServer3D.free_rid(b)
		w.col_live.erase(cc); w.last_cell = Vector2i(99999, 9)

var tick := 0
var asked := {} # towns whose people are being worked out: [the task, what comes of it, where the world stood]
func update(tx: float, tz: float, all := false) -> void:
	tick += 1; var z := Time.get_ticks_usec()
	if tick % 13 == 0 or all:
		for key: String in up.keys(): if Vector2(up[key].x - tx, up[key].z - tz).length() > up[key].far: _drop(key)
		z = w.slow(z, "towns dropped")
		for j in range(-1, 2): for i in range(-1, 2): for t: Dictionary in land.ways.near_towns.get(Vector2i(floori(tx / 16384.) + i, floori(tz / 16384.) + j), []):
			var key := "t%d" % t.i; if up.has(key) or Vector2(t.x - tx, t.q - tz).length() > TOWN_R or not land.reads(t.x, t.q, t.r + 40.): continue
			var L := []
			var P := plan(t)
			for q in P: var p := where_(t, q[1], q[2]); L.append([q[0], p.x, p.y, t.a + q[3], q[4], q[5], q[6] if q.size() > 6 else NAN, 0.])
			L.append_array(fields(t))
			_start(key, 0, L, {x = t.x, z = t.q, far = TOWN_R + 500., town = t, plan = P, people = -1})
		z = w.slow(z, "towns planned")
		for i: int in Finds.near(tx, tz, TOWN_R):
			var q: Array = Finds.all[i]; var key := "w%d" % i; if up.has(key) or not (idx.has("wo_" + String(q[0])) or q[0] == "harbour") or not land.reads(q[2], q[3], 60.): continue
			if q[0] == "harbour": 
				var K := quay(q, i); var t: Dictionary = K[1]; _start(key, 2, K[0].map(func(e): var p := where_(t, e[1], e[2]); return [e[0], p.x, p.y, t.a + e[3], e[4], e[5], e[6], 0.]), {x = q[2], z = q[3], far = TOWN_R + 500., town = t, plan = K[0], people = -1, desk = 3}); continue
			var L := [["wo_" + String(q[0]), q[2], q[3], q[4], 1., -.42 if q[0] in ["chess", "orrery", "library"] else .12, NAN, 0.]]
			if Surrounds.at.has(i): for e: Array in Surrounds.at[i].put: if idx.has(e[0]): L.append([e[0], e[1], e[2], e[3], e[4], e[5], NAN, e[6]])
			_start(key, 2, L, {x = q[2], z = q[3], far = TOWN_R + 500.})
		for a in Surrounds.wide.size():
			var q := Surrounds.wide[a]; if absf(q.x - tx) > 5000. or absf(q.z - tz) > 5000.: continue
			for b: int in q.parts.size():
				var s: Dictionary = q.parts[b]; var key := "p%d_%d" % [a, b]
				if q.has("city"): # a quarter of one of the great towns
					if up.has(key) or Vector2(s.x - tx, s.z - tz).length() > 2900. or not land.reads(s.x, s.z, 130.): continue
					var I := []; var F: PackedFloat32Array = s.put
					for e in range(0, F.size(), 9): var n: String = q.names[int(F[e])] if F[e] >= 0. else ""; if idx.has(n): I.append([n, F[e + 1], F[e + 2], F[e + 3], F[e + 4], F[e + 5], F[e + 8] if F[e + 8] > -9000. else NAN, F[e + 6]])
					_start(key, 4, I, {x = s.x, z = s.z, far = 3250., quarter = q.city, items = I}); continue
				if up.has(key) or Vector2(s.x - tx, s.z - tz).length() > 3100. or not land.reads(s.x, s.z, 300.): continue
				_start(key, 3, s.put.filter(func(e): return idx.has(e[0])).map(func(e): return [e[0], e[1], e[2], e[3], e[4], e[5], e[8] if e.size() > 8 else NAN, e[6]]), {x = s.x, z = s.z, far = 3500.})
		var fresh := 0
		for p: int in land.ways.pieces(tx, tz, ROAD_R):
			if fresh > 3 and not all: break # the rest a moment later
			var key := "r%d" % p; if up.has(key): continue
			var b := land.ways.box; var m := Vector2((b[p * 4] + b[p * 4 + 2]) * .5, (b[p * 4 + 1] + b[p * 4 + 3]) * .5); if m.distance_to(Vector2(tx, tz)) > ROAD_R or not land.reads(m.x, m.y, 560.): continue
			fresh += 1; var L := stretch(p); if L.is_empty(): up[key] = {pool = 1, slot = -1, at = 0, n = 0, gs = [], lamps = [], turn = [], done = true, x = m.x, z = m.y, far = ROAD_R + 400.}
			else: _start(key, 1, L, {x = m.x, z = m.y, far = ROAD_R + 400.})
		z = w.slow(z, "road pieces")
		for key: String in up: # the nearest towns are peopled; three at most
			var u: Dictionary = up[key]; if not u.has("town") or not u.done or not w.folk or lodged and u.has("desk"): continue
			var d := Vector2(u.x - tx, u.z - tz).length()
			var near_: float = u.town.get("sprawl", 430.) + 90.; if d < near_ and u.people < 0 and (not u.has("desk") or not up.values().any(func(v): return v.has("desk") and v.people >= 0)): 
				if all: var S := souls(u.town, u.plan); u.people = u.get("desk", u.slot); w.folk.guests(u.people, S[0], S[1], Vector3(u.x - land.org.x, 0, u.z - land.org.y), maxf(150., near_ - 130.))
				elif not asked.has(key): var out := [null]; asked[key] = [WorkerThreadPool.add_task(func(): out[0] = souls(u.town, u.plan)), out, land.org] # who is out, where and along which streets: worked out to one side
				elif WorkerThreadPool.is_task_completed(asked[key][0]):
					var A: Array = asked[key]; WorkerThreadPool.wait_for_task_completion(A[0]); asked.erase(key)
					if A[2] == land.org and A[1][0] != null: var S: Array = A[1][0]; u.people = u.get("desk", u.slot); w.folk.guests(u.people, S[0], S[1], Vector3(u.x - land.org.x, 0, u.z - land.org.y), maxf(150., near_ - 130.))
			elif d > near_ + 180. and u.people >= 0: w.folk.guests(u.people, [], [], Vector3.ZERO); u.people = -1
		for key: String in asked.keys(): if not up.has(key) and WorkerThreadPool.is_task_completed(asked[key][0]): WorkerThreadPool.wait_for_task_completion(asked[key][0]); asked.erase(key)
		_roof(tx, tz)
	var t0 := w.slow(z, "town people")
	while todo.size() and (all or Time.get_ticks_usec() - t0 < 600): if _step(todo[0]): todo.pop_front()
	w.slow(t0, "town steps")
func _process(d: float) -> void:
	for k in up: if up[k].done and up[k].has("town") and not up[k].has("desk") and not up[k].has("signed"): Shop.sign_(w, self, up[k])
	for k in up: for h: Node3D in up[k].turn: var m: Node3D = h.get_child(0); m.rotate_object_local({x = Vector3.RIGHT, y = Vector3.UP, z = Vector3.BACK}[m.get_meta("axis")], d * float(m.get_meta("rate"))); if m.has_meta("bob"): m.position.y = float(m.get_meta("bob")) * sin(Time.get_ticks_msec() * .000393)

var roofed := false
func _roof(tx: float, tz: float) -> void: # it neither rains nor snows in the great halls
	var v := Vector4.ZERO
	for k in up:
		var u: Dictionary = up[k]; if not u.has("town") or not bool(u.town.main) or Vector2(u.x - tx, u.z - tz).length() > 600.: continue
		for q in u.plan: if q[0].begins_with("gt_"): var p := where_(u.town, q[1], q[2] + signf(q[2]) * 12.); v = Vector4(p.x - land.org.x, p.y - land.org.y, u.town.a, u.town.y + 9.)
	if roofed or v != Vector4.ZERO: RenderingServer.global_shader_parameter_set("roof_v", v)
	roofed = v != Vector4.ZERO
func moved(by: Vector3) -> void: # after land.org has changed; w.col_live has been emptied by then
	if w.folk: w.folk.moved(by)
	_roof(0. + w.focus.x + land.org.x, w.focus.z + land.org.y)
	for k in up:
		var u: Dictionary = up[k]
		if u.done: wl._lamps(u.lamps, false)
		for q in u.lamps: q[0] -= by
		if u.done: wl._lamps(u.lamps, true)
		for h in u.turn: h.position -= by
		for f in u.get("fires", []): f[0] -= by
		for id in range(u.at, u.at + u.n):
			var solid: bool = w.assets[w.inst_asset[id]].col != ""; if solid: _unsolid(id)
			w.inst[id * 8] -= by.x; w.inst[id * 8 + 2] -= by.z; if solid: wl._solid(id, true)
		for gi in u.gs: if w.live.has(gi):
			var st := int(w.groups[gi][1]) * 8; var o := Vector3(w.inst[st], w.inst[st + 1], w.inst[st + 2])
			for r in w.live[gi]: RenderingServer.instance_set_transform(r, Transform3D(Basis(), o))
			if w.canopy.has(gi): var c: Dictionary = w.canopy[gi]; c.o -= by; c.c -= by; c.at -= by
	if fire_n: _burn()
