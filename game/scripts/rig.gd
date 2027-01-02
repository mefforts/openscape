class_name Rig extends Node3D
## Procedural animation: every pose is a continuous function of time and motion, evaluated each rendered frame,
## so movement stays smooth at any frame rate (no baked keyframes to step through).
var sk: Skeleton3D
var b := {}
var q := {}
var seat := Vector3.ZERO
var phase := 0.0
var flap := 0.0
var air := 0.0
var spd := 0.0
var lag := Vector3.ZERO
var act := {}
var meshes: Array = []

static var warm := {} # what breathes is lit in its own way (shaders/cel.gdshaderinc), and the lying snow of high country is for rock and roofs
static func _warm(m: MeshInstance3D) -> void:
	for i in m.mesh.get_surface_count():
		var a := m.mesh.surface_get_material(i) as ShaderMaterial
		if not a or not a.shader.resource_path.ends_with("surface.gdshader"): continue
		if not warm.has(a): var c := ShaderMaterial.new(); c.shader = load("res://shaders/living.gdshader"); warm[a] = c
		m.set_surface_override_material(i, warm[a])
static func make(n: String, w: World) -> Rig:
	var r := Rig.new(); var s: Node = (load("res://models/%s.glb" % n) as PackedScene).instantiate(); r.add_child(s); r.sk = s.find_children("*", "Skeleton3D", true, false)[0]
	for m in s.find_children("*", "MeshInstance3D", true, false): m.extra_cull_margin = 4.; r.meshes.append(m); _warm(m)
	for i in r.sk.get_bone_count(): r.b[r.sk.get_bone_name(i)] = i; r.q[i] = Quaternion.IDENTITY
	var a := s.find_child("at_seat", true, false); if a: r.seat = a.position
	return r

func p(n: String, x := 0., y := 0., z := 0.) -> void: tgt[b[n]] = Quaternion.from_euler(Vector3(x, y, z))
var tgt := {}
func flush(d: float, rate := 16.) -> void:
	var k := 1. - exp(-d * rate)
	for i in tgt: q[i] = (q[i] as Quaternion).slerp(tgt[i], k); sk.set_bone_pose_rotation(i, q[i])

func root_y(y: float) -> void: sk.set_bone_pose_position(0, sk.get_bone_rest(0).origin + Vector3(0, y, 0))

## s: speed, vy, ground, mount ("", horse, griffin), glide, swim, turn, tool ("" chop mine cast hold drill), tp (0..1 phase)
func hero(d: float, s: Dictionary) -> void:
	var t := Time.get_ticks_msec() * .001; spd = lerpf(spd, s.speed, 1. - exp(-d * 9.)); var r := clampf(spd / 6., 0., 1.4); phase += d * spd * 1.42; var a := sin(phase); var c := cos(phase); var br := sin(t * 1.7)
	air = move_toward(air, 0. if s.ground else 1., d * 6.); var rate := 16.; var by := 0.
	var g := 1. - air
	if s.mount != "":
		var bob: float = s.get("bob", 0.); p("root"); p("spine", -.10 - bob * .06 - .25 * s.get("lean", 0.)); p("chest", -.05 + bob * .05); p("head", .12 + .2 * s.get("lean", 0.))
		for x in [["l", -1.], ["r", 1.]]: p("leg_" + x[0], 1.02, -.25 * x[1], .62 * x[1]); p("shin_" + x[0], -1.15); p("foot_" + x[0], .25); p("arm_" + x[0], .72 + bob * .06, 0, .10 * x[1]); p("fore_" + x[0], .62, 0, -.12 * x[1]); p("hand_" + x[0])
	elif s.swim:
		p("root", (-.95 if r > .2 else -.25) - .75 * s.get("dive", 0.)); p("spine", .1); p("chest", .1 + .05 * br); p("head", .75 if r > .2 else .2)
		for x in [["l", -1., 0.], ["r", 1., PI]]: var ph: float = t * (6. if r > .2 else 3.) + x[2]; p("leg_" + x[0], .35 * sin(ph)); p("shin_" + x[0], -.35 - .3 * cos(ph)); p("foot_" + x[0], -.6); p("arm_" + x[0], 1.5 + 1.2 * sin(ph * .5 + x[2]), 0, (.5 + .5 * cos(ph * .5)) * x[1]); p("fore_" + x[0], .4)
	elif air > .55:
		var gl: bool = s.glide; p("root", -.12 if gl else -.05); p("spine", -.1); p("chest"); p("head", .15)
		for x in [["l", -1.], ["r", 1.]]: p("leg_" + x[0], (.75 if x[1] < 0 else -.10) if not gl else .18 * sin(t * 2. + x[1]), 0, .06 * x[1]); p("shin_" + x[0], -1.05 if x[1] < 0 and not gl else -.45); p("foot_" + x[0], -.45); p("arm_" + x[0], .3, 0, (1.45 if gl else .75) * x[1]); p("fore_" + x[0], .35)
		rate = 11.
	else:
		var run := smoothstep(.55, 1.1, r); by = (absf(c) * .055 - .03) * r; p("root", -.10 * r - .05 * run, a * .12 * r, c * .03 * r); p("spine", -.06 * r + br * .012, -a * .12 * r); p("chest", -.03 * r + br * .018, -a * .16 * r); p("neck", .04 * r); p("head", .10 * r - br * .01, a * .14 * r + s.turn * .25)
		for x in [["l", -1., 1.], ["r", 1., -1.]]:
			var sw: float = a * x[2]; var cw: float = c * x[2]; p("leg_" + x[0], sw * (.62 + .22 * run) * minf(r * 1.3, 1.) + .08 * r, 0, .025 * x[1]); p("shin_" + x[0], -(.12 + maxf(cw, 0.) * (1.05 + .55 * run) + .22 * maxf(sw, 0.)) * minf(r * 1.4, 1.) - .02); p("foot_" + x[0], (maxf(-cw, 0.) * -.30 + maxf(sw, 0.) * .32) * minf(r * 1.3, 1.))
			p("arm_" + x[0], -sw * (.55 + .30 * run) * minf(r * 1.3, 1.) + br * .02, 0, (.13 + .05 * run) * x[1]); p("fore_" + x[0], .22 + (.42 + .65 * run) * minf(r, 1.) + maxf(-sw, 0.) * .3 * r, 0, -.10 * x[1]); p("hand_" + x[0])
	var tp: float = s.get("tp", 0.)
	match s.tool:
		"chop": # horizontal timber swing: coil, whip, follow-through
			var w := _swing(tp); rate = 26.; var wu := maxf(w, 0.); p("root", -.12, -.42 * w); p("spine", -.12, -.24 * w); p("chest", -.10 - .10 * (1. - w), -.46 * w); p("arm_r", 1.34 + .26 * w, -.25 * w, .10 + .30 * w); p("fore_r", .40 + .75 * wu); p("hand_r", -1.05 + .45 * w, 0, 0); p("leg_l", .30, .1, -.14); p("shin_l", -.38); p("leg_r", -.24, 0, .14); p("shin_r", -.18); p("head", .08, .75 * w)
		"mine": # overhead arc
			var w := _swing(tp); rate = 26.; p("root", -.12 + .10 * w); p("spine", -.20 + .28 * w); p("chest", -.22 + .34 * w); p("arm_r", 1.55 + 1.15 * w, 0, -.10); p("fore_r", .45 + .55 * maxf(w, 0.)); p("arm_l", 1.50 + 1.05 * w, 0, .12); p("fore_l", .60 + .4 * maxf(w, 0.)); p("hand_r", -.35 + .5 * w); p("leg_l", .34, .1, -.12); p("shin_l", -.42); p("leg_r", -.18, 0, .12); p("shin_r", -.2); p("head", -.12 * w)
		"drill":
			var j := sin(t * 70.) * .025; rate = 30.; p("root", -.16); p("spine", -.14 + j); p("chest", -.10, .15); p("arm_r", 1.05 + j, 0, .05); p("fore_r", .62 - j); p("arm_l", 1.15 - j, .35, .28); p("fore_l", .55); p("hand_r", -.12); p("leg_l", .42, 0, -.12); p("shin_l", -.5); p("leg_r", -.28, 0, .12); p("shin_r", -.15)
		"cast":
			var w := _swing(tp); rate = 22.; p("spine", .10 * w, .15 * w); p("chest", .14 * w, .2 * w); p("arm_r", 1.0 + 1.35 * w, 0, .10); p("fore_r", .55 + .6 * maxf(w, 0.)); p("hand_r", .25 + .3 * w); p("arm_l", .4, 0, -.25)
		"fish":
			p("arm_r", .82 + .02 * br, 0, -.06); p("fore_r", .72); p("hand_r", .30); p("arm_l", .75, .35, .18); p("fore_l", .85); p("spine", -.03 + br * .015)
		"reel":
			var j := sin(t * 13.); rate = 24.; p("arm_r", 1.25 + .06 * j, 0, -.06); p("fore_r", .95); p("hand_r", .55); p("arm_l", .85 + .12 * j, .4, .22); p("fore_l", 1.0 + .2 * cos(t * 13.)); p("spine", .16); p("chest", .10); p("leg_l", .25); p("shin_l", -.3); p("leg_r", -.15)
		"ready": # a blade in the hand, weight on the back foot when standing
			if s.mount == "" and not s.swim and g > .6: var st := 1. - minf(r * 2., 1.); p("arm_r", .30 - a * .30 * r, 0, .22); p("fore_r", .95 - .35 * minf(r, 1.)); p("hand_r", -.25); p("arm_l", .35 * st + a * .4 * r, 0, -.25); p("fore_l", .75); p("chest", -.05, -.28 * st); p("leg_l", .22 * st + a * .62 * minf(r * 1.3, 1.) * (1. if r > .05 else 0.), .1, -.10); p("shin_l", -.26 * st - (.12 + maxf(c, 0.) * 1.05) * minf(r * 1.4, 1.)); p("head", .05, .22 * st)
		"cut", "back": # across, from the right; and back again from the left
			var w := _swing(tp) * (1. if s.tool == "cut" else -1.); rate = 32.; var on := absf(w); p("root", -.14, -.46 * w); p("spine", -.10, -.30 * w); p("chest", -.10, -.55 * w); p("arm_r", 1.36, -.55 * w, .15 + .75 * w); p("fore_r", .30 + .65 * maxf(w, 0.) + .5 * maxf(-w, 0.) * float(s.tool == "back")); p("hand_r", -1.10 + .35 * w); p("arm_l", .55 * on, 0, -.55); p("fore_l", .9); p("leg_l", .42, .1, -.14); p("shin_l", -.50); p("leg_r", -.34, 0, .14); p("shin_r", -.22); p("head", .08, .85 * w)
		"stab":
			var w := _swing(tp); rate = 34.; var th := maxf(-w, 0.); var wu := maxf(w, 0.); p("root", -.10 - .22 * th, -.35 * wu + .30 * th); p("spine", -.12 * th, -.25 * wu + .2 * th); p("chest", -.08, -.55 * wu + .45 * th); p("arm_r", -.55 * wu + 1.52 * th + .3, 0, .12); p("fore_r", 1.75 * wu + .10); p("hand_r", -1.35 * wu - 1.45 * th - .1); p("arm_l", .9 * wu - .5 * th, 0, -.35); p("fore_l", .6); p("leg_l", .30 + .55 * th, 0, -.08); p("shin_l", -.42 - .3 * th); p("leg_r", -.30 - .45 * th, 0, .08); p("shin_r", -.18); p("head", .1 * th, .5 * wu - .4 * th)
		"smash", "quake":
			var w := _swing(tp); rate = 26.; var big := 1. if s.tool == "quake" else .8; p("root", -.14 + .16 * w * big); p("spine", -.24 + .34 * w * big); p("chest", -.24 + .38 * w * big); p("arm_r", 1.50 + 1.30 * w, 0, -.10); p("fore_r", .40 + .60 * maxf(w, 0.)); p("arm_l", 1.45 + 1.2 * w, 0, .12); p("fore_l", .55 + .4 * maxf(w, 0.)); p("hand_r", -.45 + .5 * w); p("leg_l", .42, .1, -.14); p("shin_l", -.55); p("leg_r", -.30, 0, .14); p("shin_r", -.25); p("head", -.14 * w); by = .16 * maxf(w, 0.) * float(s.tool == "quake")
		"spin":
			var u := smoothstep(.12, .80, tp); rate = 40.; p("root", -.16, TAU * u); p("spine", -.10, -.15); p("chest", -.08, .30); p("arm_r", 1.42, 0, 1.05); p("fore_r", .20); p("hand_r", -1.35); p("arm_l", .9, 0, -.9); p("fore_l", .4); p("leg_l", .45, 0, -.22); p("shin_l", -.6); p("leg_r", -.35, 0, .22); p("shin_r", -.4)
		"drink": # the flask in the left hand, up and back
			var u := sin(clampf(tp * 1.15, 0., 1.) * PI) ** .5; rate = 18.; p("arm_l", 1.35 * u, .35 * u, .32 * u); p("fore_l", 1.75 * u); p("hand_l", .4 * u); p("head", -.42 * u); p("chest", -.12 * u); p("arm_r", .25, 0, .25); p("fore_r", .5); p("hand_r", -.25)
		"down": # on the knees, then no further
			rate = 7.; p("root", -.25 * tp); p("spine", -.45 * tp); p("chest", -.35 * tp); p("head", -.55 * tp); p("arm_r", .25, 0, .15); p("arm_l", .25, 0, -.15); p("fore_r", .3); p("fore_l", .3); p("leg_l", .15 * tp); p("shin_l", -1.65 * tp); p("leg_r", .1 * tp); p("shin_r", -1.65 * tp); by = -.46 * tp
		"hold": if s.mount == "" and not s.swim and g > .6: p("fore_r", .62 + .25 * r); p("arm_r", .12 - a * .25 * r, 0, .14)
	var tk: float = s.get("tuck", 0.)
	if tk > 0.: # head over heels
		var u := smoothstep(0., .92, tk); var cu := sin(clampf(tk, 0., 1.) * PI) ** .6; rate = 60.; p("root", -TAU * u); p("spine", -.55 * cu); p("chest", -.55 * cu); p("head", -.6 * cu); by = -.42 * cu
		for x in [["l", -1.], ["r", 1.]]: p("leg_" + x[0], 1.9 * cu); p("shin_" + x[0], -2.0 * cu); p("arm_" + x[0], 1.2 * cu, 0, .25 * x[1]); p("fore_" + x[0], 1.4 * cu)
	# cape and scarf: lagged springs driven by real velocity
	var v: Vector3 = s.vel; var want := Vector3(clampf(-v.z * .105 - maxf(-v.y, 0) * .06, -.05, 1.35), 0, clampf(v.x * .05, -.4, .4)); lag = lag.lerp(want, 1. - exp(-d * 5.)); var fl := .05 + .075 * lag.x
	if s.mount == "" and tgt.has(b["spine"]):
		for i in 4: p("cape%d" % i, -(lag.x * [.42, .30, .20, .12][i] + sin(t * (4.6 + lag.x * 5.) - i * 1.05) * fl * (.5 + .4 * i)), sin(t * 2.3 - i) * .03, lag.z * .4 + sin(t * 3.1 - i * .8) * fl * .4)
	else:
		for i in 4: p("cape%d" % i, -([.75, .35, .1, .0][i] + lag.x * .25 + sin(t * 6.5 - i * 1.05) * fl * (.5 + .4 * i)), 0, sin(t * 3.1 - i * .8) * .05)
	for i in 3: p("scarf%d" % i, 1.0 * maxf(0., 1. - lag.x * 1.1) * (.9 if i == 0 else .25) * -1. * -1. - sin(t * (5. + lag.x * 6.) - i * 1.2) * (.08 + .13 * lag.x), sin(t * 4.1 - i) * .18 * (.3 + lag.x), 0)
	root_y(by if s.mount == "" else 0.); flush(d, rate)
	var gripw := 1. if s.tool in ["chop", "mine", "drill", "smash", "quake"] else 0.; grip = move_toward(grip, gripw, d * 6.)
	if grip > .01: # off hand holds the haft: slide toward the head on the wind-up, like a real swing
		var hr := sk.get_bone_global_pose(b["hand_r"]); var up := clampf(_swing(tp), 0., 1.) * .16 if s.tool != "drill" else 0.; _reach("l", hr * Vector3(0, -.07, -.30 - up) if s.tool != "drill" else hr * Vector3(-.10, .02, -.34), Vector3(-.8, -1, .3), grip)

var grip := 0.
func _reach(side: String, t: Vector3, pole: Vector3, w: float) -> void: reach("arm_" + side, "fore_" + side, "hand_" + side, t, pole, w)
func reach(upper: String, lower: String, end: String, t: Vector3, pole: Vector3, w: float) -> void: # analytic two-bone IK
	var a: int = b[upper]; var f: int = b[lower]; var h: int = b[end]; var S := sk.get_bone_global_pose(a).origin; var r1 := sk.get_bone_rest(f).origin; var r2 := sk.get_bone_rest(h).origin; var l1 := r1.length(); var l2 := r2.length()
	var v := t - S; var D := clampf(v.length(), absf(l1 - l2) + .01, l1 + l2 - .005); v = v.normalized(); var ax := v.cross(pole.normalized()).normalized(); var al := acos(clampf((l1 * l1 + D * D - l2 * l2) / (2. * l1 * D), -1, 1)); var u := v.rotated(ax, al); var e := S + u * l1; var fd := (S + v * D - e).normalized()
	var pg := sk.get_bone_global_pose(sk.get_bone_parent(a)).basis.get_rotation_quaternion(); var ga := Quaternion(r1.normalized(), u); var gf := Quaternion(r2.normalized(), fd)
	sk.set_bone_pose_rotation(a, (q[a] as Quaternion).slerp(pg.inverse() * ga, w)); sk.set_bone_pose_rotation(f, (q[f] as Quaternion).slerp(ga.inverse() * gf, w))

func _swing(t: float) -> float: # +1 wound up, -1 struck
	if t < .42: return lerpf(-.15, 1., ease(t / .42, -1.8))
	if t < .56: return lerpf(1., -1., pow((t - .42) / .14, 1.6))
	return lerpf(-1., -.15, ease((t - .56) / .44, -1.6))

var seed_t := 0.
func horse(d: float, s: Dictionary) -> void:
	var z: float = s.get("graze", 0.); var t := Time.get_ticks_msec() * .001 + seed_t; spd = lerpf(spd, s.speed, 1. - exp(-d * 7.)); var r := clampf(spd / 10.8, 0., 1.2); var cad := minf(spd, 11.) + maxf(spd - 11., 0.) * .30; phase += d * (cad * .92 + (0.8 if spd > .3 else 0.)); var gal := smoothstep(.5, .85, r); var m := minf(r * 2.2, 1.)
	var off := {"f1l": 0.0, "f1r": lerpf(PI, .7, gal), "h1l": lerpf(PI, 2.7, gal), "h1r": lerpf(0., 3.3, gal)}
	for f in ["l", "r"]:
		for e in ["f", "h"]:
			var ph: float = phase + off[e + "1" + f]; var A := lerpf(.42, .82, gal) * m; var fo := 1. if e == "f" else -1.; var lift := maxf(cos(ph), 0.); p(e + "1" + f, sin(ph) * A + (.06 if e == "f" else -.05) * m); p(e + "2" + f, (-lift * (1.25 if e == "f" else 1.0) * m) if e == "f" else (-lift * .95 * m + sin(ph) * .12 * m)); p(e + "3" + f, -lift * .9 * m if e == "f" else lift * .55 * m)
	var g := sin(phase + .6); p("hips", g * .075 * gal * m, sin(phase * .5) * .012, sin(phase) * .02 * (1. - gal) * m); p("chest", -g * .10 * gal * m); p("neck1", -g * .12 * gal * m - .18 * gal + sin(t * .9) * .02 - s.vy * .012 - .98 * z, -s.turn * .18 + sin(t * .31) * .16 * z); p("neck2", -g * .06 * m - .10 * gal - .62 * z, -s.turn * .22); p("head", g * .08 * m + .10 * gal + sin(t * .7) * .03 + z * (.25 + .07 * sin(t * 2.7)), -s.turn * .1); p("jaw", maxf(sin(t * .37) - .97, 0.) * 5. + z * .10 * maxf(sin(t * 5.4), 0.))
	for i in 3: p("tail%d" % i, -(.45 * r) * (1. if i == 0 else .35) + sin(t * 2.2 - i * .9 + phase * .5) * (.05 + .06 * r), 0, sin(t * 1.4 - i * .8) * .16)
	root_y((g * .10 * gal + absf(sin(phase)) * .035 * (1. - gal)) * m); flush(d, 20.)

var fold := {}
func _make_fold() -> void:
	var X := [Vector3(.32, .46, .74), Vector3(.02, -.46, -.84), Vector3(-.12, .40, .90), Vector3(-.15, .12, .98)]; var Z := Vector3(.08, -.60, .80)
	for side in [["l", -1.], ["r", 1.]]:
		var par := Basis()
		for i in 4:
			var ax: Vector3 = X[i].normalized(); var az := (Z - ax * Z.dot(ax)).normalized(); var ay := az.cross(ax); var bs := Basis(ax, ay, az)
			if side[1] < 0: var mr := Basis.from_scale(Vector3(-1, 1, 1)); bs = mr * bs * mr
			fold["w%d%s" % [i, side[0]]] = (par.inverse() * bs).get_rotation_quaternion(); par = bs

func griffin(d: float, s: Dictionary) -> void:
	var t := Time.get_ticks_msec() * .001; spd = lerpf(spd, s.speed, 1. - exp(-d * 5.)); var r := clampf(spd / 16.8, 0., 1.2); air = move_toward(air, 0. if s.ground else 1., d * 2.2); var e := smoothstep(0., 1., air)
	# flap effort follows climb rate; it eases into a soar when gliding level or diving
	var eff := clampf(.42 + s.vy * .085 + (1. - r) * .55 + .28 * smoothstep(-.3, .6, sin(t * .43)), .05, 1.25); act.eff = lerpf(act.get("eff", .5), eff, 1. - exp(-d * 1.8)); var E: float = act.eff; flap += d * lerpf(3.4, 7.2, clampf(E, 0, 1)); phase += d * spd * 1.02
	var u := sin(flap); var gl := 1. - clampf(E * 1.3, 0, 1)
	for x in [["l", -1.], ["r", 1.]]:
		var k: float = x[1]; var f := [0., 0., 0., 0.]; for i in 4: f[i] = sin(flap - i * .62) * [.52, .34, .30, .26][i] * E + [.10, .06, -.05, .10][i] * gl + sin(t * 1.9 + i * .7 + k) * .015
		var up := maxf(cos(flap), 0.) * E; var bank: float = s.turn * .16 * k
		p("w0" + x[0], lerpf(0., -.10 + .12 * u * E, e), lerpf(-1.02, -.06 - .10 * up, e) * k, lerpf(.62, f[0] + bank, e) * k)
		p("w1" + x[0], 0, lerpf(1.05, .10 + .22 * up, e) * k, lerpf(-.25, f[1] - .16 * up, e) * k); p("w2" + x[0], 0, lerpf(-1.75, -.10 - .42 * up, e) * k, lerpf(.05, f[2] - .20 * up, e) * k); p("w3" + x[0], 0, lerpf(-.35, -.04 - .20 * up, e) * k, lerpf(0., f[3] + .12 * gl, e) * k)
	if e < 1.: # folded wings, solved from where each bone should point: pleated flat along the flanks like a resting bird
		if fold.is_empty(): _make_fold()
		for n in fold: tgt[b[n]] = (fold[n] as Quaternion).slerp(tgt[b[n]], e)
		for x in [["l", -1.], ["r", 1.]]: tgt[b["w0" + x[0]]] = (tgt[b["w0" + x[0]]] as Quaternion) * Quaternion(Vector3(0, 0, 1), (sin(t * 1.5) * .018 + sin(phase * 2.) * .03 * minf(spd / 4., 1.)) * x[1] * (1. - e))
	var ph := phase; var m := minf(spd / 4., 1.) * (1. - e)
	for q_ in [["f", "l", 0.], ["f", "r", PI], ["h", "l", PI], ["h", "r", 0.]]:
		var a: float = ph + q_[2]; var li := maxf(cos(a), 0.); var n: String = q_[1]
		if q_[0] == "f": p("f1" + n, lerpf(sin(a) * .5 * m, -.55 + .05 * u, e)); p("f2" + n, lerpf(-li * .9 * m, -.85, e)); p("f3" + n, lerpf(-li * .4 * m, -.5, e))
		else: p("h1" + n, lerpf(sin(a) * .5 * m, -.95 + .05 * u, e)); p("h2" + n, lerpf(-li * .7 * m, .25, e)); p("h3" + n, lerpf(li * .3 * m, -.55, e))
	p("hips", lerpf(0, .04 * u * E, e)); p("chest", lerpf(sin(ph) * .02 * m, -.05 * u * E, e)); p("neck1", lerpf(.05, -.55 + .06 * u * E, e), -s.turn * .16); p("neck2", lerpf(.0, -.35, e), -s.turn * .2); p("head", lerpf(sin(t * .8) * .06, .72, e), lerpf(sin(t * .5) * .3, -s.turn * .15, e)); p("jaw", maxf(sin(t * .31) - .96, 0.) * -7.)
	for i in 3: p("tail%d" % i, lerpf(-.35 if i == 0 else .25, -.05 + s.vy * .012, e) + sin(t * 2. - i * .9) * .05, sin(t * 1.3 - i * .9) * .12 + s.turn * .10 * e, 0)
	root_y(lerpf(0., -u * .20 * E, e)); flush(d, 22.)

# ---- the second island. a = how much attention it is paying you (0..1), look = yaw from its chest to you
func warden(d: float, s: Dictionary) -> void:
	var t := Time.get_ticks_msec() * .001 + seed_t; spd = lerpf(spd, s.speed, 1. - exp(-d * 5.)); var r := clampf(spd / 1.9, 0., 1.6); phase += d * spd * 1.02; var br := sin(t * 1.25); var at: float = s.a; var sn := sin(phase); var cs := cos(phase)
	p("root", -.05 * r, sn * .10 * r, cs * .05 * r); p("spine", -.05 - .04 * r + br * .012 + .06 * at, -sn * .10 * r); p("chest", -.05 + br * .022 - .05 * at, -sn * .14 * r + s.look * .25 * at, -cs * .03 * r); p("neck", .05 - .10 * at, s.look * .3); p("head", .10 + .05 * br * at - .05 * r, s.look * .35 + sin(t * .37) * .22 * (1. - at)); p("jaw", -.05 - .28 * at * maxf(sin(t * 1.9), 0.) - .03 * br)
	for x in [["l", -1., 1.], ["r", 1., -1.]]:
		var sw: float = sn * x[2]; var lift: float = maxf(cs * x[2], 0.); p("leg_" + x[0], sw * .46 * r + lift * .30 * r + .03, 0, .05 * x[1] * (1. + at)); p("shin_" + x[0], -lift * .55 * r - .02); p("foot_" + x[0], -sw * .22 * r + lift * .50 * r)
	p("arm_l", -sn * .42 * r + br * .02 + .10 * at, 0, -.10 - .22 * at); p("fore_l", .22 + .20 * r + .55 * at); p("hand_l", .1, 0, .15)
	var ar := sn * .10 * r + .10 + .16 * at; p("arm_r", ar, 0, .06 + .10 * at); p("fore_r", .30 + .1 * at); p("hand_r", -ar - .30 - .1 * at + .05 * r * cs, 0, -.06 - .10 * at)
	for i in 3: p("tail%d" % i, -.10 + sin(t * 1.1 - i) * .06, sin(t * (.9 + .5 * r) - i * .8) * (.16 + .10 * at), 0)
	p("cloth", clampf(sn * .25, -.05, .3) * r + .03 * sin(t * 1.7)); root_y((absf(cs) * .07 - .05) * r - .03 * at); flush(d, 9.)

func seeker(d: float, s: Dictionary) -> void: # the horse's gait on shorter legs, and two feelers that sweep until they have you
	var t := Time.get_ticks_msec() * .001 + seed_t; var at: float = s.a
	for x in [["l", -1., 0.], ["r", 1., 2.1]]:
		p("fe0" + x[0], .22 * sin(t * .9 + x[2]) - .45 * at, s.look * .3 * at, x[1] * (-.12 + .16 * sin(t * .7 + x[2]))); p("fe1" + x[0], .30 * sin(t * 1.3 + x[2] + .8) - .15 * at, s.look * .4 * at + .25 * sin(t * .8 + x[2]) * (1. - at)); p("fe2" + x[0], .35 * sin(t * 1.9 + x[2] + 1.6) + .25 * at + .06 * at * sin(t * 17.), .2 * sin(t * 1.1 + x[2]))
	horse(d, {speed = s.speed, vy = 0., turn = -s.look * .8 * at, graze = (.22 + .16 * sin(t * .5)) * (1. - at) + .10 * at})
	p("jaw", -.12 - .30 * at * (.6 + .4 * sin(t * 7.)) - .10 * maxf(sin(t * 5.), 0.) * clampf(spd * .3, 0., 1.)); flush(d, 10.)

func cinder(d: float, s: Dictionary) -> void: # up = how far out of the lake (0..1); beat = where he is in one hammer stroke (0..1), 0 = at rest
	var t := Time.get_ticks_msec() * .001; var br := sin(t * 1.1); var u: float = s.up; var w: float = s.beat; var lift := smoothstep(0., .5, w) * (1. - smoothstep(.60, .68, w)); var hit := smoothstep(.60, .68, w) * (1. - smoothstep(.80, 1., w)); var look: float = s.look * (1. - .5 * maxf(lift, hit))
	p("root", .10 * lift - .20 * hit + .015 * br, .10 * lift); p("chest", .02 * br + .12 * lift - .34 * hit, look * .45 + .22 * lift - .20 * hit); p("neck", -.03 * br, look * .25); p("head", -.12 - .05 * br + .18 * hit, look * .30 + .10 * sin(t * .31)); p("jaw", -.06 - .06 * br - .42 * maxf(lift, hit) - .35 * (1. - u))
	for i in 2: p("cr%d" % i, .10 * sin(t * 3.3 - i) + .12, 0, .13 * sin(t * 2.6 - i * 1.2))
	p("arm_l", .16 + .06 * br - .35 * hit, 0, -.16 - .04 * br - .18 * lift); p("fore_l", .62 + .06 * sin(t * .9) + .25 * lift); p("hand_l", .2 * sin(t * .7))
	p("arm_r", .10 + .05 * br + 1.75 * lift + .55 * hit, 0, .20 + .10 * lift); p("fore_r", .30 + .55 * lift - .10 * hit); p("hand_r", .12 - .25 * lift - .55 * hit)
	root_y(-34. * (1. - u) + .5 * br * u); flush(d, 9.)

var loose := []
func regent(d: float, s: Dictionary) -> void: # a = 0: a cloud of plates turning about the light. a = 1: somebody
	var t := Time.get_ticks_msec() * .001
	if loose.is_empty():
		var r := RandomNumberGenerator.new(); r.seed = 12
		for i in sk.get_bone_count(): loose.append([r.randf() * TAU, r.randf_range(4.5, 9.5), r.randf_range(5., 25.), r.randf_range(.10, .22) * (1. if i % 3 else -1.), Vector3(r.randf() - .5, r.randf() - .5, r.randf() - .5).normalized(), sk.get_bone_rest(i).origin])
	for i in range(1, sk.get_bone_count()):
		var l: Array = loose[i]; var k := smoothstep(0., 1., clampf(s.a * 1.7 - .7 * float(i) / sk.get_bone_count(), 0., 1.)); k = k * k * (3. - 2. * k); var an: float = l[0] + t * l[3]; var out := Vector3(cos(an) * l[1], l[2] + sin(t * .4 + l[0]) * 1.2, sin(an) * l[1])
		var home: Vector3 = l[5]; var n := sk.get_bone_name(i); var rot := Quaternion.IDENTITY; var br := sin(t * .9) * .06
		if n in ["chest", "sh_l", "sh_r", "head", "crown", "wa_l", "wa_r", "wb_l", "wb_r"]: home.y += br * (1.6 if n in ["head", "crown"] else 1.)
		if n == "head": rot = Quaternion.from_euler(Vector3(-.16 + .05 * sin(t * .5), s.look * .8, 0))
		elif n == "crown": rot = Quaternion(Vector3.UP, t * .35)
		elif n.begins_with("w"): rot = Quaternion(Vector3.RIGHT, .05 * sin(t * .8 + i))
		var mid := home.lerp(out, .5) + Vector3(-sin(an), 0, cos(an)) * 3.; var p0 := out.lerp(mid, k); var p1 := mid.lerp(home, k); sk.set_bone_pose_position(i, p0.lerp(p1, k)); sk.set_bone_pose_rotation(i, Quaternion(l[4], t * .35 + l[0]).slerp(rot, k))

func slag(d: float, s: Dictionary) -> void: # it does not walk: it leans, and the fire under it follows
	var t := Time.get_ticks_msec() * .001 + seed_t; spd = lerpf(spd, s.speed, 1. - exp(-d * 3.)); var r := clampf(spd / 1.6, 0., 1.5); var at: float = s.a; var br := sin(t * 1.5)
	p("root", -.16 * r + .03 * br, 0, .03 * sin(t * .8)); p("chest", -.06 * r + .05 * br + .08 * at, s.look * .35 * at + .05 * sin(t * .6)); p("head", .14 * r - .04 * br, s.look * .5 + sin(t * .43) * .25 * (1. - at))
	for i in 3: p("wisp%d" % i, .26 * r + sin(t * 3.1 - i * 1.1) * .10, 0, sin(t * 2.6 - i * 1.3) * .13)
	for i in 2: p("cr%d" % i, .25 * r + sin(t * 6.1 - i) * .14, 0, sin(t * 4.7 - i * 1.2) * .16)
	for x in [["l", -1., 0.], ["r", 1., 1.7]]: p("arm_" + x[0], .10 * sin(t * 1.1 + x[2]) - .15 * r + .35 * at, 0, x[1] * (.10 + .05 * br + .38 * at)); p("fore_" + x[0], .30 + .12 * sin(t * 1.3 + x[2]) + .45 * at, 0, 0); p("hand_" + x[0], .15 * sin(t * 1.7 + x[2]), 0, 0)
	root_y(.10 + .09 * br); flush(d, 10.)
