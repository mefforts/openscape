class_name Loose extends Node3D
## What stands about and can be broken: pots, jars, crates and barrels in the style of the country, by the houses, round the camps and at the wonders; and in every town a bell to strike.
## Nothing is stored: a corner always holds the same things, until somebody breaks them, and they are back when you come again another day. Models: tools/loose.py.
## A broken thing falls into its own pieces: the mesh is taken apart where it was put together, plank by plank, and whatever is all of one piece is cracked.
const KINDS := ["pot", "jar", "crate", "barrel"]
const NEAR := 70.
const MOST := 90 # shards in the air and on the ground
static var cuts := {} # model -> [[mesh, middle, how big], ...]
var main; var w: World; var pl
var nests := {} # name of the corner -> [things]
var gone := {} # thing -> when it was broken
var bits := [] # [node, speed, spin, floor, time left, half its size]
var look := 0.; var broke := 0; var rung := 0

func setup(m) -> void: main = m; w = m.world; pl = m.pl
func _model(n: String) -> bool: return ResourceLoader.exists("res://models/%s.glb" % n)
## corners near by: name -> [where (local), which way, the way of building, how many, a bell or not]
func corners(p: Vector3) -> Dictionary:
	var r := {}; var o := w.land.org if w.land else Vector2.ZERO
	if w.land and w.land.wilds and w.land.wilds.towns: for key: String in w.land.wilds.towns.up:
		var T: Towns = w.land.wilds.towns; var u: Dictionary = T.up[key]
		if u.has("town") and u.has("plan"):
			var t: Dictionary = u.town; var way: String = t.get("way", "down")
			if u.has("desk") == false: var b := T.where_(t, 0., 9.2); r[key + "bell"] = [Vector2(b.x - o.x, b.y - o.y), t.a + PI * .25, way, 0, true]
			var i := -1
			for q in u.plan:
				i += 1; var n: String = q[0]; if not (n.begins_with("hm_") or n.begins_with("hs_") or n.begins_with("gt_")): continue
				var h := Wilds.hs(int(t.get("i", 0)) * 131 + i, 7, 91); if h % 5 > 2 or n.ends_with("3") or n.ends_with("4"): continue
				if not T.size.has(n): continue
				var bx: AABB = T.size[n]; var sd := 1. if h & 64 else -1.; var a: float = t.a + float(q[3]); var c := T.where_(t, q[1], q[2]); var lx: float = (bx.end.x if sd > 0. else bx.position.x) * float(q[4]) + sd * .75; var lz: float = (bx.position.z + bx.size.z * (.35 + .4 * (h >> 8 & 255) / 255.)) * float(q[4])
				r[key + "h%d" % i] = [Vector2(c.x - o.x + cos(a) * lx + sin(a) * lz, c.y - o.y - sin(a) * lx + cos(a) * lz), a, way, 2 + (h >> 4) % 3, false]
		elif key.begins_with("w"): var h := Wilds.hs(int(key.substr(1)), 3, 92); var an := (h & 1023) / 1024. * TAU; r[key] = [Vector2(u.x - o.x + cos(an) * 19., u.z - o.y + sin(an) * 19.), an, "ruin", 3 + h % 3, false]
	if main.fray: for k in main.fray.camps:
		var c: Dictionary = main.fray.camps[k]; if c.has("pit") or not is_instance_valid(c.node): continue
		for j in 2: var h := Wilds.hs(k.x, k.y, 93 + j); var an := (h & 1023) / 1024. * TAU; var q: Vector3 = c.node.global_position; r["c%d_%d_%d" % [k.x, k.y, j]] = [Vector2(q.x + cos(an) * 7.5, q.z + sin(an) * 7.5), an, "ruin" if j else ["down", "north", "steppe"][h % 3], 3 + h % 2, false]
	for i in HOME.size(): var q: Array = HOME[i]; r["i%d" % i] = [Vector2(q[0] - o.x, q[1] - o.y), q[2], q[3], q[4], false] if o == Vector2.ZERO else [Vector2(1e7, 0), 0., "ruin", 0, false]
	return r
const HOME := [[-181., 143., .6, "ruin", 4], [-201., 157.5, 2.2, "ruin", 3], [-470., -622., 0., "down", 4], [-492., -634., 1.4, "north", 3], [-388., -98., 2., "ruin", 4]] # the first island: where you wake, before the castle, by the Kneeling King
func _floor(p: Vector2) -> float: # ground, or what has been laid on it
	var y := w.height(p.x, p.y); var h := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p.x, y + 2.1, p.y), Vector3(p.x, y - 1., p.y), 1)); return h.position.y if h else y
func _put(key: String, c: Array) -> void:
	var L := []; nests[key] = L; var y0 := w.height(c[0].x, c[0].y); if y0 < .5: return
	if c[4]:
		var y := _floor(c[0]); var st := _show("lo_stand", Vector3(c[0].x, y - .04, c[0].y), c[1], 1.); var b := _show("lo_bell", Vector3.ZERO, 0., 1.); if st == null or b == null: return
		b.reparent(st, false); b.position = Vector3(0, 1.36, 0); _solid(st, Vector3(1.7, 2.3, .5)); L.append({node = st, bell = b, name = "bell", key = key + "b", r = .8, h = 1.6, sway = 0., swing = 0.}); return
	for i in c[3]:
		var id := "%s_%d" % [key, i]; if gone.has(id) and Time.get_ticks_msec() - gone[id] < 900000: continue
		var h := Wilds.hs(hash(key), i, 95); var kind: String = KINDS[h % 4] if c[2] != "ruin" else KINDS[h % 2]; var a: float = c[1] + i * 2.3; var q: Vector2 = c[0] + Vector2(cos(a), sin(a)) * (0. if i == 0 else .62 + .22 * (h >> 6 & 3)); var y := _floor(q); if absf(y - w.height(q.x, q.y)) > 1.6: continue
		var s := .85 + .35 * (h >> 10 & 255) / 255.; var n := _show("lo_%s_%s" % [c[2], kind], Vector3(q.x, y - .02, q.y), (h >> 12 & 255) / 255. * TAU, s); if n == null: continue
		_solid(n, Vector3(.6, .85, .6)); L.append({node = n, name = "lo_%s_%s" % [c[2], kind], kind = kind, key = id, r = .42 * s, h = .5 * s, s = s})
func _show(n: String, p: Vector3, a: float, s: float) -> MeshInstance3D:
	if not _model(n): return null
	var e := Greats.model(w, n); var m := MeshInstance3D.new(); m.mesh = e.mesh; m.visibility_range_end = NEAR + 25.; add_child(m); m.position = p; m.rotation.y = a; m.scale = Vector3.ONE * s; return m
func _solid(n: Node3D, z: Vector3) -> void:
	var b := StaticBody3D.new(); var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = z; c.shape = s; c.position.y = z.y * .5; b.add_child(c); n.add_child(b)

## a blow, or a horse: true if anything felt it
func sweep(p: Vector3, yaw: float, reach: float, wide: float) -> bool:
	var hit := false
	for key in nests: for t: Dictionary in nests[key].duplicate():
		if not is_instance_valid(t.node): continue
		var v: Vector3 = t.node.global_position - p; var l := Vector2(v.x, v.z).length() - float(t.r); if l > reach or absf(v.y) > 2.2 or l > .4 and absf(wrapf(atan2(-v.x, -v.z) - yaw, -PI, PI)) > wide * .5 + .2: continue
		hit = true
		if t.name == "bell": ring(t)
		else: smash(key, t, Vector3(v.x, 0, v.z).normalized() * 3.4)
	return hit
func ring(t: Dictionary) -> void:
	if t.sway > 1.6: return
	t.sway = 5.; rung += 1; var at: Vector3 = t.node.global_position + Vector3.UP * 1.8; Fx.sound(self, "chime", 6., .30, at); Fx.sound(self, "clang", -3., .55, at)
func smash(key: String, t: Dictionary, push: Vector3) -> void:
	var tf: Transform3D = t.node.global_transform; nests[key].erase(t); gone[t.key] = Time.get_ticks_msec(); broke += 1; var at := tf.origin + Vector3.UP * float(t.h); var clay: bool = t.kind in ["pot", "jar"]; t.node.queue_free()
	Fx.sound(self, "crumble" if clay else "chop", -4., randf_range(1.5, 1.8) if clay else randf_range(.75, .9), at); if clay: Fx.sound(self, "clang", -17., randf_range(2.1, 2.6), at)
	Fx.burst(self, at, {n = 12, col = Color(.60, .54, .46, .45), size = .7, speed = 1.7, spread = 80., grav = Vector3(0, .3, 0), life = .7, grow = 1.6}); Fx.burst(self, at, {n = 14, kind = "chip", col = Color(.42, .34, .26), size = .06, speed = 4., spread = 75., dir = push * .3 + Vector3.UP, life = .9, grow = .6})
	for c in cut(t.name, w):
		while bits.size() >= MOST: (bits.pop_front()[0] as Node3D).queue_free()
		var m := MeshInstance3D.new(); m.mesh = c[0]; add_child(m); m.global_transform = tf * Transform3D(Basis(), c[1]); var out: Vector3 = tf.basis * ((c[1] as Vector3) - Vector3(0, .35, 0)); var away := out.normalized() if out.length() > .01 else Vector3.UP
		bits.append([m, away * randf_range(1.2, 2.8) + push * randf_range(.4, 1.1) + Vector3.UP * randf_range(1.2, 3.), Vector3(randf() - .5, randf() - .5, randf() - .5) * 18., tf.origin.y, randf_range(6., 9.), minf(float(c[2]) * .32, .12) * tf.basis.get_scale().x])
	if randf() < .38:
		var k := randi_range(1, 6); Trade.coin += k; Fx.sound(self, "chime", -12., 1.9, at); Fx.burst(self, at, {n = 5 + k * 2, col = Color(3., 2.1, .7), size = .07, speed = 3., spread = 40., grav = Vector3(0, -7., 0), life = .9, glow = true}); if main.fray: main.fray.words.append([at + Vector3.UP * .5, "+%d" % k, 1.1, Color(1., .84, .45)]); main.fray.show_ = maxf(main.fray.show_, .6)
var last_p := Vector3.ZERO
func update(d: float) -> void:
	var p: Vector3 = pl.cam.global_position if pl.cam_free else pl.global_position; look -= d
	if look <= 0. and not main.env.beyond.size():
		look = .6; var C := corners(p); var put_ := 0
		for key: String in nests.keys(): if not C.has(key) or (C[key][0] as Vector2).distance_to(Vector2(p.x, p.z)) > NEAR + 20.: _clear(key)
		for key: String in C: if not nests.has(key) and (C[key][0] as Vector2).distance_to(Vector2(p.x, p.z)) < NEAR and put_ < (3 if not main.shot_mode else 99): _put(key, C[key]); put_ += 1
	var v := Vector2(pl.velocity.x, pl.velocity.z).length()
	if v > 8. and pl.mount != "" and pl.is_on_floor() or main.fray and main.fray.roll > .1: sweep(pl.global_position, pl.yaw, 1.1 if pl.mount != "" else .7, TAU)
	for key in nests: for t: Dictionary in nests[key]: if t.name == "bell" and t.sway > 0.: t.sway -= d; t.swing += d * 5.2; t.bell.transform = Transform3D(Basis(Vector3.RIGHT, sin(t.swing) * .55 * clampf(t.sway / 5., 0., 1.)), Vector3.ZERO).translated(Vector3(0, 2.02, 0)) * Transform3D(Basis(), Vector3(0, -.66, 0))
	for b in bits.duplicate():
		var m: Node3D = b[0]; b[4] -= d
		if b[4] <= 0.: bits.erase(b); m.queue_free(); continue
		if b[4] < .7: m.scale = m.scale.normalized() * maxf(m.scale.length() * (1. - d * 3.), .01)
		if b[1] == Vector3.ZERO: continue
		b[1].y -= 13. * d; m.global_position += b[1] * d; var sp: float = b[2].length(); if sp > .2: m.global_basis = Basis(b[2] / sp, sp * d) * m.global_basis
		var fl: float = maxf(b[3], w.height(m.global_position.x, m.global_position.z) if absf(w.height(m.global_position.x, m.global_position.z) - b[3]) < 1.5 else b[3]) + b[5]
		if m.global_position.y < fl:
			m.global_position.y = fl
			if b[1].y < -1.1: b[1] = Vector3(b[1].x * .55, -b[1].y * .30, b[1].z * .55); b[2] *= .55
			else: b[1] = Vector3.ZERO; b[2] = Vector3.ZERO
func _clear(key: String) -> void:
	for t in nests[key]: if is_instance_valid(t.node): t.node.queue_free()
	nests.erase(key)
func moved(by: Vector3) -> void: # the ground was taken from under us: everything is put up again where it now lies
	for key in nests.keys(): _clear(key)
	for b in bits: b[0].position += by
	look = 0.

static func cut(n: String, w_: World) -> Array:
	if cuts.has(n): return cuts[n]
	var me: Mesh = w_.load_asset(n).mesh; var out := []; var a := me.surface_get_arrays(0); var V: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var I: PackedInt32Array = a[Mesh.ARRAY_INDEX]; var par := PackedInt32Array(); par.resize(V.size()); var at := {}
	for i in V.size(): par[i] = i
	var root := func(i: int) -> int:
		while par[i] != i: par[i] = par[par[i]]; i = par[i]
		return i
	for i in V.size():
		var k := Vector3i((V[i] * 1000.).round())
		if at.has(k): par[root.call(i)] = root.call(at[k])
		else: at[k] = i
	for t in range(0, I.size(), 3): par[root.call(I[t + 1])] = root.call(I[t]); par[root.call(I[t + 2])] = root.call(I[t])
	var tris := {} # piece -> its triangles
	for t in range(0, I.size(), 3): tris.get_or_add(root.call(I[t]), []).append(t)
	var parts := []; var box := me.get_aabb(); var rn := RandomNumberGenerator.new(); rn.seed = 5
	for k in tris:
		var b := AABB(V[I[tris[k][0]]], Vector3.ZERO)
		for t in tris[k]: for j in 3: b = b.expand(V[I[t + j]])
		if b.size.length() < box.size.length() * .62 or tris[k].size() < 90: parts.append([b.get_center(), tris[k], b.size.length()]); continue
		var S := []
		for s in 9: S.append(b.position + Vector3(rn.randf(), rn.randf(), rn.randf()) * b.size) # all of one piece: cracks run half way between nine points
		var g := {}
		for t in tris[k]:
			var c := (V[I[t]] + V[I[t + 1]] + V[I[t + 2]]) / 3.; var best := 0
			for s in 9:
				if c.distance_squared_to(S[s]) < c.distance_squared_to(S[best]): best = s
			g.get_or_add(best, []).append(t)
		for s in g:
			var e := AABB(V[I[g[s][0]]], Vector3.ZERO)
			for t in g[s]: for j in 3: e = e.expand(V[I[t + j]])
			parts.append([e.get_center(), g[s], e.size.length()])
	parts.sort_custom(func(x, y): return x[2] > y[2]); var keep := parts.slice(0, 15)
	for q in parts.slice(15):
		var best := 0
		for s in keep.size():
			if (keep[s][0] as Vector3).distance_squared_to(q[0]) < (keep[best][0] as Vector3).distance_squared_to(q[0]): best = s
		keep[best][1].append_array(q[1])
	for q in keep:
		var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var mid: Vector3 = q[0]
		for t in q[1]: for j in 3:
			var i := I[t + j]; st.set_color(a[Mesh.ARRAY_COLOR][i]); st.set_uv(a[Mesh.ARRAY_TEX_UV][i]); st.set_uv2(a[Mesh.ARRAY_TEX_UV2][i]); st.set_normal(a[Mesh.ARRAY_NORMAL][i]); st.add_vertex(V[i] - mid)
		var m := st.commit(); m.surface_set_material(0, me.surface_get_material(0)); out.append([m, mid, q[2]])
	cuts[n] = out; return out
