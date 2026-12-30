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
	var off := Vector3(1e6, 0, 0); _fly(0., off); _cinder(0., off, off); _lord(0., off, off) # the great ones are read from disk now, not when somebody comes near: 28 ms

const RINGS := [[0, Vector3(-4956, 58, 690), 125., 95., 1., 0.], [0, Vector3(-4970, 88, 640), 210., 170., -1., 2.], [0, Vector3(-5250, 90, 900), 240., 170., 1., 4.], [1, Vector3(-3796, 135, 150), 120., 110., -1., 1.], [1, Vector3(-3300, 120, -520), 260., 180., 1., 3.]] # which drake, centre, half-widths, way round, start
var drakes: Array = []
func _fly(d: float, eye: Vector3) -> void:
	if drakes.is_empty():
		for q in RINGS: var r := Rig.make("drake_%d" % q[0], world); r.scale = Vector3.ONE * (4.4 + .6 * sin(q[5] * 3.)); add_child(r); r.flap = q[5]; drakes.append([r, q, q[5] * 1.7, 0.])
	for k in drakes:
		var r: Rig = k[0]; var q: Array = k[1]; var c: Vector3 = q[1]; var sp := 15.; k[2] += d * sp / ((q[2] + q[3]) * .5); var a: float = k[2] * q[4]; var at := func(u: float) -> Vector3: return c + Vector3(cos(u) * q[2], sin(u * 2.3 + q[5]) * 16., sin(u) * q[3])
		var p: Vector3 = at.call(a); p.y = maxf(p.y, world.height(p.x, p.z) + 26.); var f: Vector3 = (at.call(a + .02 * q[4]) - at.call(a)).normalized(); r.visible = p.distance_squared_to(eye) < 1100. * 1100.; if not r.visible: continue
		r.position = p; r.rotation = Vector3(asin(clampf(f.y, -1., 1.)) * .8, atan2(-f.x, -f.z), .34 * q[4]); r.griffin(d, {speed = sp, ground = false, vy = f.y * sp, turn = -.6 * q[4]}); k[3] -= d
		if k[3] < 0. and p.distance_squared_to(eye) < 85. * 85.: k[3] = randf_range(14., 30.); Fx.sound(self, "growl", 14., .42, p)

const LAKE := Vector3(-4935, 0, 561)
var fire: Rig
var fire_a := 0.
var beat := 0.
var rest := 7.
func _cinder(d: float, eye: Vector3, who: Vector3) -> void: # he comes up out of the lake when somebody stands on its shore
	if not fire:
		fire = Rig.make("cinder", world); add_child(fire); fire.position = Vector3(LAKE.x, world.height(LAKE.x, LAKE.z) - 1., LAKE.z); fire.rotation.y = deg_to_rad(200.)
		for m in fire.meshes: m.extra_cull_margin = 45.
	var v := who - fire.position; var near := Vector2(v.x, v.z).length(); var want := near < 105.; if want and fire_a < .02 and fire_a + d * .22 >= .02: Fx.sound(self, "flare", 14., .35, fire.position + Vector3.UP * 6.); Fx.sound(self, "growl", 16., .30, fire.position + Vector3.UP * 16.)
	fire_a = move_toward(fire_a, 1. if want else 0., d * (.22 if want else .14)); fire.visible = fire_a > .002 and fire.position.distance_squared_to(eye) < 900. * 900.; if not fire.visible: return
	if fire_a > .98:
		if beat > 0.:
			var b0 := beat; beat += d / 5.; if b0 < .715 and beat >= .715: Fx.sound(self, "stomp", 18., .42, fire.position + Vector3.UP * 2.); Fx.sound(self, "flare", 10., .5, fire.position + Vector3.UP * 2.); _splash()
			if beat >= 1.: beat = 0.; rest = randf_range(8., 16.)
		else: rest -= d; if rest < 0.: beat = .001
	else: beat = 0.
	var yaw := atan2(-v.x, -v.z); if near < 105.: fire.rotation.y = rotate_toward(fire.rotation.y, yaw, d * .16)
	fire.cinder(d, {up = smoothstep(0., 1., fire_a), beat = beat, look = clampf(angle_difference(fire.rotation.y, yaw), -1., 1.) if want else 0.})

func _splash() -> void: # what the hammer throws up
	var at := fire.sk.global_transform * (fire.sk.get_bone_global_pose(fire.b["hand_r"]) * Vector3(0, 0, -17.)); at.y = fire.position.y + 1.5; var hot := Color(5., 1.5, .25)
	Fx.burst(self, at, {n = 70, col = hot, col2 = Color(1.6, .25, .04), size = 1.1, speed = 21., spread = 48., grav = Vector3(0, -13, 0), life = 2.6, glow = true}).visibility_aabb = AABB(Vector3(-40, -10, -40), Vector3(80, 50, 80))
	Fx.burst(self, at, {n = 22, kind = "chip", col = Color(.16, .12, .11), size = .9, speed = 17., spread = 50., grav = Vector3(0, -13, 0), life = 2.6, grow = .8}).visibility_aabb = AABB(Vector3(-40, -10, -40), Vector3(80, 50, 80))
	Fx.ring(self, at, Color(3., 1.1, .25, .9), 26., 1.1); Fx.flash(self, at + Vector3.UP * 4., Color(1., .5, .15), 14., 60., .9)

var lord: Rig
var lamp: SpotLight3D
var lord_a := 0.
var lord_said := false
func _lord(d: float, eye: Vector3, who: Vector3) -> void: # the one on the Unmade Throne: no more than drifting plates until you are inside with him
	if not lord:
		lord = Rig.make("regent", world); add_child(lord); var g := world.first("vl_throne"); lord.position = g.origin + Vector3(0, 14, 0); lord.rotation.y = g.basis.get_euler().y + PI
		var body := StaticBody3D.new(); var cs := CollisionShape3D.new(); var bx := BoxShape3D.new(); bx.size = Vector3(7., 12., 5.); cs.shape = bx; cs.position = Vector3(0, 6.5, -1.); body.add_child(cs); lord.add_child(body)
		lamp = SpotLight3D.new(); lamp.position = Vector3(3.5, 9., -17.); lamp.spot_range = 34.; lamp.spot_angle = 32.; lamp.light_color = Color(1., .90, .82); lamp.shadow_enabled = false; lamp.light_volumetric_fog_energy = 0.; lord.add_child(lamp); lamp.look_at_from_position(lord.global_transform * lamp.position, lord.global_transform * Vector3(0, 8., 0))
	lord.visible = lord.position.distance_squared_to(eye) < 420. * 420.; if not lord.visible: return
	var v := who - lord.position; var inside := Vector2(v.x, v.z).length() < 24. and v.y > -3. and v.y < 30.; lord_a = move_toward(lord_a, 1. if inside else 0., d * (.42 if inside else .22))
	if lord_a > .25 and inside and not lord_said: lord_said = true; Fx.sound(self, "snort", 6., .36, lord.position + Vector3.UP * 11.); Fx.sound(self, "stomp", 2., .5, lord.position + Vector3.UP * 3.)
	elif lord_a < .02: lord_said = false
	lamp.light_energy = 2. + 26. * lord_a; lamp.visible = lord.visible
	var l := lord.global_basis.inverse() * v; lord.regent(d, {a = lord_a, look = clampf(atan2(-l.x, -l.z), -1.1, 1.1) * lord_a})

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
	visible = true; _lord(d, eye, who); _fly(d, eye); _cinder(d, eye, who)
	for f in all:
		var r: Rig = f.rig; var q: float = r.position.distance_squared_to(eye); r.visible = q < 230. * 230.; _place(f, d, who); f.col.disabled = q > 50. * 50.; f.body.position = r.position
		if not r.visible: continue
		var ph := sin(r.phase) # a hoof comes down each time the stride crosses over
		if f.kind == "warden" and q < 1600. and f.v > .6 and signf(ph) != f.get("ph", 0.): Fx.sound(self, "stomp", -9., randf_range(.85, 1.05), r.position)
		f.ph = signf(ph)
		if f.a > .15 and not f.get("said", false): f.said = true; Fx.sound(self, {"warden": "snort", "seeker": "growl", "slag": "flare"}[f.kind], -3., randf_range(.88, 1.1) / r.scale.x, r.position + Vector3.UP * 1.8)
		elif f.a < .02: f.said = false
		var to := who - r.position; var look: float = clampf(wrapf(atan2(-to.x, -to.z) - f.yaw, -PI, PI), -1.3, 1.3) * f.a; r.call(f.kind, d, {speed = f.v, a = f.a, look = look})
