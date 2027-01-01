class_name Pets extends Node3D
## Small companions. Train a skill long enough and one day something follows you home; the masters under the ground and the lords in the west have something small to leave behind too.
## Stiff parts moved here, like the Unlit (models: tools/pets.py). One walks with you at a time; O, then Companions, to choose. Kept in user://pets.cfg.
const ALL := { # name, build, the skill it comes from ("" for the rest), what is said
	twig = ["Twig", "two", "wood", "you missed one, and it has decided not to mind"],
	geode = ["Geode", "hop", "ore", "opens up once it knows you"],
	bucketfish = ["Bucketfish", "two", "fish", "it caught itself, and it is very proud"],
	saddlemouse = ["Saddlemouse", "four", "ride", "looking for a smaller rider"],
	boot = ["Old Boot", "hop", "wander", "it has been further than you have"],
	goatlet = ["Goatlet", "four", "climb", "up is where it keeps everything"],
	puffin = ["Puffin", "two", "swim", "certified to eleven metres"],
	kite = ["Kite", "air", "sky", "somebody let go of it once"],
	parcel = ["Parcel", "two", "post", "return to sender; there is no sender"],
	foxlamp = ["Foxlamp", "four", "friend", "so you can find each other in the dark"],
	spyowl = ["Spyowl", "air", "find", "it saw you first"],
	door = ["Small Door", "two", "dream", "ajar"],
	candle = ["Candle Knight", "two", "blade", "sworn to you, for about four more hours"],
	forkling = ["Forkling", "air", "mend", "one very small, very certain note"],
	foremanling = ["Foremanling", "two", "", "wind him up and he inspects things"],
	diggerpup = ["Diggerpup", "four", "", "the flowerpot was his idea"],
	firstling = ["Firstling", "two", "", "came out slightly wrong, and glad of it"],
	wick = ["Wick", "two", "", "the apprentice, at last"],
	tyrantling = ["Tyrantling", "two", "", "bow, please"],
	emberling = ["Emberling", "hop", "", "hiccups; stand back"],
	drift = ["Snowdrift", "two", "", "somebody lives in its hat"],
	sandcat = ["Sand Kitten", "four", "", "casts a very small noon"],
	fawn = ["Lantern Fawn", "four", "", "she sent it to see you home"],
	chorister = ["Chorister", "two", "", "knows one song, all of it"],
	minute = ["The Minute", "air", "", "sorry, it has to dash"],
	sprout = ["Sprout", "four", "", "waters itself, and then you"],
	bell = ["Handbell", "air", "", "it rang. Nobody is as surprised as it is"]}
const FROM := {foremanling = "Beat the Foreman, with a little luck", diggerpup = "Beat Old Digger, with a little luck", firstling = "Beat the First One Fired, with a little luck", chorister = "Beat the Cantor, with a little luck", minute = "Beat the Keeper of Hours, with a little luck", sprout = "Beat the Head Gardener, with a little luck", wick = "Tell the Last Lamplighter it is over", tyrantling = "Light the lamp at the Unmade Throne", emberling = "Light the lamp before the Hall of the Everkiln", drift = "Light the lamp in Frostmarch", sandcat = "Light the lamp in Suncradle", fawn = "Light the lamp in Wraithwood", bell = "Light the lamp on the Windmother Plateau"}
const LORDS := {6: "tyrantling", 11: "emberling", 12: "drift", 13: "sandcat", 14: "fawn", 15: "bell"} # by the lamp, Fray.OLD
const DEEP := {lampworks = "foremanling", rootcellar = "diggerpup", kiln = "firstling", icehall = "chorister", sundial = "minute", glasshouse = "sprout"}
## where each part turns, in metres from the ground between the feet; for those that fly, from their middle (Astra's NOTES.md)
const AT := {
	drift = {body = [0, 0.157, 0], head = [0, 0.25, 0], leg_r = [-0.074, 0.128, 0], arm_r = [-0.132, 0.216, 0], leg_l = [0.074, 0.128, 0], arm_l = [0.132, 0.216, 0]},
	sandcat = {body = [0, 0.179, -0.02], leg_fr = [-0.081, 0.145, 0.117], leg_br = [-0.081, 0.145, -0.131], leg_fl = [0.081, 0.145, 0.117], leg_bl = [0.081, 0.145, -0.131], tail = [0, 0.224, -0.202], head = [0, 0.278, 0.127]},
	fawn = {body = [0, 0.276, -0.02], leg_fr = [-0.069, 0.242, 0.124], leg_br = [-0.069, 0.242, -0.143], leg_fl = [0.069, 0.242, 0.124], leg_bl = [0.069, 0.242, -0.143], tail = [0, 0.321, -0.214], head = [0, 0.406, 0.149]},
	chorister = {body = [0, 0.143, 0], head = [0, 0.264, 0.004], leg_r = [-0.064, 0.102, 0], arm_r = [-0.127, 0.212, 0], leg_l = [0.064, 0.102, 0], arm_l = [0.127, 0.212, 0]},
	minute = {body = [0, 0, 0], arm_r = [-0.128, 0.034, 0], arm_l = [0.128, 0.034, 0]},
	sprout = {body = [0, 0.202, 0], head = [0, 0.321, 0.003], tail = [0, 0.236, -0.137], leg_br = [-0.092, 0.123, -0.096], leg_fr = [-0.092, 0.123, 0.096], leg_bl = [0.092, 0.123, -0.096], leg_fl = [0.092, 0.123, 0.096]},
	bell = {body = [0, 0, 0], arm_r = [-0.101, 0.022, 0], arm_l = [0.101, 0.022, 0]},
	twig = {leg_r = [-0.0658, 0.1488, 0], leg_l = [0.0658, 0.1488, 0], body = [0, 0.1397, 0], head = [0, 0.1974, 0], arm_r = [-0.1144, 0.1589, 0], arm_l = [0.1144, 0.1589, 0]},
	geode = {body = [0, 0, 0], head = [0, 0.1579, -0.1338], tail = [0, 0.0864, -0.13]},
	bucketfish = {leg_r = [-0.0758, 0.1453, 0], leg_l = [0.0758, 0.1453, 0], body = [0, 0.1325, 0], head = [0, 0.3301, 0], arm_r = [-0.1357, 0.392, 0], arm_l = [0.1357, 0.392, 0]},
	saddlemouse = {leg_fr = [-0.0831, 0.1488, 0.1355], leg_fl = [0.0831, 0.1488, 0.1355], leg_br = [-0.0831, 0.1488, -0.1396], leg_bl = [0.0831, 0.1488, -0.1396], body = [0, 0.1848, -0.0349], head = [0, 0.2125, 0.1139], tail = [0, 0.1653, -0.2443]},
	boot = {body = [0, 0, 0], head = [0, 0.2976, 0.0085], tail = [0, 0.3259, -0.0989]},
	goatlet = {leg_fr = [-0.0834, 0.1689, 0.1232], leg_fl = [0.0834, 0.1689, 0.1232], leg_br = [-0.0834, 0.1689, -0.1341], leg_bl = [0.0834, 0.1689, -0.1341], body = [0, 0.2255, 0], head = [0, 0.2692, 0.1252], tail = [0, 0.2533, -0.1907]},
	puffin = {leg_r = [-0.0731, 0.1222, 0], leg_l = [0.0731, 0.1222, 0], body = [0, 0.1322, 0], head = [0, 0.3176, 0], arm_r = [-0.1292, 0.3066, 0], arm_l = [0.1292, 0.3066, 0]},
	kite = {body = [0, 0, 0], wing_r = [-0.086, -0.0235, 0.0348], wing_l = [0.086, -0.0235, 0.0348], tail = [0, 0.0739, -0.1202]},
	parcel = {leg_r = [-0.0698, 0.1144, 0], leg_l = [0.0698, 0.1144, 0], body = [0, 0.1134, 0], head = [0, 0.1943, 0], arm_r = [-0.165, 0.2136, 0], arm_l = [0.165, 0.2136, 0]},
	foxlamp = {leg_fr = [-0.0828, 0.2016, 0.1227], leg_fl = [0.0828, 0.2016, 0.1227], leg_br = [-0.0828, 0.2016, -0.1387], leg_bl = [0.0828, 0.2016, -0.1387], body = [0, 0.2475, -0.015], head = [0, 0.2914, 0.1377], tail = [0, 0.2385, -0.2036]},
	spyowl = {body = [0, 0, 0], wing_r = [-0.1843, 0.0373, 0], wing_l = [0.1843, 0.0373, 0], tail = [0, -0.1229, -0.1048]},
	door = {leg_r = [-0.0769, 0.1328, 0], leg_l = [0.0769, 0.1328, 0], body = [0, 0.1148, 0], head = [-0.1438, 0.3394, 0.0679], arm_r = [-0.1567, 0.2576, 0], arm_l = [0.1567, 0.2576, 0]},
	candle = {leg_r = [-0.0568, 0.1146, 0], leg_l = [0.0568, 0.1146, 0], body = [0, 0.1006, 0], head = [0, 0.2371, 0], arm_r = [-0.1106, 0.2172, 0], arm_l = [0.1096, 0.2162, 0]},
	forkling = {body = [0, 0, 0], wing_r = [-0.065, -0.049, -0.019], wing_l = [0.065, -0.049, -0.019], tail = [0, -0.125, 0]},
	foremanling = {leg_r = [-0.091, 0.178, 0], leg_l = [0.091, 0.178, 0], body = [0, 0.167, 0], head = [0, 0.365, 0], arm_r = [-0.149, 0.31, 0], arm_l = [0.149, 0.31, 0], tail = [0, 0.263, -0.109]},
	diggerpup = {leg_fr = [-0.0794, 0.1549, 0.1181], leg_fl = [0.0794, 0.1549, 0.1181], leg_br = [-0.0794, 0.1549, -0.1384], leg_bl = [0.0794, 0.1549, -0.1384], body = [0, 0.2023, -0.0077], head = [0, 0.2391, 0.1191], tail = [0, 0.2217, -0.1994]},
	firstling = {leg_r = [-0.0934, 0.1738, 0], leg_l = [0.0934, 0.1738, 0], body = [0, 0.1537, 0], head = [0, 0.3597, 0], arm_r = [-0.1497, 0.2873, 0], arm_l = [0.1497, 0.2873, 0]},
	wick = {leg_r = [-0.0681, 0.1686, 0], leg_l = [0.0681, 0.1686, 0], body = [0, 0.1665, 0], head = [0, 0.3718, 0], arm_r = [-0.1382, 0.3361, 0], arm_l = [0.1414, 0.3445, 0]},
	tyrantling = {leg_r = [-0.0864, 0.1266, 0], leg_l = [0.0864, 0.1266, 0], body = [0, 0.1266, 0], head = [0, 0.2807, 0], arm_r = [-0.1148, 0.2395, -0.0687], arm_l = [0.1148, 0.2395, -0.0687]},
	emberling = {body = [0, 0, 0], head = [0, 0.26, 0], tail = [0, 0.2978, 0]}}
const LUCK := 7000. # so much learned, on average, before one turns up
static var own := {}
static var with := ""
static var me: Pets
var main
var part := {}
var J := {}
var at := Vector3.ZERO
var vel := Vector3.ZERO
var yaw := 0.
var ph := 0.
var go := 0.
var up_ := 0. # above the ground
var vy := 0.
var idle := 0.
var trick := 0.
var side := 1.
var spin := false
var gy := 0.
var glow: OmniLight3D
var made := ""
var t := 2.

func setup(m) -> void:
	main = m; me = self; top_level = true; var c := ConfigFile.new(); if not Letters.quiet and c.load("user://pets.cfg") == OK: own = c.get_value("p", "own", {}); with = c.get_value("p", "with", "")
	glow = OmniLight3D.new(); glow.omni_range = 4.; glow.light_color = Color(1., .78, .46); glow.light_energy = 0.; glow.position = Vector3(0, .8, 0); add_child(glow)
func save_() -> void:
	if Letters.quiet: return
	var c := ConfigFile.new(); c.set_value("p", "own", own); c.set_value("p", "with", with); c.save("user://pets.cfg")
static func has(id: String) -> bool: return ResourceLoader.exists("res://models/pt_%s_body.glb" % id) and AT.has(id)
static func luck(skill: String, n: float) -> void: # called for everything that is learned
	if me == null or Letters.quiet or randf() > 1. - exp(-n / LUCK): return
	for id in ALL: if ALL[id][2] == skill and not own.has(id) and has(id): me.give(id)
func give(id: String) -> void:
	if own.has(id) or not has(id): return
	own[id] = true; with = id; save_(); main.ui.announce(ALL[id][0] + " is coming with you", ALL[id][3] + ("   O, then Companions" if own.size() == 1 else ""), 56); main.ui.look_t = 8.; Fx.sound(main, "discover", -4., 1.35)
func dress() -> void:
	for n in part: part[n].queue_free()
	part = {}; made = with; visible = false; if with == "" or not has(with): return
	J = AT[with]
	for n: String in J:
		var m := Foe.model(main.world, "pt_%s_%s" % [with, n], Vector3(.15, .15, .15)); var mi := MeshInstance3D.new(); mi.mesh = m[0]; mi.visibility_range_end = 90.; add_child(mi); part[n] = mi
		if m[1]: var de := MeshInstance3D.new(); de.mesh = m[1]; de.visibility_range_end = 22.; de.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.add_child(de)
	scale = Vector3.ONE * 1.35; _beside(true)
func _floor(p: Vector3) -> float: # what it can stand on: the ground, or whatever is built there
	var h: float = main.fray.floor_(p) if main.fray else main.world.height(p.x, p.z); var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 1.6, p + Vector3.DOWN * 5., 1, [main.pl.get_rid()]); var r := get_world_3d().direct_space_state.intersect_ray(q)
	return maxf(r.position.y, h if h < p.y + 1.6 else -1e9) if r.size() else h
func _beside(puff := false) -> void:
	var p: Vector3 = main.pl.global_position; var y: float = main.pl.yaw; at = p + Vector3(cos(y), 0, -sin(y)) * 1.3 * side + Vector3(sin(y), 0, cos(y)) * .8; gy = _floor(Vector3(at.x, p.y, at.z)); at.y = gy; vel = Vector3.ZERO; global_position = at; yaw = y + PI
	if puff: Fx.burst(main, at + Vector3.UP * .4, {n = 14, col = Color(3., 2.2, 1.1), size = .05, speed = 1.2, spread = 180., life = .7, glow = true})
func update(d: float) -> void:
	if made != with: dress()
	if part.is_empty(): return
	var pl: Player = main.pl; var show_: bool = pl.mount == "" and not pl.swim and pl.deck < 0 and not main.tour.on and (not pl.cam_free or has_meta("pose")) and pl.perch.is_empty()
	if show_ != visible: visible = show_; if show_: _beside(true)
	RenderingServer.global_shader_parameter_set("pet_pos", Vector4(at.x, at.y, at.z, 1. if visible and ALL[with][1] != "air" else 0.))
	if not visible: return
	var p := pl.global_position; var to := p - at; to.y = 0.; var l := to.length(); var air: bool = ALL[with][1] == "air"
	if l > 26. or absf(p.y - at.y) > 14.: side = -side; _beside(true); return
	t -= d; if t < 0.: t = randf_range(1.5, 4.5); side = 1. if randf() < .5 else -1.; if randf() < .35 and l < 4. and trick <= 0.: trick = 1.; spin = randf() < .5
	var y := pl.yaw; var spot := p + Vector3(cos(y), 0, -sin(y)) * 1.35 * side + Vector3(sin(y), 0, cos(y)) * .9; var want := spot - at; want.y = 0.; var far_ := want.length(); var run := clampf((far_ - .5) * 2.6, 0., 11.) if far_ > .5 and (l > 2.3 or idle < .4) else 0.
	vel = vel.lerp(want.normalized() * run, 1. - exp(-d * 7.)); at += vel * d; var sp := vel.length(); go = lerpf(go, clampf(sp / 4.5, 0., 1.3), 1. - exp(-d * 9.)); idle = 0. if sp > .4 else idle + d
	gy = lerpf(gy, _floor(Vector3(at.x, maxf(at.y, p.y - 1.), at.z)), 1. - exp(-d * 16.)); var face := atan2(vel.x, vel.z) if sp > .5 else atan2(to.x, to.z); yaw = lerp_angle(yaw, face, 1. - exp(-d * (9. if sp > .5 else 3.)))
	trick = maxf(trick - d * .9, 0.); at.y = gy + (1.25 + .12 * sin(ph * .4) if air else 0.); global_position = at; rotation.y = yaw; glow.light_energy = .9 * main.world.night if with in ["foxlamp", "wick", "candle", "forkling", "emberling", "drift", "fawn"] else 0.
	_pose(d)
func _pose(d: float) -> void:
	var w := Time.get_ticks_msec() * .001; ph += d * (4. + 13. * go) if go > .04 or ALL[with][1] == "air" else 0.; var a := sin(ph); var c := cos(ph); var B := {}; var O := {}; for n in J: B[n] = Basis(); O[n] = Vector3(J[n][0], J[n][1], J[n][2])
	var hop := sin(clampf(1. - trick, 0., 1.) * PI) if trick > 0. else 0.; var look := .25 * sin(w * .7) + .15 * sin(w * 1.9); var breathe := .5 + .5 * sin(w * 2.3); var y := 0.; var H: float = O.head.y if O.has("head") else .5
	match ALL[with][1]:
		"four":
			y = absf(c) * .10 * H * go + hop * .5 * H; B.body = Basis(Vector3.RIGHT, .10 * a * go - .25 * hop)
			for n in ["leg_fl", "leg_fr", "leg_bl", "leg_br"]: var q := ph + (0. if (n[4] == "f") == (n[5] == "l") else PI); B[n] = Basis(Vector3.RIGHT, sin(q) * .75 * minf(go * 1.6, 1.) - .7 * hop * (1. if n[4] == "f" else -1.)); O[n].y += maxf(cos(q), 0.) * .10 * H * go
			B.head = Basis(Vector3.UP, look * (1. - minf(go, 1.))) * Basis(Vector3.RIGHT, .06 * breathe + .10 * a * go) * Basis(Vector3.BACK, .22 * sin(w * .43) * (1. - minf(go, 1.))); B.tail = Basis(Vector3.UP, sin(w * 7.) * (.35 + .2 * hop)) * Basis(Vector3.RIGHT, .12 * sin(w * 2.1))
		"two":
			y = absf(c) * .07 * H * go + hop * .55 * H; var roll := .13 * a * minf(go * 1.5, 1.); B.body = Basis(Vector3.BACK, roll) * Basis(Vector3.RIGHT, .16 * go) * Basis(Vector3.UP, TAU * smoothstep(0., 1., 1. - trick) if trick > 0. and spin else 0.); var hip: Vector3 = O.body
			for n in ["head", "arm_l", "arm_r", "tail"]: if O.has(n): O[n] = hip + B.body * (O[n] - hip)
			if O.has("head"): B.head = B.body * Basis(Vector3.UP, look * (1. - minf(go, 1.))) * Basis(Vector3.RIGHT, .05 * breathe - .08 * go) * Basis(Vector3.BACK, .16 * sin(w * .51))
			for n in ["arm_l", "arm_r"]: if O.has(n): var s := 1. if n == "arm_l" else -1.; B[n] = B.body * Basis(Vector3.BACK, s * (.12 + .06 * breathe + 1.9 * hop)) * Basis(Vector3.RIGHT, -a * .7 * go * s)
			for n in ["leg_l", "leg_r"]: if O.has(n): var s := 1. if n == "leg_l" else -1.; B[n] = Basis(Vector3.RIGHT, a * .85 * minf(go * 1.5, 1.) * s); O[n].y += maxf(c * s, 0.) * .09 * H * go
			if O.has("tail"): B.tail = B.body * Basis(Vector3.BACK, w * 1.05 + ph * .3)
		"air":
			var f := sin(ph * .8 + w * 2.); y = .05 * f + hop * .4; B.body = Basis(Vector3.BACK, .10 * sin(w * 1.1)) * Basis(Vector3.RIGHT, .28 * go)
			for n in ["wing_l", "wing_r"]: if O.has(n): var s := 1. if n == "wing_l" else -1.; O[n] = B.body * O[n]; B[n] = B.body * Basis(Vector3.BACK, s * (.10 + .55 * f))
			if O.has("tail"): O.tail = B.body * O.tail; B.tail = B.body * Basis(Vector3.RIGHT, .18 * sin(w * 2.7) - .2 * go) * Basis(Vector3.UP, .25 * sin(w * 2.1))
			if O.has("head"): O.head = B.body * O.head; B.head = B.body * Basis(Vector3.UP, look)
			for n in ["arm_l", "arm_r"]: if O.has(n): var s := 1. if n == "arm_l" else -1.; O[n] = B.body * O[n]; B[n] = B.body * Basis(Vector3.BACK, s * (.25 * sin(w * 8.) + 1.3 * hop))
		"hop":
			var u := fposmod(ph / TAU * 1.2, 1.); var up1 := sin(clampf((u - .25) / .75, 0., 1.) * PI) * minf(go * 1.6, 1.); y = (up1 * .55 + hop * .8) * .5; var sq := 1. + .16 * up1 - .20 * (1. - smoothstep(0., .25, u)) * minf(go * 1.6, 1.) + .025 * sin(w * 2.3); B.body = Basis.from_scale(Vector3(1. / sqrt(sq), sq, 1. / sqrt(sq))); O.head.y *= sq
			B.head = Basis(Vector3.UP, look) * Basis(Vector3.RIGHT, -.5 * hop - .22 * up1 - .10 * maxf(sin(w * .8), 0.)); if O.has("tail"): O.tail.y *= sq
			if with == "emberling": B.tail = Basis(Vector3.UP, w * .9) * Basis.from_scale(Vector3.ONE * (.8 + .25 * sin(w * 1.7) + .5 * hop)); O.tail.y += .04 * maxf(sin(w * 1.7), 0.)
			elif with == "geode": B.head = Basis(Vector3.RIGHT, -.10 - .30 * maxf(sin(w * .8), 0.) - .6 * hop - .15 * up1); B.tail = Basis()
			else: B.tail = Basis(Vector3.RIGHT, .12 * sin(w * 1.3))
	for n in part: part[n].transform = Transform3D(B[n], O[n] + Vector3(0, y, 0))
