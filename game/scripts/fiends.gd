class_name Fiends extends Node3D
## Patrols on the roads of the second island. They keep to the edge of the road, stop when somebody comes close, turn, and watch until they have gone. Nothing here attacks.
var world: World
var all: Array = []
# road, start along it (0..1), pace, who: [kind, sideways, behind, size]
const BANDS := [
	["pilgrim", .16, 1.7, [["warden", 3.4, 0., 1.], ["warden", -3.4, 1.5, 1.07], ["seeker", 3.8, 5.5, 1.]]], ["pilgrim", .62, 1.6, [["warden", -3.6, 0., 1.12], ["seeker", 3.6, -2., .95], ["seeker", -3.8, 4.5, 1.05]]], ["forge", .4, 1.4, [["warden", 3.3, 0., 1.04]]],
	["south", .28, 2.6, [["seeker", 3.4, 0., 1.05], ["seeker", -3.5, 2.5, .95], ["seeker", 3.9, 5., 1.]]], ["south", .75, 1.6, [["warden", 3.4, 0., 1.], ["warden", -3.4, 0., 1.]]], ["west", .22, 1.7, [["warden", 3.5, 0., 1.1], ["seeker", -3.5, 1., 1.]]],
	["west", .62, 1.3, [["slag", 4.4, 0., 1.]]], ["west", .84, 1.2, [["slag", -4.4, 0., 1.15], ["slag", 4.6, 6., .85]]], ["anvil", .35, 1.2, [["slag", 4.4, 0., 1.1]]], ["anvil", .8, 1.2, [["slag", -4.5, 0., .9], ["slag", 4.5, 3., 1.2]]], ["coastw", .35, 1.3, [["slag", 4.5, 0., 1.]]], ["coastw", .8, 1.2, [["slag", -4.4, 0., 1.1]]]]
const PACE := {"warden": 1., "seeker": 1., "slag": 1.}
func setup(w: World) -> void:
	world = w; var roads: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://world/roads.json")); var rng := RandomNumberGenerator.new(); rng.seed = 7
	for b in BANDS:
		var line: Array = roads[b[0]]; var pts := PackedVector2Array(); var at := PackedFloat32Array(); var L := 0.
		for q in line:
			var v := Vector2(q[0], q[1]); if pts.size(): L += v.distance_to(pts[-1])
			pts.append(v); at.append(L)
		for m in b[3]:
			var r := Rig.make(m[0], w); add_child(r); r.scale = Vector3.ONE * m[3]; r.seed_t = rng.randf() * 90.; r.phase = rng.randf() * 6.; r.visible = false; var s: float = clampf(b[1] * L - m[2], 9., L - 9.)
			var body := AnimatableBody3D.new(); body.sync_to_physics = false; var cs := CollisionShape3D.new(); var cp := CapsuleShape3D.new(); cp.radius = {"warden": .7, "seeker": .55, "slag": .8}[m[0]] * m[3]; cp.height = {"warden": 2.8, "seeker": 1.3, "slag": 3.}[m[0]] * m[3]; cs.shape = cp; cs.position.y = cp.height * .5; cs.disabled = true; body.add_child(cs); add_child(body)
			for mi in r.meshes: (mi as MeshInstance3D).visibility_range_end = 230.
			all.append({rig = r, kind = m[0], pts = pts, at = at, L = L, s = s, dir = 1., side = m[1], pace = b[2], a = 0., yaw = 0., body = body, col = cs, v = b[2]}); _place(all[-1], 0., Vector3(1e9, 0, 0))

func _on(f: Dictionary, s: float) -> Vector2:
	var i: int = clampi((f.at as PackedFloat32Array).bsearch(s), 1, f.pts.size() - 1); return (f.pts[i - 1] as Vector2).lerp(f.pts[i], clampf((s - f.at[i - 1]) / maxf(f.at[i] - f.at[i - 1], .01), 0., 1.))

func _place(f: Dictionary, d: float, who: Vector3) -> void:
	var r: Rig = f.rig; var to := who - r.position; to.y = 0.; var near := to.length() < (17. if f.a > .1 else 14.) and absf(who.y - r.position.y) < 8.; f.a = move_toward(f.a, 1. if near else 0., d * 1.6)
	f.v = move_toward(f.v, 0. if near else f.pace, d * 2.2); f.s += f.v * f.dir * d
	if f.s > f.L - 8.: f.s = f.L - 8.; f.dir = -1.
	elif f.s < 8.: f.s = 8.; f.dir = 1.
	var c: Vector2 = _on(f, f.s); var h: Vector2 = (_on(f, minf(f.s + 3., f.L)) - _on(f, maxf(f.s - 3., 0.))).normalized(); var q: Vector2 = c + Vector2(-h.y, h.x) * f.side; var y := world.height(q.x, q.y); r.position = Vector3(q.x, lerpf(r.position.y, y, 1. - exp(-d * 12.)) if d > 0. and absf(r.position.y - y) < 2. else y, q.y)
	h *= f.dir; var want := atan2(-h.x, -h.y); if near: want = lerp_angle(want, atan2(-to.x, -to.z), f.a)
	f.yaw = lerp_angle(f.yaw, want, 1. - exp(-d * 2.6)) if d > 0. else want; r.rotation.y = f.yaw

func update(d: float, eye: Vector3, who: Vector3) -> void:
	if eye.x > -2200.: 
		if visible: visible = false; for f in all: f.col.disabled = true
		return
	visible = true
	for f in all:
		var r: Rig = f.rig; var q: float = r.position.distance_squared_to(eye); r.visible = q < 230. * 230.; _place(f, d, who); f.col.disabled = q > 50. * 50.; f.body.position = r.position
		if not r.visible: continue
		var ph := sin(r.phase) # a hoof comes down each time the stride crosses over
		if f.kind == "warden" and q < 1600. and f.v > .6 and signf(ph) != f.get("ph", 0.): Fx.sound(self, "stomp", -9., randf_range(.85, 1.05), r.position)
		f.ph = signf(ph)
		if f.a > .15 and not f.get("said", false): f.said = true; Fx.sound(self, {"warden": "snort", "seeker": "growl", "slag": "flare"}[f.kind], -3., randf_range(.88, 1.1) / r.scale.x, r.position + Vector3.UP * 1.8)
		elif f.a < .02: f.said = false
		var to := who - r.position; var look: float = clampf(wrapf(atan2(-to.x, -to.z) - f.yaw, -PI, PI), -1.3, 1.3) * f.a; r.call(f.kind, d, {speed = f.v, a = f.a, look = look})
