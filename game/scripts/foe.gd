class_name Foe extends Node3D
## One of the Unlit. Stiff parts that hover a hand's width apart, held together by a sick little light (models: tools/foes.py): there is no skeleton, every limb is turned here.
## moves: how it is done, seconds of warning, seconds until the blow is over, seconds to recover, reach, how wide (radians), harm
const KIND := {
	husk = {name = "Husk", hp = 60., walk = 1.7, run = 4.2, r = .5, h = 2.2, poise = 30., xp = 35., coins = 4, keep = 0., parts = ["body", "head", "arm_l", "arm_r", "leg_l", "leg_r"],
		moves = [["over", .72, .16, .85, 3.0, .9, 16.], ["sweep", .62, .20, .80, 3.2, 2.2, 12.]]},
	mason = {name = "Mason", hp = 160., walk = 1.3, run = 2.9, r = .95, h = 3.6, poise = 95., xp = 90., coins = 11, keep = 0., parts = ["body", "head", "arm_l", "arm_r", "leg_l", "leg_r"],
		moves = [["slam", 1.10, .16, 1.30, 5.2, TAU, 30.], ["sweep", .95, .24, 1.05, 4.0, 2.4, 24.]]},
	reed = {name = "Reed", hp = 44., walk = 2.0, run = 4.0, r = .45, h = 2.6, poise = 14., xp = 45., coins = 6, keep = 15., parts = ["body", "head", "arm_l", "arm_r", "leg_l", "leg_r"],
		moves = [["bow", 1.05, .10, 1.10, 34., .3, 15.]]},
	hound = {name = "Hound", hp = 38., walk = 2.4, run = 7.6, r = .6, h = 1.4, poise = 16., xp = 30., coins = 3, keep = 0., parts = ["body", "head", "leg_fl", "leg_fr", "leg_bl", "leg_br", "tail"],
		moves = [["leap", .50, .42, .90, 5.6, 1.1, 13.]]},
	glare = {name = "Glare", hp = 34., walk = 2.2, run = 4.6, r = .8, h = 1.6, poise = 12., xp = 45., coins = 7, keep = 11., parts = ["eye", "ring", "veil"],
		moves = [["beam", 1.25, .16, 1.30, 26., .3, 18.]]}}
## where each part turns, in metres from the ground between the feet (Astra's NOTES.md)
const AT := {
	husk = {body = [0., 1., 0.], head = [0., 1.719, .222], arm_l = [.42, 1.53, 0.], arm_r = [-.42, 1.53, 0.], leg_l = [.137, .94, 0.], leg_r = [-.137, .94, 0.]},
	mason = {body = [0., 1.39, 0.], head = [0., 3.017, .29], arm_l = [1.174, 2.93, 0.], arm_r = [-1.174, 2.93, 0.], leg_l = [.336, 1.308, 0.], leg_r = [-.336, 1.308, 0.]},
	reed = {body = [0., 1.27, 0.], head = [0., 2.071, 0.], arm_l = [.361, 2., 0.], arm_r = [-.361, 2., 0.], leg_l = [.107, 1.235, 0.], leg_r = [-.107, 1.235, 0.]},
	hound = {body = [0., .961, 0.], head = [0., 1.035, .696], leg_fl = [.436, 1.07, .48], leg_fr = [-.436, 1.07, .48], leg_bl = [.382, .969, -.51], leg_br = [-.382, .969, -.51], tail = [0., 1.008, -.769]},
	glare = {eye = [0., 0., 0.], ring = [0., 0., 0.], veil = [0., -.361, -.176]}}
var kind := ""
var D: Dictionary
var fray
var at := Vector3.ZERO # metres from the middle of the camp; y is a height above the sea
var yaw := 0.
var home := Vector3.ZERO
var hp := 1.
var full := 1.
var hard := 1.
var poise := 0.
var state := "idle" # idle, walk, hunt, wind, blow, rest, reel, dead
var t := 0.
var mv: Array = []
var hit := false
var ph := 0.
var go := 0. # how fast it is going, 0 to 1 of a run
var rng := RandomNumberGenerator.new()
var part := {}
var far: MeshInstance3D
var side := 1.
var goal := Vector3.ZERO
var from := Vector3.ZERO
var aim := Vector3.ZERO
var white := 0. # just been struck
var bits := [] # what it falls into
var beam: MeshInstance3D
var seen := 0.

static var skinned := {}
static func model(w: World, n: String, size: Vector3) -> Array: # [near, details, far]; a plain block while there is no model
	if ResourceLoader.exists("res://models/%s.glb" % n): var e := w.load_asset(n); if not skinned.has(n): skinned[n] = true; for q in [e.mesh, e.det, e.far]: if q: w.skin_mesh(q)
	if ResourceLoader.exists("res://models/%s.glb" % n): var e: Dictionary = w.lib[n]; return [e.mesh, e.det, e.far]
	var b := BoxMesh.new(); b.size = size; var m := StandardMaterial3D.new(); m.albedo_color = Color(.25, .27, .32); b.material = m; return [b, null, b]
func setup(f, k: String, p: Vector3, seed_: int, tier: float) -> void:
	fray = f; kind = k; D = KIND[k]; at = p; home = p; rng.seed = seed_; hard = .85 + .30 * tier; full = D.hp * (1.45 + .45 * tier); hp = full; poise = D.poise; yaw = rng.randf() * TAU; t = rng.randf() * 4.; side = 1. if rng.randf() < .5 else -1.; ph = rng.randf() * 6.
	for n in D.parts:
		var mi := MeshInstance3D.new(); var m := model(f.w, "fo_%s_%s" % [k, n], Vector3(.4, D.h * .3, .3)); mi.mesh = m[0]; add_child(mi); part[n] = mi
		if m[1]: var de := MeshInstance3D.new(); de.mesh = m[1]; de.visibility_range_end = 18.; de.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.add_child(de)
	far = MeshInstance3D.new(); far.mesh = model(f.w, "fo_%s_all" % k, Vector3(.8, D.h, .6))[2]; add_child(far); far.visible = false
	if far.mesh == null: far.mesh = model(f.w, "fo_%s_all" % k, Vector3.ONE)[0]
func middle() -> Vector3: return global_position + Vector3.UP * (D.h * .55 if kind != "glare" else 0.)
func alive() -> bool: return state != "dead"

static func swing(u: float) -> float: return lerpf(0., 1., ease(u, -1.8)) # winding up
func pose(d: float, look: Vector3) -> void:
	var J: Dictionary = AT[kind]; var w := Time.get_ticks_msec() * .001 + ph; var wu := 0.; var bl := 0.; var name_: String = mv[0] if mv.size() else ""
	if state == "wind": wu = swing(clampf(t / mv[1], 0., 1.))
	elif state == "blow": wu = 1. - clampf(t / (mv[2] * .7), 0., 1.); bl = 1. - wu
	elif state == "rest": bl = 1. - smoothstep(.35, 1., t / mv[3])
	ph += d * (3. + 5.5 * go) * (1. if go > .03 else 0.) * (1.7 if kind == "hound" else .75 if kind == "mason" else 1.); var a := sin(ph); var c := cos(ph); var reel := sin(clampf(t / .5, 0., 1.) * PI) if state == "reel" else 0.
	var lk := clampf(wrapf(atan2(look.x - global_position.x, look.z - global_position.z) - yaw, -PI, PI), -1.1, 1.1) * (1. if state != "idle" else .2)
	var B := {}; var O := {}; for n in J: B[n] = Basis(); O[n] = Vector3(J[n][0], J[n][1], J[n][2])
	if kind == "glare":
		var fast := 1. + wu * 9.; ring_ += d * fast * 1.1; var bob := Vector3(0, sin(w * 1.4) * .16, 0); var tilt := Basis(Vector3.RIGHT, clampf(atan2(global_position.y - look.y, Vector2(look.x - global_position.x, look.z - global_position.z).length()), -1.2, 1.2) if state != "idle" else .2)
		B.eye = tilt * Basis.from_scale(Vector3.ONE * (1. + .22 * wu - .5 * bl)); B.ring = tilt * Basis(Vector3.BACK, ring_) * Basis.from_scale(Vector3.ONE * (1. - .22 * wu + .35 * bl)); B.veil = Basis(Vector3.RIGHT, .25 * go + .12 * sin(w * 1.9)) * Basis(Vector3.BACK, .1 * sin(w * 1.3)); for n in O: O[n] += bob + Vector3(0, 0, -.5 * reel)
	elif kind == "hound":
		var cr := wu * .34; var gal := smoothstep(.45, .8, go); var sw := .62 * minf(go * 2.4, 1.); var lift := sin(clampf(t / mv[2], 0., 1.) * PI) if state == "blow" else 0.
		var y: float = -cr + absf(c) * .07 * go - .25 * reel; var bp := .26 * wu - .42 * lift * (1. - 2. * bl) + a * .10 * gal; B.body = Basis(Vector3.RIGHT, bp) * Basis(Vector3.BACK, .5 * reel)
		for n in ["leg_fl", "leg_fr", "leg_bl", "leg_br"]:
			var fr: bool = n[4] == "f"; var lf: bool = n[5] == "l"; var q := ph + (0. if fr == lf else PI) * (1. - gal) + (0. if fr else PI * .9) * gal + (.35 if lf else 0.) * gal; B[n] = Basis(Vector3.RIGHT, sin(q) * sw * (1. - lift) + (-1. if fr else 1.) * (.9 * lift + .35 * wu)); O[n].y += maxf(cos(q), 0.) * .10 * go
		B.head = Basis(Vector3.UP, lk * .8) * Basis(Vector3.RIGHT, .30 * wu - .35 * lift + .08 * sin(w * 1.7)); B.tail = Basis(Vector3.UP, sin(w * 5.) * (.15 + .35 * go)) * Basis(Vector3.RIGHT, .25 * wu); for n in O: O[n].y += y
	else:
		var lum: float = {husk = 1., mason = .55, reed = .8}[kind]; var y: float = (absf(c) - .5) * .09 * go * D.h * .4 - .07 * D.h * reel - .05 * D.h * wu; var by := 0.; var bp := .10 * lum + .16 * go; var ar := Vector2(a * .55 * go, 0.); var al := Vector2(-a * .55 * go, 0.); var out := .10 + .03 * sin(w * 1.3)
		match name_:
			"over": ar = ar.lerp(Vector2(-2.85, 0), wu).lerp(Vector2(-.55, .1), bl); bp += -.28 * wu + .42 * bl; by = -.35 * wu + .25 * bl; al = al.lerp(Vector2(-.9, 0), maxf(wu, bl) * .7)
			"sweep": ar = ar.lerp(Vector2(-1.45, -1.45), wu).lerp(Vector2(-1.35, 1.15), bl); by = -.75 * wu + .65 * bl; bp += .12 * bl; al = al.lerp(Vector2(.5, 0), wu)
			"slam": ar = ar.lerp(Vector2(-2.9, .1), wu).lerp(Vector2(-.75, .15), bl); al = al.lerp(Vector2(-2.9, -.1), wu).lerp(Vector2(-.75, -.15), bl); bp += -.32 * wu + .55 * bl; y -= .10 * D.h * bl
			"bow": var k := maxf(wu, bl); al = al.lerp(Vector2(-1.55 + aim.y, .55), k); ar = ar.lerp(Vector2(-1.55 + aim.y, .55 - .9 * wu), k); by = .75 * k; bp = lerpf(bp, 0., k)
		if state == "reel": bp -= .55 * reel; ar = ar.lerp(Vector2(.6, -.6), reel); al = al.lerp(Vector2(.6, .6), reel)
		var bb := Basis(Vector3.UP, by) * Basis(Vector3.RIGHT, bp) * Basis(Vector3.BACK, .05 * a * go); B.body = bb; var hip: Vector3 = O.body
		for n in ["head", "arm_l", "arm_r"]: O[n] = hip + bb * (O[n] - hip)
		B.head = bb * Basis(Vector3.UP, lk - by) * Basis(Vector3.RIGHT, -bp * .7 + .07 * sin(w * .9) + .3 * reel) * Basis(Vector3.BACK, .12 * sin(w * .6))
		B.arm_r = bb * Basis(Vector3.UP, ar.y) * Basis(Vector3.BACK, -out) * Basis(Vector3.RIGHT, ar.x); B.arm_l = bb * Basis(Vector3.UP, al.y) * Basis(Vector3.BACK, out) * Basis(Vector3.RIGHT, al.x)
		B.leg_l = Basis(Vector3.RIGHT, a * .62 * go + .1 * wu); B.leg_r = Basis(Vector3.RIGHT, -a * .62 * go - .25 * maxf(wu, bl)); O.leg_l.y += maxf(c, 0.) * .10 * go * D.h * .4; O.leg_r.y += maxf(-c, 0.) * .10 * go * D.h * .4
		for n in O: O[n].y += y
	for n in part: part[n].transform = Transform3D(B[n], O[n] + Vector3(0, .012 * sin(w * 2.1 + n.length()), 0))
var ring_ := 0.

func strike(harm: float, push: Vector3, force: float) -> void: # struck by the hero
	if state == "dead": return
	hp -= harm; white = 1.; poise -= force; seen = 9.; if state in ["idle", "walk"]: state = "hunt"; t = 0.
	at += push * (.25 if kind == "mason" else .8); if hp <= 0.: fall(push); return
	if poise <= 0. and state != "reel": poise = D.poise * 2.2; state = "reel"; t = 0.; mv = []; _dark()
func _dark() -> void: if beam: beam.queue_free(); beam = null
func fall(push: Vector3) -> void:
	state = "dead"; t = 0.; _dark(); far.visible = false
	for n in part: var p: MeshInstance3D = part[n]; p.visible = true; bits.append([p, push * rng.randf_range(1., 3.) + Vector3(rng.randf_range(-1.6, 1.6), rng.randf_range(1.5, 4.5), rng.randf_range(-1.6, 1.6)), Vector3(rng.randf() - .5, rng.randf() - .5, rng.randf() - .5).normalized(), rng.randf_range(2., 7.)])
func _tumble(d: float) -> bool: # true when there is nothing left
	t += d
	for q in bits:
		var p: MeshInstance3D = q[0]; q[1].y -= 16. * d; var o: Vector3 = p.global_position + q[1] * d; var g: float = fray.w.height(o.x, o.z) + .16
		if o.y < g: o.y = g; q[1] = Vector3(q[1].x * .55, -q[1].y * .28 if q[1].y < -1.5 else 0., q[1].z * .55); q[3] *= .5
		p.global_transform = Transform3D(Basis(q[2], q[3] * d) * p.global_transform.basis, o); if t > 2.6: p.scale *= maxf(1. - d * 2.6, .01)
	return t > 4.2
var wait := 1. # seconds before it dares again
var lift := 0.
func mv_reach() -> float: return D.moves[0][4]
