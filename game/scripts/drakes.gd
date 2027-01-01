class_name Drakes extends Node3D
## Two dragons of light over the Five Fingers of Blossom Vale (models sk_dragon_*: tools/dragons.py). They have nowhere to be. They wind round one another along a slow path about the pillars, close into a ring now and then, throw a pearl to each other, and come to look at whoever is standing there.
const HOME := Vector3(132015.6, 118., 462.5) # the middle of the pillars, true metres
const FAR := 15000.
const N := 54
var main; var w: World
var sh: Shader
var D := [] # each: {m, mi, near, far, hp, hu (behind the head, a metre apart), head, dir, sp, uq}
var pearl: MeshInstance3D; var glow: OmniLight3D
var clock := 40.
var c := Vector3(430, 260, 0); var v := Vector3(0, 0, 9.) # what they wind about, and where that is going
var phi := 0.
var visit := 140. # until they come over
var up_n := Vector3.UP
var awake := false
var hum := 0.
var show_ := [] # for photographs
var film := -1. # how far through its shot of them the tour is, or less than nought
func cue() -> void: # from the top: a few seconds of winding, then the ring
	awake = false; clock = 66.; c = Vector3(430, 260, 0); v = Vector3(0, 0, 9.); phi = 0.; visit = 400.; up_n = Vector3.UP
func _shot(pl: Player) -> void: # from under them, out of the petals, up alongside, and round to look down on the two of them over their own valley
	var u := film * film * (3. - 2. * film); var out := atan2(c.x, c.z); var a := out + lerpf(-1.15, 1.35, u); var r := lerpf(lerpf(150., 112., smoothstep(0., .5, film)), 165., smoothstep(.55, 1., film)); var y := lerpf(lerpf(-75., -14., smoothstep(0., .5, film)), 48., smoothstep(.5, 1., film))
	var p := position + c + Vector3(sin(a) * r, y, cos(a) * r); p.y = maxf(p.y, w.height(p.x, p.z) + 9.); pl.cam.global_position = p; pl.cam.look_at(position + c + Vector3.UP * lerpf(-16., 0., smoothstep(.2, .35, film))); pl.global_position = p + Vector3.DOWN * 400.
func setup(m) -> void: main = m; w = m.world
func _wake() -> void:
	awake = true
	if D.is_empty():
		sh = load("res://shaders/drake.gdshader")
		for n: String in ["sk_dragon_a", "sk_dragon_b"]:
			var e := w.load_asset(n); var mt := ShaderMaterial.new(); mt.shader = sh; var r := []
			for q: Mesh in [e.mesh, e.det, e.far]:
				var mi := MeshInstance3D.new(); mi.mesh = q; mi.material_override = mt; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(mi); r.append(mi)
			D.append({mt = mt, mi = r, hp = PackedVector3Array(), hu = PackedVector3Array(), head = Vector3.ZERO, dir = Vector3.BACK})
		pearl = MeshInstance3D.new(); var pe := w.load_asset("sk_dragon_pearl"); w.skin_mesh(pe.mesh); pearl.mesh = pe.mesh; pearl.scale = Vector3.ONE * 2.2; pearl.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(pearl)
		glow = OmniLight3D.new(); glow.omni_range = 90.; glow.light_color = Color(1., .86, .66); glow.light_energy = 6.; glow.shadow_enabled = false; pearl.add_child(glow)
	for q in D: q.hp.clear(); q.hu.clear()
	for k in 300: _fly(.06, Vector3.INF)
func _fly(d: float, who: Vector3) -> void: # who: the one watching, from the middle of the pillars
	clock += d; var ring := smoothstep(.45, .8, sin(clock * TAU / 95.)); visit -= d
	var a := clock * .021; var goal := Vector3(cos(a), 0, sin(a)) * (430. + 90. * sin(clock * .017)) + Vector3.UP * (265. + 60. * sin(clock * .031))
	if who != Vector3.INF and who.length() < 1500.:
		if visit < 0.: goal = who + Vector3.UP * 62.
		if visit < -5. and c.distance_to(who + Vector3.UP * 62.) < 60. or visit < -110.: visit = 170.
	elif visit < 0.: visit = 30.
	var want := (goal - c).normalized(); var flat := Vector3(c.x, 0, c.z)
	if flat.length() < 250. and c.y < 330.: want = (want + flat.normalized() * (1. - flat.length() / 250.) * 3.).normalized() # not through the pillars
	var sp := lerpf(9.5, 2.2, ring if visit > 0. else 0.); var dir := v.normalized(); dir = dir.slerp(want, clampf(d * sp / 90. / maxf(dir.angle_to(want), .02), 0., 1.)) if dir.angle_to(want) < 3.1 else (dir + Vector3(d, 0, d)).normalized(); v = dir * sp; c += v * d
	var side := Vector3.UP.cross(dir).normalized(); up_n = up_n.lerp((dir.cross(side) + side * .25 * sin(clock * .05)).normalized(), 1. - exp(-d * .4)).normalized(); side = up_n.cross(dir).normalized(); var tall := dir.cross(side)
	var r := lerpf(27. + 6. * sin(clock * .083), 46., ring); phi += d * lerpf(.34, .27, ring)
	for k in 2:
		var q: Dictionary = D[k]; var ph := phi + PI * k + .22 * sin(clock * .13 + k); var rr := r * (1. + .14 * sin(clock * .19 + k * 2.)); var h := c + (side * cos(ph) + tall * sin(ph)) * rr + dir * (6. * sin(clock * .11 + k * 3.))
		var hp: PackedVector3Array = q.hp; var hu: PackedVector3Array = q.hu
		if hp.is_empty(): hp.append(h - dir); hu.append(Vector3.UP)
		while hp[0].distance_to(h) >= 1.:
			var t := (h - hp[0]).normalized(); var u := hu[0]; u = (u - t * u.dot(t)).normalized(); var lv := Vector3.UP - t * t.y; u = (u + lv * .012 + (c - h).normalized() * .006).normalized()
			hp.insert(0, hp[0] + t); hu.insert(0, u); if hp.size() > 172: hp.resize(172); hu.resize(172)
		q.dir = q.dir.lerp((h - q.head).normalized(), 1. - exp(-d * 6.)) if q.head != Vector3.ZERO and h != q.head else dir; q.head = h; q.hp = hp; q.hu = hu
func _bend() -> void:
	for q in D:
		var S := PackedVector3Array(); var U := PackedVector3Array(); S.resize(56); U.resize(56); var hp: PackedVector3Array = q.hp; var hu: PackedVector3Array = q.hu; var d0: float = q.head.distance_to(hp[0]); var n := hp.size()
		for k in N + 1:
			var f := k * 3. - d0
			if f <= 0.: S[k] = q.head.lerp(hp[0], k * 3. / maxf(d0, .01)); U[k] = hu[0]
			else: var i := mini(int(f), n - 2); S[k] = hp[i].lerp(hp[i + 1], f - i); U[k] = hu[i].lerp(hu[i + 1], clampf(f - i, 0., 1.))
		q.mt.set_shader_parameter("sp", S); q.mt.set_shader_parameter("uq", U)
		var bx := AABB(S[0], Vector3.ZERO); for k in range(1, N, 4): bx = bx.expand(S[k])
		bx = bx.grow(22.); for mi in q.mi: mi.custom_aabb = bx
func update(d: float) -> void:
	visible = w.land != null and main.env.beyond.is_empty(); if not visible: return
	var pl: Player = main.pl; var p: Vector3 = pl.cam.global_position; position = Vector3(HOME.x - w.land.org.x, HOME.y, HOME.z - w.land.org.y); var l := p.distance_to(position)
	if l > FAR: visible = false; awake = false; return
	if not awake: _wake()
	_fly(minf(d, .1), pl.global_position - position if not pl.cam_free else Vector3.INF); _bend()
	if show_.size(): var sa := deg_to_rad(show_[1]); pl.cam.global_position = position + c + Vector3(sin(sa) * show_[0], show_[2], cos(sa) * show_[0]); pl.cam.look_at(position + c); p = pl.cam.global_position
	if film >= 0.: _shot(pl); p = pl.cam.global_position
	for q in D:
		var near: bool = (q.head + position).distance_to(p) < 1100.; q.mi[0].visible = near; q.mi[1].visible = near and (q.head + position).distance_to(p) < 420.; q.mi[2].visible = not near
	var s := smoothstep(-.35, .35, sin(clock * .23)); var A: Dictionary = D[0]; var B: Dictionary = D[1]; pearl.position = (A.head + A.dir * 11.).lerp(B.head + B.dir * 11., s) + Vector3.UP * 14. * sin(s * PI); pearl.rotation = Vector3(clock * .7, clock * .5, 0); glow.visible = l < 1800. and w.night > .2
	hum -= d; var nr := minf((A.head + position).distance_to(p), (B.head + position).distance_to(p))
	if nr < 170. and hum < 0.: hum = 17.; Fx.sound(self, "low", -4., .42, position + A.head); Fx.sound(self, "chime", -16., .5, position + B.head)
	if l < 1300. and not pl.cam_free and not main.quarters.seen.has("drakes"): main.quarters.seen["drakes"] = true; main.quarters.save_(); main.ui.announce("The Two at Home", "they have nowhere to be, and all day to get there", 64); main.ui.look_t = 9.; Skills.gain("find", 300.)
