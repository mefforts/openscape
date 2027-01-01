class_name Keeper extends Node3D
## The last of the lamplighters. He walks the roads of the wide world by night, fifteen metres tall, still on his rounds: nobody told him it was over. He leaves you alone until you strike him.
## Stiff parts held together by light, like all the Unlit (models: tools/foes.py). Fray owns him; to the hero's blade he is a Foe like any other.
const SH := Vector3(3.596, 10.122, 0.) # left shoulder; the right one mirrored
const EL := Vector3(4.164, 7.428, 0.)
const GRIP := Vector3(-4.164, 4.225, 1.542) # where the right hand holds the staff
const MOVES := { # seconds of warning, seconds the blow takes, seconds he then stands leaning on his staff, harm
	slam = [1.45, .30, 2.3, 34.], sweep = [1.35, .95, 2.4, 26.], embers = [1.0, .9, 2.0, 18.], snuff = [2.5, .3, 3.2, 42.]}
const PACE := 3.4
var D := {name = "The Last Lamplighter", r = 2.9, h = 15.5, coins = 250, xp = 900.}
var kind := "keeper"
var state := "rounds" # rounds, hunt, wind, blow, rest, peace
var full := 1700.
var hp := 1700.
var seen := 0.
var white := 0.
var at := Vector3.ZERO # where he is with his face; unused by him, fray asks foes for it
var fray
var w: World
var true_ := Vector2.ZERO # his true position
var yy := 0.
var yaw := 0.
var way := PackedVector2Array() # the road he walks tonight
var high := PackedFloat32Array() # the height of that road, for its bridges
var deck := -1e9
var s := 0.
var t := 0.
var mv := ""
var last := ""
var hit := false
var part := {}
var far: MeshInstance3D
var hand := GRIP # where the right hand is now, and how he holds the staff: every pose is a goal these two hurry towards
var lhand := Vector3(4.164, 3.6, 1.0)
var pole := Quaternion.IDENTITY
var lean := 0.
var twist := 0.
var sink := 0.
var glow: OmniLight3D
var told := false
var aim := 0.
var embers := [] # [node, from, to, seconds so far, seconds in all, warning ring]
var ph := 0.
var gone := false
static var freed := false # somebody has told him

func setup(f, road: PackedVector2Array, hs_: PackedFloat32Array, start: float) -> void:
	fray = f; w = f.w; way = road; high = hs_; s = start
	for n in ["coat", "body", "head", "halo", "arm_l", "arm_r", "fore_l", "fore_r", "staff"]:
		var mi := MeshInstance3D.new(); var m := Foe.model(w, "fo_lamplighter_" + n, Vector3(1.5, 4, 1.5)); mi.mesh = m[0]; mi.visibility_range_end = 520.; add_child(mi); part[n] = mi
		if m[1]: var de := MeshInstance3D.new(); de.mesh = m[1]; de.visibility_range_end = 60.; de.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.add_child(de)
	far = MeshInstance3D.new(); far.mesh = Foe.model(w, "fo_lamplighter_all", Vector3(4, 15, 4))[2]; far.visibility_range_begin = 520.; add_child(far)
	glow = OmniLight3D.new(); glow.light_color = Color(1., .62, .30); glow.omni_range = 34.; glow.light_energy = 5.; glow.position = Vector3(0, 11.2, 0); part.staff.add_child(glow); _along(0.)
func _along(d: float) -> void: # his rounds: up the road and back
	var n := way.size(); var u := s / 24.; var span := float(n - 1); s += d; u = fposmod(s / 24., span * 2.); if u > span: u = span * 2. - u
	var i := mini(int(u), n - 2); var p := way[i].lerp(way[i + 1], u - i); var v := p - true_; if v.length() > .001 and v.length() < 50.: yaw = lerp_angle(yaw, atan2(v.x, v.y), minf(d * .25, 1.))
	true_ = p; deck = lerpf(high[i], high[i + 1], u - i)
func middle() -> Vector3: return global_position + Vector3.UP * 2.2
func strike(harm: float, _push: Vector3, _force: float) -> void:
	if state == "peace" or freed: return
	hp -= harm; white = 1.; seen = 20.
	if state == "rounds": state = "hunt"; t = -1.2; Fx.sound(fray, "wake", 0., .6); Fx.sound(fray, "giant", -4., .8); fray.main.ui.announce("The Last Lamplighter", "he thinks you have come to put it out", 66); fray.main.ui.look_t = 6.
	if hp <= 0.: _peace()

func update(d: float, p: Vector3) -> void:
	t += d; white = maxf(white - d * 7., 0.); seen = maxf(seen - d, 0.); ph += d; var me := global_position; var to := p - me; var dist := Vector2(to.x, to.z).length(); var dir := Vector3(to.x, 0, to.z).normalized(); var up_: bool = fray.down <= 0.
	var g_hand := GRIP; var g_l := Vector3(4.3, 4.2, 1.2 + .6 * sin(ph * 2.)); var g_pole := Quaternion.IDENTITY; var g_lean := .06; var g_twist := 0.; var g_sink := 0.; var quick := 3.; var fw := Vector3(sin(yaw), 0, cos(yaw))
	match state:
		"rounds":
			_along(PACE * d); g_pole = Quaternion(Vector3.RIGHT, .10 * sin(ph * 2.)); g_hand += Vector3(0, .35 * sin(ph * 2.), .8 * cos(ph * 2.))
			if dist < 95. and not told and up_: told = true; fray.main.ui.announce("The Last Lamplighter" if Play.game and not freed else "The Lamplighter", "still on his rounds; nobody told him it was over" if Play.game and not freed else "on his rounds, because he likes them", 62); fray.main.ui.look_t = 6.; Fx.sound(fray, "giant", -8., .7)
		"hunt":
			yaw = lerp_angle(yaw, atan2(dir.x, dir.z), 1. - exp(-d * 1.8)); if dist > 8.5: true_ += Vector2(dir.x, dir.z) * minf(3.8 + dist * .05, 9.) * d
			g_lean = .12; if not up_ or dist > 170.: state = "rounds"; hp = full; told = false; _back()
			elif t > 1.1 * (.55 if hp < full * .3 else 1.) and dist < 30.: _pick(dist)
		"wind":
			var M: Array = MOVES[mv]; var u := clampf(t / M[0], 0., 1.); quick = 5.
			if u < .72: yaw = lerp_angle(yaw, atan2(dir.x, dir.z), 1. - exp(-d * 2.6)); aim = yaw
			match mv:
				"slam": g_hand = Vector3(-3.2, 9.5, -.5); g_pole = Quaternion(Vector3.RIGHT, -.55); g_lean = -.16; g_l = Vector3(3.4, 8.8, 2.)
				"sweep": g_hand = Vector3(-4.6, 3.2, 1.); g_pole = Quaternion(Vector3.UP, -1.9) * Quaternion(Vector3.RIGHT, 1.62); g_twist = -.7; g_lean = .16; g_l = Vector3(2.4, 5.2, 3.6)
				"embers": g_l = Vector3(3.4, 13.5, 1.6); g_lean = -.10; g_hand += Vector3(0, 1., 0)
				"snuff": g_hand = Vector3(-2.2, 7.6, 2.8); g_l = Vector3(2.2, 7.6, 2.8); g_lean = .28 + .02 * sin(ph * 60.); g_sink = 1.2; glow.light_energy = 5. * (1. - u); if dist < 26. and up_: fray.pl.push += -dir * d * 26. * u
			if t >= M[0]: state = "blow"; t = 0.; hit = false; _blow(me, fw)
		"blow":
			var M: Array = MOVES[mv]; var u := clampf(t / M[1], 0., 1.); quick = 16.; var low := p.y < me.y + 1.9
			match mv:
				"slam":
					g_hand = Vector3(-1.2, 3.0, 4.6); g_pole = Quaternion(Vector3.RIGHT, 1.68); g_lean = .42; g_l = Vector3(1.2, 4., 5.); var side := absf(to.dot(Vector3(fw.z, 0, -fw.x))); var on_ := to.dot(fw)
					if u > .7 and not hit: hit = true; _crash(me + fw * 12.); if on_ > -1. and on_ < 19. and side < 2.7 and absf(to.y) < 4.: fray.hurt(MOVES.slam[3], Vector3(fw.z, 0, -fw.x) * signf(to.dot(Vector3(fw.z, 0, -fw.x))) * 9., null)
				"sweep":
					var a := lerpf(-1.9, 2.3, u); g_hand = Vector3(-1.5, 2.2, 4.2); g_pole = Quaternion(Vector3.UP, a) * Quaternion(Vector3.RIGHT, 1.62); pole = g_pole; g_twist = lerpf(-.6, .8, u); g_lean = .22; var off := wrapf(atan2(to.x, to.z) - yaw, -PI, PI)
					if not hit and off < a + .1 and off > a - .55 and dist < 17.5 and dist > 2. and low: hit = true; fray.hurt(MOVES.sweep[3], (Vector3(dir.z, 0, -dir.x) + dir) * 6., null)
				"embers": g_l = Vector3(2., 9., 6.); g_lean = .2
				"snuff": g_hand = Vector3(-7., 10., 0.); g_l = Vector3(7., 10., 0.); g_lean = -.22
			if t >= M[1]: state = "rest"; t = 0.
		"rest": # leaning on it, out of breath: now is the time
			var q := smoothstep(0., .5, t) * (1. - smoothstep(MOVES[mv][2] - .5, MOVES[mv][2], t)); g_lean = lerpf(.12, .40, q); g_sink = 1.3 * q; g_hand = GRIP + Vector3(1.6, .8, 1.6) * q; g_l = Vector3(1.4, 6., 3.4).lerp(g_l, 1. - q); glow.light_energy = move_toward(glow.light_energy, 5., d * 4.); if t > MOVES[mv][2]: state = "hunt"; t = 0.
		"peace":
			g_lean = .5; g_sink = 3.4; g_hand = Vector3(-2.4, 3.6, 4.4); g_l = Vector3(1.6, 4.2, 4.6); g_pole = Quaternion(Vector3.RIGHT, .12); quick = 1.4; glow.light_energy = move_toward(glow.light_energy, 14., d * 2.); glow.omni_range = 60.; _ending()
	_embers(d, p); true_ += Vector2.ZERO; var tx := true_.x - w.land.org.x; var tz := true_.y - w.land.org.y; var gy := w.height(tx, tz); if state == "rounds": gy = maxf(gy, deck)
	yy = gy if yy == 0. or absf(gy - yy) > 30. else lerpf(yy, gy, 1. - exp(-d * 3.)); position = Vector3(tx, yy, tz); rotation.y = yaw
	var k := 1. - exp(-d * quick); hand = hand.lerp(g_hand, k); lhand = lhand.lerp(g_l, k); pole = pole.slerp(g_pole, k); lean = lerpf(lean, g_lean, k); twist = lerpf(twist, g_twist, k); sink = lerpf(sink, g_sink, k); _pose(p)
func _back() -> void: # to the nearest point of his road
	var b := 1e9; for i in way.size(): var l := way[i].distance_to(true_); if l < b: b = l; s = i * 24.
func _pick(dist: float) -> void:
	var L := ["slam", "sweep", "slam", "sweep", "embers"] if hp > full * .6 else ["slam", "sweep", "embers", "snuff", "embers"]; if dist > 17.: L = ["embers"]
	L = L.filter(func(q): return q != last or L.size() == 1); mv = L[randi() % L.size()]; last = mv; state = "wind"; t = 0.; Fx.sound(fray, "low", -2., {slam = .8, sweep = 1., embers = 1.4, snuff = .55}[mv]); var n := MOVES[mv][0] as float
	if mv == "snuff": _warn(global_position, 13., n)
func _warn(q: Vector3, r: float, secs: float) -> MeshInstance3D: # a ring on the ground: do not be in it
	var m := MeshInstance3D.new(); var to := TorusMesh.new(); to.outer_radius = 1.; to.inner_radius = 1. - minf(.35 / r, .2); to.rings = 48; to.ring_segments = 4; m.mesh = to; var mt := StandardMaterial3D.new(); mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; mt.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; mt.albedo_color = Color(3., 1.1, .3, .0); m.material_override = mt; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	fray.add_child(m); m.global_position = q + Vector3.UP * .25; m.scale = Vector3(r, r * .4, r); var tw := m.create_tween(); tw.tween_property(mt, "albedo_color:a", .9, secs * .8); tw.tween_interval(secs * .2); tw.tween_callback(m.queue_free); return m
func _crash(q: Vector3) -> void:
	q.y = w.height(q.x, q.z); Fx.ring(fray, q + Vector3.UP * .2, Color(3., 1.6, .6, .9), 7., .5); Fx.burst(fray, q, {n = 60, col = Color(.55, .49, .40, .5), size = 2.4, speed = 9., spread = 80., grav = Vector3(0, .3, 0), life = 1.3, grow = 1.7}); Fx.burst(fray, q + Vector3.UP, {n = 60, col = Color(4., 1.8, .5), size = .14, speed = 11., spread = 80., life = .9, glow = true}); Fx.sound(fray, "stomp", 0., .7); Fx.flash(fray, q + Vector3.UP * 2., Color(1., .6, .3), 9., 22., .4); fray.pl.shake = maxf(fray.pl.shake, 1.3)
func _blow(me: Vector3, fw: Vector3) -> void:
	var p: Vector3 = fray.pl.global_position
	match mv:
		"slam", "sweep": Fx.sound(fray, "swing", -1., .45)
		"embers":
			Fx.sound(fray, "whoosh", -2., .6)
			for i in 5 if hp > full * .6 else 9:
				var q: Vector3 = p + (fray.pl.velocity * 1.0 if i == 0 else Vector3(randf_range(-9., 9.), 0, randf_range(-9., 9.))); q.y = w.height(q.x, q.z); var n := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = Vector3(.5, .7, .5); var mt := StandardMaterial3D.new(); mt.albedo_color = Color(.2, .1, .05); mt.emission_enabled = true; mt.emission = Color(1., .5, .15); mt.emission_energy_multiplier = 5.; b.material = mt; n.mesh = b; fray.add_child(n); var secs := 1.35 + i * .13
				embers.append([n, me + Vector3.UP * 12. - fw * 1.8, q, 0., secs]); _warn(q, 3.1, secs)
		"snuff":
			var d := Vector2(p.x - me.x, p.z - me.z).length(); Fx.ring(fray, me + Vector3.UP * .5, Color(4., 2., .7, 1.), 15., .45); Fx.ring(fray, me + Vector3.UP * 2.5, Color(4., 2., .7, .8), 13., .5); Fx.flash(fray, me + Vector3.UP * 5., Color(1., .6, .3), 22., 50., .7); Fx.burst(fray, me + Vector3.UP, {n = 160, col = Color(4., 1.8, .5), size = .2, speed = 22., spread = 90., life = .9, glow = true}); Fx.sound(fray, "relit", 0., .6); fray.pl.shake = 1.8; glow.light_energy = 14.
			if d < 13.: fray.hurt(MOVES.snuff[3], (p - me).normalized() * 14., null)
func _embers(d: float, p: Vector3) -> void:
	for e in embers.duplicate():
		e[3] += d; var u: float = e[3] / e[4]; e[0].global_position = (e[1] as Vector3).lerp(e[2], u) + Vector3.UP * sin(u * PI) * 7.; e[0].rotate_y(d * 5.)
		if u >= 1.:
			Fx.burst(fray, e[2] + Vector3.UP * .4, {n = 34, col = Color(4., 1.6, .4), size = .16, speed = 7., spread = 75., life = .7, glow = true}); Fx.ring(fray, e[2] + Vector3.UP * .2, Color(3., 1.3, .4, .8), 3.2, .35); Fx.sound(fray, "fire", -10., 1.6, e[2]); Fx.flash(fray, e[2] + Vector3.UP, Color(1., .5, .2), 5., 10., .3)
			if p.distance_to(e[2]) < 3.1: fray.hurt(MOVES.embers[3], (p - e[2]).normalized() * 5., null)
			e[0].queue_free(); embers.erase(e)

func _limb(sh: Vector3, el: Vector3, hd: Vector3, to: Vector3, out: Vector3) -> Array: # two stiff pieces from the shoulder to where the hand should be: [upper, elbow, lower]
	var a := el - sh; var b := hd - el; var l1 := a.length(); var l2 := b.length(); var v := to - sh; var D_ := clampf(v.length(), absf(l1 - l2) + .05, l1 + l2 - .02); v = v.normalized(); var ax := v.cross(out).normalized(); var al := acos(clampf((l1 * l1 + D_ * D_ - l2 * l2) / (2. * l1 * D_), -1., 1.)); var u := v.rotated(ax, al); var e := sh + u * l1; var f := (sh + v * D_ - e).normalized()
	return [Basis(Quaternion(a.normalized(), u)), e, Basis(Quaternion(b.normalized(), f)), e + f * l2]
func _pose(p: Vector3) -> void:
	var hov := Vector3(0, .22 * sin(ph * 1.1) - sink, 0); var B := Basis(Vector3.UP, twist) * Basis(Vector3.RIGHT, lean) * Basis(Vector3.BACK, .03 * sin(ph * 2.)); var hip := Vector3(0, 7.19, 0) + hov; var look := clampf(wrapf(atan2(p.x - global_position.x, p.z - global_position.z) - yaw - twist, -PI, PI), -.9, .9) * (1. if state != "rounds" or freed else 0.); var dip := clampf(.5 - Vector2(p.x - global_position.x, p.z - global_position.z).length() * .02, 0., .45) if state != "rounds" else .12
	part.body.transform = Transform3D(B, hip); part.coat.transform = Transform3D(Basis(Vector3.UP, twist * .4 + .06 * sin(ph * 1.4)) * Basis(Vector3.RIGHT, lean * .35), hip)
	part.head.transform = Transform3D(B * Basis(Vector3.UP, look) * Basis(Vector3.RIGHT, dip), hip + B * Vector3(0, 3.933, .399)); part.halo.transform = Transform3D(B * Basis(Vector3.BACK, ph * (-.14 if state == "rounds" else -.6)), hip + B * Vector3(0, 4.70, -1.863))
	var o := Vector3(0, 7.19, 0); var sr := hip + B * (Vector3(-SH.x, SH.y, 0) - o); var sl := hip + B * (SH - o)
	var R := _limb(sr, sr + Vector3(-.568, -2.694, 0.), sr + GRIP - Vector3(-SH.x, SH.y, 0), hand + hov * .5, Vector3(-1., -.2, -1.)); var L := _limb(sl, sl + Vector3(.568, -2.694, 0.), sl + Vector3(.568, -5.9, 1.1), lhand + hov * .5, Vector3(1., -.2, -1.))
	part.arm_r.transform = Transform3D(R[0], sr); part.fore_r.transform = Transform3D(R[2], R[1]); part.arm_l.transform = Transform3D(L[0], sl); part.fore_l.transform = Transform3D(L[2], L[1]); part.staff.transform = Transform3D(Basis(pole), R[3])

# ---- somebody tells him
var line := 0
const SAID := [["\"Is it over?\"", "he has stopped"], ["\"Oh.\"", "\"Nobody said.\""], ["He Puts Down His Pole", "two hundred and fourteen lamps, and he was carrying all of them"]]
func _peace() -> void:
	hp = 0.; state = "peace"; t = 0.; line = 0; for e in embers: e[0].queue_free()
	embers.clear(); Fx.sound(fray, "giant", -2., .5)
func _ending() -> void:
	if line < 3 and t > 1.2 + line * 3.6: fray.main.ui.announce(SAID[line][0], SAID[line][1], 58); fray.main.ui.look_t = 8.; Fx.sound(fray, "chime", -6., .6 + .15 * line); line += 1
	if t > 11.5 and not gone:
		gone = true; freed = true; fray.save_(); if Pets.me and not Letters.quiet: fray.get_tree().create_timer(14.).timeout.connect(func(): Pets.me.give("wick"))
		Fx.sound(fray, "relit", 2., .8); Trade.coin += int(D.coins); Skills.gain("blade", D.xp); fray.hp = 100.; var q := global_position; Fx.flash(fray, q + Vector3.UP * 8., Color(1., .75, .4), 26., 90., 3.)
		var up_ := Fx.burst(fray, q + Vector3.UP * 6., {n = 214, col = Color(4., 2.3, .9), col2 = Color(3., 1.6, .6), size = .42, speed = 1.6, spread = 70., grav = Vector3(0, .55, 0), life = 13., glow = true, box = Vector3(3.4, 5.5, 3.4), grow = .5, expl = .5}); up_.visibility_aabb = AABB(Vector3(-60, -20, -60), Vector3(120, 140, 120))
		for n in part: var m: MeshInstance3D = part[n]; var tw := m.create_tween(); tw.tween_interval(randf() * 1.2); tw.tween_property(m, "transparency", 1., 1.6)
		fray.main.ui.announce("The Lamplighter's Light", "he left it to you: Daybreak gathers twice as fast", 60); fray.main.ui.look_t = 9.
	if t > 16.: fray.keeper = null; queue_free()
