class_name Stable extends Node3D
## Eleven mounts to earn (models mt_NAME_PART: tools/mounts.py, trophies.py). H still calls what runs and G what flies; which of them comes is chosen in the wardrobe (O, then Mounts). Kept in user://stable.cfg.
## Stiff parts, moved here. The horse and the griffin go on working underneath, unseen: their stride and wingbeat are what these keep time to, so everything that listens for hooves and wings still hears them.
const ALL := { # name, build, what calls it (horse: runs, griffin: flies), what is said of it, how one comes by it: as in Wear.ALL, or ["lord", number in Fray.OLD]
	stag = ["Birch Stag", "four", "horse", "the bells are how the wood knows where it has got to", ["lamps", 10]],
	strider = ["Clockwork Strider", "two", "horse", "wound once, a hundred years ago, by someone thorough", ["gifts", 6]],
	kilncat = ["Kiln Cat", "four", "horse", "broken twice, and better for it", ["lord", 11]],
	ram = ["Winter Ram", "four", "horse", "does not believe in walls", ["marks", 8]],
	roothound = ["Root Hound", "four", "horse", "he has forgiven you", ["deep", "rootcellar"]],
	drake = ["The Tyrant's Drake", "sky", "griffin", "it was never asked, before", ["lord", 6]],
	moth = ["Lantern Moth", "sky", "griffin", "will go anywhere, if there is a light there", ["lamps", 20]],
	heron = ["Paper Heron", "sky", "griffin", "please do not fold it", ["letters", 15]],
	ray = ["Cloud Ray", "sky", "griffin", "slate above, dawn below; you will mostly see the slate", ["wonders", 20]],
	whirler = ["The Night Whirler", "sky", "griffin", "borrowed from the city. The city is aware", ["skills", 90]],
	evening = ["The Long Evening", "sky", "griffin", "it was never the dark. It was only late", ["lords", 4]]}
## where each part turns, in metres from the ground between the feet; then the saddle, and about which axis a part spins
const AT := {
	evening = {body = [0, 1.215, 0], neck = [0, 1.22, 0.78], head = [0, 1.88, 1.042], tail_a = [0, 0.935, -0.812], tail_b = [-0.129, 0.885, -2.1], wing_r_a = [-0.359, 1.215, 0.412], wing_r_b = [-1.74, 1.215, 0.412], wing_r_c = [-3.17, 1.215, 0.412], leg_fr = [-0.298, 0.827, 0.506], leg_br = [-0.283, 0.827, -0.716], wing_l_a = [0.359, 1.215, 0.412], wing_l_b = [1.74, 1.215, 0.412], wing_l_c = [3.17, 1.215, 0.412], leg_fl = [0.298, 0.827, 0.506], leg_bl = [0.283, 0.827, -0.716]},
	stag = {body = [0, 1.125, 0], leg_fr_a = [-0.272, 1.153, 0.645], leg_fr_b = [-0.294, 0.625, 0.585], leg_fl_a = [0.272, 1.153, 0.645], leg_fl_b = [0.294, 0.625, 0.585], leg_br_a = [-0.272, 1.153, -0.672], leg_br_b = [-0.294, 0.556, -0.807], leg_bl_a = [0.272, 1.153, -0.672], leg_bl_b = [0.294, 0.556, -0.807], neck = [0, 1.314, 0.69], head = [0, 2.05, 1.07], tail_a = [0, 1.257, -0.91], tail_b = [0, 1.194, -1.21]},
	strider = {body = [0, 1.105, 0], spin_a = [0, 1.055, 0.239], leg_r_a = [-0.387, 1.108, -0.373], leg_r_b = [-0.457, 0.579, -0.545], leg_l_a = [0.387, 1.108, -0.373], leg_l_b = [0.457, 0.579, -0.545], neck = [0, 1.274, 0.529], head = [0, 2.087, 0.857], tail_a = [0, 1.208, -0.85], tail_b = [0, 1.381, -1.297]},
	kilncat = {body = [0, 1.085, 0], leg_fr_a = [-0.316, 1.115, 0.777], leg_fr_b = [-0.338, 0.625, 0.717], leg_fl_a = [0.316, 1.115, 0.777], leg_fl_b = [0.338, 0.625, 0.717], leg_br_a = [-0.316, 1.115, -0.839], leg_br_b = [-0.338, 0.556, -0.974], leg_bl_a = [0.316, 1.115, -0.839], leg_bl_b = [0.338, 0.556, -0.974], neck = [0, 1.248, 0.896], head = [0, 1.448, 1.239], tail_a = [0, 1.149, -1.152], tail_b = [0.224, 0.801, -1.778]},
	ram = {body = [0, 1.165, 0], leg_fr_a = [-0.328, 1.002, 0.633], leg_fr_b = [-0.35, 0.625, 0.573], leg_fl_a = [0.328, 1.002, 0.633], leg_fl_b = [0.35, 0.625, 0.573], leg_br_a = [-0.328, 1.002, -0.661], leg_br_b = [-0.35, 0.556, -0.796], leg_bl_a = [0.328, 1.002, -0.661], leg_bl_b = [0.35, 0.556, -0.796], neck = [0, 1.286, 0.759], head = [0, 1.499, 1.064], tail_a = [0, 1.117, -1.001], tail_b = [0, 1.005, -1.183]},
	roothound = {body = [0, 1.095, 0], leg_fr_a = [-0.316, 1.115, 0.777], leg_fr_b = [-0.338, 0.625, 0.717], leg_fl_a = [0.316, 1.115, 0.777], leg_fl_b = [0.338, 0.625, 0.717], leg_br_a = [-0.316, 1.115, -0.839], leg_br_b = [-0.338, 0.556, -0.974], leg_bl_a = [0.316, 1.115, -0.839], leg_bl_b = [0.338, 0.556, -0.974], neck = [0, 1.248, 0.896], head = [0, 1.448, 1.239], tail_a = [0, 1.149, -1.152], tail_b = [0, 1.576, -1.577]},
	drake = {body = [0, 1.215, 0], leg_r = [-0.35, 1.041, -0.599], leg_l = [0.35, 1.041, -0.599], neck = [0, 1.284, 0.85], head = [0, 1.951, 1.436], tail_a = [0, 1.004, -1.139], tail_b = [0.097, 0.776, -2.196], wing_r_a = [-0.351, 1.22, 0.672], wing_r_b = [-1.74, 1.22, 0.267], wing_r_c = [-3.17, 1.22, 1.132], wing_l_a = [0.351, 1.22, 0.672], wing_l_b = [1.74, 1.22, 0.267], wing_l_c = [3.17, 1.22, 1.132]},
	moth = {body = [0, 1.195, 0], leg_fr = [-0.327, 0.939, 0.627], leg_br = [-0.327, 0.939, -0.699], leg_fl = [0.327, 0.939, 0.627], leg_bl = [0.327, 0.939, -0.699], tail_a = [0, 1.127, -0.858], tail_b = [0, 1.052, -1.66], neck = [0, 1.179, 0.868], head = [0, 1.341, 1.125], wing_r_a = [-0.303, 1.21, 0.42], wing_r_b = [-1.826, 1.21, 0.42], wing_r_c = [-3.408, 1.21, 0.42], wing_l_a = [0.303, 1.21, 0.42], wing_l_b = [1.826, 1.21, 0.42], wing_l_c = [3.408, 1.21, 0.42]},
	heron = {body = [0, 1.185, 0], leg_r = [-0.35, 1.041, -0.599], leg_l = [0.35, 1.041, -0.599], neck = [0, 1.24, 0.753], head = [0, 2.71, 1.339], tail_a = [0, 1.211, -0.959], tail_b = [0, 1.317, -1.663], wing_r_a = [-0.354, 1.24, 0.609], wing_r_b = [-1.837, 1.24, 0.779], wing_r_c = [-3.421, 1.24, 0.989], wing_l_a = [0.354, 1.24, 0.609], wing_l_b = [1.837, 1.24, 0.779], wing_l_c = [3.421, 1.24, 0.989]},
	ray = {body = [0, 1.195, 0], head = [0, 1.047, 1.19], tail_a = [0, 0.993, -1.379], tail_b = [0, 0.907, -3.171], wing_r_a = [-0.582, 1.025, 0], wing_r_b = [-2.101, 1.025, 0], wing_r_c = [-3.522, 1.025, 0], wing_l_a = [0.582, 1.025, 0], wing_l_b = [2.101, 1.025, 0], wing_l_c = [3.522, 1.025, 0]},
	whirler = {body = [0, 1.205, 0], spin_a = [1.889, 1.027, 0.096], spin_b = [-1.889, 1.027, 0.096], spin_c = [0, 1.191, -1.807]}}
const SEAT := {stag = [0, 1.53, -0.065], strider = [0, 1.51, -0.075], kilncat = [0, 1.49, -0.061], ram = [0, 1.57, -0.065], roothound = [0, 1.5, -0.082], drake = [0, 1.62, -0.144], moth = [0, 1.6, -0.032], heron = [0, 1.59, -0.058], ray = [0, 1.6, -0.324], whirler = [0, 1.61, -0.13], evening = [0, 1.62, -0.238]}
const SPIN := {strider = {spin_a = Vector3.RIGHT}, whirler = {spin_a = Vector3.UP, spin_b = Vector3.DOWN, spin_c = Vector3.BACK}}
const HANGS := {leg_fl_b = "leg_fl_a", leg_fr_b = "leg_fr_a", leg_bl_b = "leg_bl_a", leg_br_b = "leg_br_a", leg_l_b = "leg_l_a", leg_r_b = "leg_r_a", wing_l_b = "wing_l_a", wing_l_c = "wing_l_b", wing_r_b = "wing_r_a", wing_r_c = "wing_r_b", head = "neck", tail_b = "tail_a"}
static var own := {}
static var on := {horse = "", griffin = ""}
var main
var id := ""
var part := {}
var J := {}
var up := {} # what each part hangs from
var order := []
var t := 5.
var w := 0.
var fold := 0.
var glow := OmniLight3D.new()

func setup(m) -> void:
	main = m; rotation.y = PI; var c := ConfigFile.new(); if not Letters.quiet and c.load("user://stable.cfg") == OK: own = c.get_value("s", "own", {}); on = c.get_value("s", "on", on)
	glow.omni_range = 9.; glow.light_color = Color(1., .74, .42); glow.light_energy = 0.; glow.position = Vector3(0, 1.6, 1.6); add_child(glow)
func save_() -> void:
	if Letters.quiet: return
	var c := ConfigFile.new(); c.set_value("s", "own", own); c.set_value("s", "on", on); c.save("user://stable.cfg")
static func has(n: String) -> bool: return AT.has(n) and ResourceLoader.exists("res://models/mt_%s_body.glb" % n)
static func due(n: String) -> bool:
	var how: Array = ALL[n][4]; return Fray.lit.has(Fray.old(how[1])) if how[0] == "lord" else Wear.deeps.has(how[1]) if how[0] == "deep" else Wear.count(how[0]) >= how[1]
static func how_(n: String) -> String:
	var how: Array = ALL[n][4]; if how[0] == "lord": return "Light the lamp " + String(Fray.FOOT[how[1]])
	return "To earn it: " + (Wear.SAY[how[0]] % (Wear.DEEP[how[1]] if how[0] == "deep" else how[1])) + ("" if how[0] == "deep" else "  (%d so far)" % Wear.count(how[0]))
func give(n: String) -> void:
	own[n] = true; on[ALL[n][2]] = n; save_(); t = 9.; main.ui.announce(ALL[n][0], "%s.   %s calls it" % [ALL[n][3], "H" if ALL[n][2] == "horse" else "G"], 60); main.ui.look_t = 8.; Fx.sound(main, "discover", -4., .8)
func choose(n: String, call_: String) -> void: on[call_] = n; save_(); if main.pl.mount == call_: call_out(call_)
func update(d: float) -> void:
	t -= d; if t > 0. or not main.ui.visible or Letters.quiet: return
	t = 3.; for n in ALL: if not own.has(n) and has(n) and due(n): give(n); return

## the player calls: is it one of these that comes?
func call_out(m: String) -> bool:
	var n: String = on.get(m, "") if m != "" else ""; if n != "" and not has(n): n = ""
	if n == id: visible = id != ""; return id != ""
	for k in part: part[k].queue_free()
	part = {}; id = n; visible = n != ""; glow.light_energy = 0.; if n == "": return false
	J = AT[n]; up = {}; order = J.keys(); order.sort_custom(func(a, b): return _deep(a) < _deep(b))
	for k: String in order:
		var q := Foe.model(main.world, "mt_%s_%s" % [n, k], Vector3(.6, .6, .6)); var mi := MeshInstance3D.new(); mi.mesh = q[0]; mi.visibility_range_end = 260.; add_child(mi); part[k] = mi
		if q[1]: var de := MeshInstance3D.new(); de.mesh = q[1]; de.visibility_range_end = 45.; de.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.add_child(de)
	return true
static func _deep(k: String) -> int:
	var n := 0
	while k != "body": k = HANGS.get(k, "body"); n += 1
	return n

## b: the hidden horse or griffin, moved already; s: what the player is doing
func pose(d: float, b: Rig, s: Dictionary) -> void:
	w += d; var B := {}; for k in J: B[k] = Basis()
	var X := Vector3.RIGHT; var Y := Vector3.UP; var Z := Vector3.BACK; var lift := 0.; var turn: float = s.turn; var K: String = ALL[id][1]; var leg: float = J.leg_fl_a[1] if J.has("leg_fl_a") else J.leg_l_a[1] if J.has("leg_l_a") else 1.
	if K != "sky":
		var r := clampf(b.spd / 10.8, 0., 1.2); var gal := smoothstep(.5, .85, r); var m := minf(r * 2.2, 1.); var ph := b.phase; var g := sin(ph + .6); var idle := 1. - m; var up_ := clampf(s.vy * .06, -.5, .6) if not s.ground else 0.
		if K == "four":
			for q in [["fl", 0.], ["fr", lerpf(PI, .7, gal)], ["bl", lerpf(PI, 2.7, gal)], ["br", lerpf(0., 3.3, gal)]]:
				var fo: bool = q[0][0] == "f"; var a: float = ph + q[1]; var li := maxf(cos(a), 0.); var A := lerpf(.40, .76, gal) * m
				B["leg_%s_a" % q[0]] = Basis(X, -sin(a) * A + (-.5 if fo else .5) * up_); B["leg_%s_b" % q[0]] = Basis(X, li * (1.15 if fo else -.0) * m + (li * .85 * m if not fo else 0.) + absf(up_) * .8)
			lift = (g * .10 * gal + absf(sin(ph)) * .03 * (1. - gal)) * m; B.body = Basis(X, -g * .085 * gal * m - up_ * .4) * Basis(Z, sin(ph) * .018 * (1. - gal) * m)
		else: # on two legs
			lift = (absf(cos(ph)) * .10 - .04) * m; B.body = Basis(X, .10 * r - up_ * .3) * Basis(Z, sin(ph) * .035 * m)
			for q in [["l", 0.], ["r", PI]]: var a: float = ph + q[1]; var li := maxf(cos(a), 0.); B["leg_%s_a" % q[0]] = Basis(X, -sin(a) * lerpf(.5, .85, gal) * m - li * .25 * m); B["leg_%s_b" % q[0]] = Basis(X, li * 1.1 * m)
		B.neck = Basis(Y, turn * .22 + sin(w * .31) * .16 * idle) * Basis(X, g * .10 * gal * m + .12 * gal + sin(w * .9) * .025)
		if K == "two": B.neck = B.neck * Basis(X, sin(ph * 2.) * .10 * m)
		B.head = Basis(Y, turn * .16 + sin(w * .47) * .22 * idle) * Basis(X, -g * .08 * m - .08 * gal + sin(w * .7) * .04)
		B.tail_a = Basis(X, .35 * r + sin(w * 2.2 + ph * .5) * .06) * Basis(Y, sin(w * 1.4) * .16 - turn * .2); B.tail_b = Basis(X, .10 * r + sin(w * 2.2 - .9 + ph * .5) * .10) * Basis(Y, sin(w * 1.4 - .8) * .22 - turn * .25)
	else:
		var e := smoothstep(0., 1., b.air); var E: float = b.act.get("eff", .5); var u := sin(b.flap); var gl := 1. - clampf(E * 1.3, 0., 1.); var r := clampf(b.spd / 16.8, 0., 1.2); var stands: bool = J.has("leg_l") or J.has("leg_fl")
		if not stands: e = maxf(e, .55) # what has no legs never quite lands
		for q in [["l", 1.], ["r", -1.]]:
			var k: float = q[1]; var f := []; for i in 3: f.append(sin(b.flap - i * .62) * [.50, .36, .32][i] * E + [.10, .05, -.04][i] * gl + sin(w * 1.9 + i * .7 + k) * .015)
			var up1 := maxf(cos(b.flap), 0.) * E; if not J.has("wing_l_a"): break
			B["wing_%s_a" % q[0]] = Basis(Y, lerpf(1.12, .05 + .08 * up1, e) * k) * Basis(Z, (lerpf(.62, f[0], e) - turn * .16 * k) * k) * Basis(X, lerpf(0., -.12 * u * E, e))
			B["wing_%s_b" % q[0]] = Basis(Y, lerpf(-1.9, -.06 - .20 * up1, e) * k) * Basis(Z, lerpf(-.10, f[1] - .16 * up1, e) * k)
			B["wing_%s_c" % q[0]] = Basis(Y, lerpf(2.1, .10 + .34 * up1, e) * k) * Basis(Z, lerpf(.05, f[2] - .16 * up1, e) * k)
		lift = -u * .20 * E * e + (0. if stands else (.45 + .10 * sin(w * 1.3)) * (1. - b.air)); B.body = Basis(X, -.05 * u * E * e)
		var ph := b.phase; var m := minf(b.spd / 4., 1.) * (1. - e)
		for q in [["leg_fl", 0.], ["leg_fr", PI], ["leg_bl", PI], ["leg_br", 0.], ["leg_l", 0.], ["leg_r", PI]]: if J.has(q[0]): B[q[0]] = Basis(X, lerpf(-sin(ph + q[1]) * .5 * m, 1.05 + .05 * u, e))
		B.neck = Basis(Y, turn * .18 + sin(w * .4) * .14 * (1. - e)) * Basis(X, lerpf(.02 * sin(w), .20 - .07 * u * E, e)); B.head = Basis(Y, turn * .18 + sin(w * .5) * .22 * (1. - e)) * Basis(X, lerpf(sin(w * .8) * .06, -.16 + .05 * u * E, e))
		B.tail_a = Basis(X, lerpf(.06, .05 - s.vy * .012, e) + sin(w * 2.) * .05) * Basis(Y, sin(w * 1.3) * .10 - turn * .14 * e); B.tail_b = Basis(X, sin(w * 2. - .9) * .09 - s.vy * .010 * e) * Basis(Y, sin(w * 1.3 - .9) * .16 - turn * .2 * e)
		if id == "whirler": B.body = Basis(X, .16 * r + .02 * sin(w * 1.7)) * Basis(Z, .02 * sin(w * 1.1)); lift = .06 * sin(w * 1.9) + (.35 * (1. - b.air))
	var T := {}
	for k: String in order:
		if k.begins_with("spin") and SPIN.has(id): B[k] = Basis(SPIN[id].get(k, Y), fposmod(w * (24. if id == "whirler" else 2.2 + b.spd * .6), TAU))
		var p: Array = J[k]; var h: String = HANGS.get(k, "body"); while h != "body" and not J.has(h): h = HANGS.get(h, "body")
		T[k] = Transform3D(B[k], Vector3(p[0], p[1] + (lift if k == "body" else 0.), p[2])) if k == "body" else (T[h] as Transform3D) * Transform3D(B[k], Vector3(p[0] - J[h][0], p[1] - J[h][1], p[2] - J[h][2]))
		if k.begins_with("leg_") and k.ends_with("_a") or k in ["leg_l", "leg_r", "leg_fl", "leg_fr", "leg_bl", "leg_br"]: var o: Vector3 = T[k].origin; T[k] = Transform3D(B[k], o)
		part[k].transform = T[k]
	glow.light_energy = 1.6 * main.world.night if id in ["moth", "whirler", "kilncat", "roothound", "evening"] else 0.
	var se: Vector3 = Vector3(SEAT[id][0], SEAT[id][1], SEAT[id][2]) - Vector3(J.body[0], J.body[1], J.body[2]); var q := transform * (T.body as Transform3D); var hero: Rig = main.pl.hero; hero.position = q * se - Vector3(0, .94, 0); hero.rotation = Vector3((B.body as Basis).get_euler().x * -.6, 0, 0)
