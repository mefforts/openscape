class_name Arcade extends Node3D
## The machines in the arcade can be played. Four small games, drawn with lines on a screen of their own; whichever machine you stand at wakes up and shows its title, E starts it.
## Where the machines stand comes from marks in tools/rooms.py: play, which game (A to D), which way it faces (n e s w).
const NAMES := ["NINE WINTERS", "THE LONG ROAD", "MASON", "TWO LANTERNS"]
const HOW := ["A D  move    SPACE  fire", "A D  steer    W  faster    S  brake", "A D  move    W  turn    S  drop", "W S  hold the light"]
const HOUSE := [["ODA", 4200], ["REV", 3800], ["BEA", 3600], ["PIP", 2400]] # what stands on the board before you come
const TINT := [Color("40e0ff"), Color("ff70b0"), Color("ffc850"), Color("8cff90")]
var m # main
var spots := [] # [where the screen is and how it lies, which game]
var near := -1
var playing := false
var posed := false # for pictures: stays awake with nobody there
var view := SubViewport.new()
var game := Screen.new()
var glass := MeshInstance3D.new()
var from := Transform3D.IDENTITY
var move := 0. # how far the head has gone to the screen
var fov0 := 60.
var best := [0, 0, 0, 0]

func setup(main) -> void:
	m = main; var w: World = m.world
	for g in w.groups:
		for an in w.lib[w.assets[int(g[0])].name].anchors:
			if (an[0] as String).begins_with("play") and an[0].length() == 6:
				for k in int(g[2]): var tf := w.xform(int(g[1]) + k); spots.append([Transform3D(tf.basis.orthonormalized() * Basis(Vector3.UP, "nesw".find(an[0][5]) * PI * .5) * Basis(Vector3.RIGHT, deg_to_rad(-13.5)), tf * an[1]), "ABCD".find(an[0][4])])
	view.size = Vector2i(480, 392); view.render_target_update_mode = SubViewport.UPDATE_DISABLED; view.disable_3d = true; view.msaa_2d = Viewport.MSAA_4X; add_child(view); game.size = Vector2(480, 392); view.add_child(game); game.own = self
	var q := QuadMesh.new(); q.size = Vector2(.55, .45); glass.mesh = q; var mt := ShaderMaterial.new(); mt.shader = load("res://shaders/crt.gdshader"); mt.set_shader_parameter("pic", view.get_texture()); glass.material_override = mt; glass.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; glass.visible = false; add_child(glass)
	var c := ConfigFile.new(); if not "--selftest" in OS.get_cmdline_user_args() and c.load("user://arcade.cfg") == OK: best = c.get_value("a", "best", best)

func seek(p: Vector3, yaw: float) -> bool: # is there a machine in front of you?
	if posed: return false
	var was := near; near = -1; if p.distance_squared_to(Vector3(1180, 6, 330)) > 1e6: _sleep(was); return false
	var d0 := 1.5; var f := Vector3(-sin(yaw), 0, -cos(yaw))
	for i in spots.size():
		var o: Transform3D = spots[i][0]; var v := p + Vector3.UP * 1.38 - o.origin; if absf(v.y) > 1.: continue
		var l := Vector2(v.x, v.z).length(); if l < d0 and v.dot(o.basis.z) > .25 and f.dot(-o.basis.z) > .2: d0 = l; near = i
	if near != was:
		if near < 0: _sleep(was)
		else: glass.transform = (spots[near][0] as Transform3D).translated_local(Vector3(0, 0, .0135)); glass.visible = true; view.render_target_update_mode = SubViewport.UPDATE_ALWAYS; game.show_title(spots[near][1])
	return near >= 0
func _sleep(was: int) -> void: if was >= 0: glass.visible = false; view.render_target_update_mode = SubViewport.UPDATE_DISABLED

func play() -> void:
	playing = true; from = m.pl.cam.global_transform; fov0 = m.pl.cam.fov; move = 0.; m.pl.velocity = Vector3.ZERO; m.pl.set_process(false); m.pl.cam_free = true; m.pl.body.visible = false; m.ui.visible = false; game.start(spots[near][1]); tone(440., .07); tone(660., .1, .07)
func leave() -> void:
	playing = false; m.pl.set_process(true); m.pl.cam_free = false; m.pl.body.visible = true; m.pl.cam.fov = fov0; m.ui.visible = true; game.show_title(game.kind)
func _input(e: InputEvent) -> void:
	if not playing or not e is InputEventKey or not e.pressed: return
	get_viewport().set_input_as_handled(); if e.echo: return
	if e.physical_keycode == KEY_ESCAPE or e.physical_keycode == KEY_E: leave()
	elif e.physical_keycode in [KEY_SPACE, KEY_ENTER] and game.mode == 2 and game.t > .8: game.start(game.kind)
	elif game.mode == 1: game.press(e.physical_keycode)
func update(d: float) -> void:
	if near < 0: return
	game.step(minf(d, .05)); if not playing: return
	move = minf(move + d * 2.2, 1.); var s: Transform3D = spots[near][0]; var to := Transform3D(s.basis, s.origin + s.basis.z * .42); var u := smoothstep(0., 1., move); m.pl.cam.global_transform = from.interpolate_with(to, u); m.pl.cam.fov = lerpf(fov0, 58., u)
func over(kind: int, score: int) -> bool: # is it a record?
	if score <= maxi(best[kind], HOUSE[kind][1]): best[kind] = maxi(best[kind], score); _keep(); return false
	best[kind] = score; _keep(); return true
func _keep() -> void:
	if "--selftest" in OS.get_cmdline_user_args(): return
	var c := ConfigFile.new(); c.set_value("a", "best", best); c.save("user://arcade.cfg")

static var made := {}
func tone(f: float, len_: float, wait := 0., slide := 1., noise := false, db := -16.) -> void: # a square wave, made when first asked for
	var key := "%d %.2f %.2f %s" % [f, len_, slide, noise]
	if not made.has(key):
		var n := int(22050 * len_); var a := PackedByteArray(); a.resize(n); var ph := 0.
		for i in n: var u := float(i) / n; ph += f * pow(slide, u) / 22050.; var v := (randf() * 2. - 1.) if noise else (1. if fposmod(ph, 1.) < .5 else -1.); a[i] = int(v * 90. * (1. - u) * minf(u * 40., 1.)) & 255
		var s := AudioStreamWAV.new(); s.format = AudioStreamWAV.FORMAT_8_BITS; s.mix_rate = 22050; s.data = a; made[key] = s
	if wait > 0.: await get_tree().create_timer(wait).timeout
	var p := AudioStreamPlayer.new(); p.stream = made[key]; p.volume_db = db; add_child(p); p.finished.connect(p.queue_free); p.play()

class Screen extends Control:
	var own: Arcade
	var kind := 0
	var mode := 0 # 0 title, 1 playing, 2 over
	var t := 0.
	var score := 0
	var lives := 3
	var record := false
	var level := 1
	var bits := [] # sparks: where, speed, life, colour
	var bot := false # plays by itself, for the checks
	var x := 0.; var v := 0.; var cool := 0.; var safe := 0.
	var shots := []; var foes := []; var left := 0; var next := 0.
	var road := 0.; var speed := 0.; var bend := 0.; var cars := []
	var grid := []; var fall := []; var gx := 3; var gy := 0.; var beat := 0.; var pop := []; var chain := 0
	var ball := Vector2.ZERO; var bv := Vector2.ZERO; var foe := 196.
	const W := 480.
	const H := 392.
	const GEMS := [Color("ff5a6a"), Color("50c8ff"), Color("ffd050"), Color("8cff90"), Color("d090ff")]
	func col() -> Color: return Arcade.TINT[kind]
	func show_title(k: int) -> void: kind = k; mode = 0; t = 0.; bits.clear()
	func start(k: int) -> void:
		kind = k; mode = 1; t = 0.; score = 0; lives = 3; level = 1; bits.clear(); shots.clear(); foes.clear(); cars.clear(); x = W * .5; v = 0.; safe = 1.5; left = 8; next = .6; road = 0.; speed = 0.; pop.clear(); chain = 0; foe = 196.
		if k == 1: x = 0.
		if k == 2:
			grid = []; for i in 7 * 13: grid.append(-1)
			_piece()
		if k == 3: x = 196.; _serve()
	func down(a: int, b: int) -> bool: return not bot and (Input.is_physical_key_pressed(a) or Input.is_physical_key_pressed(b))
	func burst(p: Vector2, c: Color, n := 14, s := 130.) -> void: for i in n: bits.append([p, Vector2.from_angle(randf() * TAU) * s * randf_range(.2, 1.), randf_range(.3, .8), c])
	func lose() -> void:
		lives -= 1; own.tone(300., .35, 0., .3, false, -13.); own.tone(100., .3, 0., 1., true, -20.)
		if lives <= 0: mode = 2; t = 0.; record = own.over(kind, score); own.tone(520. if record else 220., .3, .4, 1.5 if record else .6)
	func press(k: int) -> void:
		if kind == 2 and pop.is_empty():
			if k in [KEY_A, KEY_LEFT] and _free(gx - 1, gy): gx -= 1; own.tone(300., .03)
			elif k in [KEY_D, KEY_RIGHT] and _free(gx + 1, gy): gx += 1; own.tone(300., .03)
			elif k in [KEY_W, KEY_UP, KEY_SPACE]: fall.push_front(fall.pop_back()); own.tone(420., .04)
	func step(d: float) -> void:
		t += d
		for i in range(bits.size() - 1, -1, -1): var q: Array = bits[i]; q[0] += q[1] * d; q[1] *= 1. - d * 1.5; q[2] -= d; if q[2] <= 0.: bits.remove_at(i)
		if mode == 1:
			safe = maxf(safe - d, 0.); cool -= d
			match kind:
				0: _winters(d)
				1: _road(d)
				2: _mason(d)
				3: _lanterns(d)
		queue_redraw()
	# pieces of the broken ring come down; what is hit hard breaks into smaller ones
	func _winters(d: float) -> void:
		var want := float(down(KEY_D, KEY_RIGHT)) - float(down(KEY_A, KEY_LEFT)); var fire := down(KEY_SPACE, KEY_W)
		if bot and foes.size(): var low: Array = foes.reduce(func(a, b): return a if a[0].y > b[0].y else b); want = clampf((low[0].x + low[1].x * .3 - x) / 20., -1., 1.); fire = true
		v = lerpf(v, want * 260., 1. - exp(-d * 12.)); x = clampf(x + v * d, 18., W - 18.)
		if fire and cool < 0.: cool = .19; shots.append(Vector2(x, H - 46.)); own.tone(880., .05, 0., .5, false, -22.)
		next -= d
		if next < 0. and left > 0: left -= 1; next = maxf(1.5 - level * .12, .45); foes.append([Vector2(randf_range(40, W - 40), -20.), Vector2(randf_range(-40, 40), 34. + level * 7. + randf() * 18.), 24., randf() * TAU, randi()])
		elif left <= 0 and foes.is_empty(): level += 1; left = 7 + level * 2; next = 1.6; score += 250; own.tone(523., .08); own.tone(659., .08, .09); own.tone(784., .14, .18)
		for i in range(shots.size() - 1, -1, -1):
			shots[i].y -= 470. * d; var gone: bool = shots[i].y < -8.
			for q in foes:
				if shots[i].distance_to(q[0]) < q[2] + 4.:
					gone = true; burst(q[0], col().lerp(Color.WHITE, .4), 10); score += int(260. / q[2]) * 5; own.tone(160., .10, 0., .6, true, -20.); foes.erase(q)
					if q[2] > 11.: for e in [-1., 1.]: foes.append([q[0] + Vector2(e * 9., 0), Vector2(q[1].x + e * randf_range(28, 60), q[1].y * 1.12), q[2] * .58, randf() * TAU, randi()])
					break
			if gone: shots.remove_at(i)
		for i in range(foes.size() - 1, -1, -1):
			var q: Array = foes[i]; q[0] += q[1] * d; q[3] += d * 1.3; if q[0].x < 14. or q[0].x > W - 14.: q[1].x = -q[1].x; q[0].x = clampf(q[0].x, 14., W - 14.)
			var ship: bool = q[0].distance_to(Vector2(x, H - 34.)) < q[2] + 11.
			if ship and safe <= 0. or q[0].y > H - 12.:
				burst(q[0], Color(1, .6, .3), 18); foes.remove_at(i); if safe <= 0.: safe = 1.2; lose()
				if mode != 1: return
	# a road at dusk, further and faster, and other people's lamps
	func _road(d: float) -> void:
		var want := float(down(KEY_D, KEY_RIGHT)) - float(down(KEY_A, KEY_LEFT)); var gas := 1. - .55 * float(down(KEY_S, KEY_DOWN)) + .18 * float(down(KEY_W, KEY_UP)); bend = _curve(road + 60.)
		if bot: want = clampf((bend * .9 - x) * 4., -1., 1.); for c in cars: if c[0] > 0. and c[0] < 60. and absf(c[1] - x) < .5: want = -1. if c[1] > x else 1.
		speed = lerpf(speed, (62. + minf(road * .008, 48.)) * gas * (.45 if absf(x) > 1.05 else 1.), 1. - exp(-d * .9)); road += speed * d; x = clampf(x + want * d * 1.9 - bend * speed * d * .0125, -1.5, 1.5); score = int(road)
		next -= d; if next < 0.: next = randf_range(.7, 1.5) * 60. / maxf(speed, 30.); cars.append([190., [-.66, 0., .66].pick_random(), randf_range(.32, .55), randi() % 5])
		if absf(x) > 1.05 and fmod(t, .12) < d: own.tone(90., .05, 0., 1., true, -26.)
		for i in range(cars.size() - 1, -1, -1):
			var c: Array = cars[i]; c[0] -= speed * d * (1. - c[2]); if c[0] < -4.: cars.remove_at(i); continue
			if c[0] < 5. and c[0] > 0. and absf(c[1] - x) < .42 and safe <= 0.: safe = 1.8; speed *= .15; cars.remove_at(i); burst(Vector2(W * .5, H - 60.), Color(1, .7, .3), 30, 220.); lose()
			if mode != 1: return
	func _curve(s: float) -> float: return (sin(s * .0061) * .9 + sin(s * .0137 + 1.) * .6) * smoothstep(100., 500., s)
	# stones in threes; three alike in any line are taken for the wall
	func _piece() -> void:
		fall = [randi() % (3 + mini(level, 2)), randi() % (3 + mini(level, 2)), randi() % (3 + mini(level, 2))]; gx = 3; gy = -2.
		if grid[3] >= 0 or grid[10] >= 0:
			for i in grid.size(): if i / 7 < 9: grid[i] = -1
			burst(Vector2(W * .5, 120.), Color.WHITE, 40, 200.); lose()
	func _free(cx: int, cy: float) -> bool: var r := int(ceilf(cy)) + 2; return cx >= 0 and cx <= 6 and r <= 12 and (r < 0 or grid[r * 7 + cx] < 0)
	func _mason(d: float) -> void:
		if pop.size():
			beat += d; if beat < .32: return
			for i in pop: burst(Vector2(_cx(i % 7), _cy(i / 7)), GEMS[grid[i]], 6, 90.); grid[i] = -1
			pop.clear()
			for cx in 7: # what stood on them comes down
				var o := []; for r in range(12, -1, -1): if grid[r * 7 + cx] >= 0: o.append(grid[r * 7 + cx])
				for r in 13: grid[(12 - r) * 7 + cx] = o[r] if r < o.size() else -1
			_match(); return
		if bot and fmod(t, .3) < d: press([KEY_A, KEY_D, KEY_W].pick_random())
		gy += d * (14. if down(KEY_S, KEY_DOWN) or bot else 1.5 + level * .35)
		if not _free(gx, gy):
			var r := int(ceilf(gy)) + 1; for i in 3: var y := r - 2 + i; if y >= 0: grid[y * 7 + gx] = fall[i]
			own.tone(140., .06, 0., .7); chain = 0; score += 10; _match()
	func _match() -> void:
		pop.clear()
		for r in 13: for cx in 7:
			var g: int = grid[r * 7 + cx]; if g < 0: continue
			for s in [Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1), Vector2i(1, -1)]:
				var run := [r * 7 + cx]; var q: Vector2i = Vector2i(cx, r) + (s as Vector2i)
				while q.x >= 0 and q.x < 7 and q.y >= 0 and q.y < 13 and grid[q.y * 7 + q.x] == g: run.append(q.y * 7 + q.x); q += s
				if run.size() >= 3: for i in run: if not i in pop: pop.append(i)
		if pop.is_empty(): _piece(); return
		chain += 1; beat = 0.; score += pop.size() * 30 * chain; level = 1 + score / 900; for i in 3: own.tone(392. * pow(1.122, chain * 2 + i * 2), .08, i * .07)
	func _cx(i: int) -> float: return W * .5 + (i - 3) * 27.
	func _cy(r: float) -> float: return 44. + r * 26.
	# the light must not touch either edge
	func _serve() -> void: ball = Vector2(W * .5, 196.); bv = Vector2(-1. if randf() < .5 else 1., randf_range(-.6, .6)).normalized() * (210. + level * 14.); cool = .8
	func _lanterns(d: float) -> void:
		var want := float(down(KEY_S, KEY_DOWN)) - float(down(KEY_W, KEY_UP)); if bot: want = clampf((ball.y - x) / 14., -1., 1.)
		v = lerpf(v, want * 300., 1. - exp(-d * 14.)); x = clampf(x + v * d, 66., H - 42.); var fs := 118. + level * 13.; foe = clampf(move_toward(foe, ball.y + sin(t * 1.7) * 22. if bv.x > 0. else 196., fs * d), 66., H - 42.)
		if cool > 0.: return
		ball += bv * d; if ball.y < 40. and bv.y < 0. or ball.y > H - 14. and bv.y > 0.: bv.y = -bv.y; own.tone(330., .04)
		for e in 2:
			var px := 34. if e == 0 else W - 34.; var py := x if e == 0 else foe
			if absf(ball.x - px) < 11. and absf(ball.y - py) < 36. and signf(bv.x) == (-1. if e == 0 else 1.):
				bv = Vector2(-bv.x, 0).normalized().rotated(clampf((ball.y - py) / 36., -1., 1.) * .95 * (1. if e == 0 else -1.)) * (bv.length() + 12.); burst(ball, col(), 8, 80.); own.tone(520. if e == 0 else 440., .06); if e == 0: score += 25 * level
		if ball.x < 6.:
			burst(ball, Color(1, .5, .3), 24); lose()
			if mode == 1: _serve()
		elif ball.x > W - 6.: burst(ball, Color.WHITE, 30, 220.); score += 300; level += 1; own.tone(660., .1); own.tone(880., .16, .1); _serve()

	func say(s: String, y: float, sz: int, c: Color, al := HORIZONTAL_ALIGNMENT_CENTER) -> void: draw_string(own.m.ui.caps, Vector2(14, y), s, al, W - 28, sz, c)
	func _draw() -> void:
		var c := col(); draw_rect(Rect2(0, 0, W, H), Color(.012, .014, .035)); if own == null: return
		if mode == 0:
			for i in 9: draw_arc(Vector2(W * .5, 150), 60. + i * 16. + fmod(t * 16., 16.), 0, TAU, 40, Color(c, .30 * (1. - i / 9.)), 1.5)
			say(Arcade.NAMES[kind], 162, 46 if kind != 1 else 42, Color.WHITE); say(Arcade.HOW[kind], 226, 17, Color(c, .9)); if fmod(t, 1.1) < .75: say("PRESS  E", 292, 26, Color(1, .85, .5))
			var h: Array = Arcade.HOUSE[kind]; var b: int = own.best[kind]; say("BEST   %s  %d" % (["YOU", b] if b > h[1] else h), 348, 19, Color(1, 1, 1, .7)); return
		match kind:
			0:
				for i in 40: var s := fposmod(sin(i * 12.99) * 43758.5, 1.); draw_circle(Vector2(fposmod(i * 73.1, W), fposmod(i * 41.7 + t * (8. + s * 26.), H)), .7 + s, Color(1, 1, 1, .25 + .3 * s))
				draw_arc(Vector2(W * .5, H + 610.), 650., 0, TAU, 160, Color(c, .5), 2.)
				for q in foes:
					var p := PackedVector2Array(); for k in 9: var a: float = k * TAU / 8. + q[3]; p.append(q[0] + Vector2.from_angle(a) * q[2] * (.72 + .36 * fposmod(sin((k % 8) * 7.7 + q[4] % 97) * 431., 1.)))
					draw_colored_polygon(p.slice(0, 8), Color(.30, .20, .10)); draw_polyline(p, Color(1, .72, .36), 2.)
				for s in shots: draw_line(s, s + Vector2(0, 12), Color(.8, 1, 1), 3.)
				if mode == 1 and (safe <= 0. or fmod(t, .2) < .12): var o := Vector2(x, H - 34.); draw_polyline(PackedVector2Array([o + Vector2(-14, 12), o + Vector2(0, -16), o + Vector2(14, 12), o + Vector2(0, 5), o + Vector2(-14, 12)]), c, 2.5)
				say("WINTER %d" % level, 26, 17, Color(c, .8))
			1:
				var hz := 168.; for i in 14: draw_rect(Rect2(0, 30 + i * 10, W, 10), Color(.10, .02, .16).lerp(Color(.95, .35, .30), i / 14. * .8))
				var sx := W * .5 - _curve(road + 130.) * 60.; draw_circle(Vector2(sx, 138), 40, Color(1, .82, .42)); for i in 5: draw_rect(Rect2(sx - 44, 128 + i * 9, 88, 2 + i * .8), Color(.72, .24, .30))
				for i in 13: var bx := fposmod(i * 57. - _curve(road + 130.) * 90. - road * .02, W + 80.) - 40.; draw_colored_polygon(PackedVector2Array([Vector2(bx - 46, hz), Vector2(bx, hz - 18 - 22 * fposmod(i * .37, 1.)), Vector2(bx + 46, hz)]), Color(.13, .05, .20))
				var far := 0.; var last := Vector2(W * .5, H); var lw := 270.; var zs := 3.
				var pts := []; var dx := 0.; var cx := 0.
				for i in 44: var z := 3. * pow(1.105, i); dx += _curve(road + z) * (z * .105) * .010; cx += dx * (z * .105) * .55; pts.append([z, W * .5 + (cx * 26. - x * 128. * 1.0) * 3. / z * 1.0 + cx * 3., hz + (H - hz) * 3. / z, 262. * 3. / z])
				for i in range(42, -1, -1):
					var a: Array = pts[i]; var b: Array = pts[i + 1]; var on: bool = int((road + a[0]) / 7.) % 2 == 0; draw_rect(Rect2(0, b[2], W, a[2] - b[2] + 1.), Color(.16, .10, .10) if on else Color(.13, .08, .09))
					for q: Array in [[1.10, Color(1, .8, .55) if on else Color(.75, .25, .30)], [1.0, Color(.11, .10, .15)]]: draw_colored_polygon(PackedVector2Array([Vector2(a[1] - a[3] * q[0], a[2] + 1), Vector2(b[1] - b[3] * q[0], b[2]), Vector2(b[1] + b[3] * q[0], b[2]), Vector2(a[1] + a[3] * q[0], a[2] + 1)]), q[1])
					if on: for e in [-.33, .33]: draw_line(Vector2(a[1] + a[3] * e, a[2]), Vector2(b[1] + b[3] * e, b[2]), Color(.9, .85, .8, .8), maxf(a[3] * .02, 1.))
				var by := cars.duplicate(); by.sort_custom(func(a, b): return a[0] > b[0])
				for k in by:
					var z: float = maxf(k[0], 0.) + 3.; var j := clampf(log(z / 3.) / log(1.105), 0., 42.9); var a: Array = pts[int(j)]; var b: Array = pts[int(j) + 1]; var f := j - int(j); var hw := lerpf(a[3], b[3], f); _car(Vector2(lerpf(a[1], b[1], f) + hw * k[1], lerpf(a[2], b[2], f)), hw * .19, GEMS[k[3]], true)
				if mode == 1 and (safe <= 0. or fmod(t, .2) < .12): _car(Vector2(W * .5, H - 16.), 44., c, false)
				say("%d KM/H" % int(speed * 2.6), H - 14, 17, Color(1, 1, 1, .8), HORIZONTAL_ALIGNMENT_RIGHT)
			2:
				draw_rect(Rect2(_cx(0) - 17, 28, 27 * 7 + 7, 26 * 13 + 8), Color(.05, .045, .08)); draw_rect(Rect2(_cx(0) - 17, 28, 27 * 7 + 7, 26 * 13 + 8), Color(c, .6), false, 2.)
				for i in grid.size(): if grid[i] >= 0: _stone(Vector2(_cx(i % 7), _cy(i / 7)), grid[i], i in pop and fmod(beat, .12) < .06)
				if mode == 1 and pop.is_empty(): for i in 3: if gy + i > -.6: _stone(Vector2(_cx(gx), _cy(gy + i)), fall[i], false)
				if chain > 1: say("CHAIN %d" % chain, 210, 34, Color(1, 1, 1, .9)); 
				say("COURSE %d" % level, H - 14, 15, Color(c, .8), HORIZONTAL_ALIGNMENT_RIGHT)
			3:
				for i in 16: draw_line(Vector2(W * .5, 40 + i * 22), Vector2(W * .5, 50 + i * 22), Color(1, 1, 1, .18), 2.)
				draw_line(Vector2(0, 34), Vector2(W, 34), Color(c, .5), 2.); draw_line(Vector2(0, H - 6), Vector2(W, H - 6), Color(c, .5), 2.)
				for e in 2: var o := Vector2(34. if e == 0 else W - 34., x if e == 0 else foe); var k := c if e == 0 else Color(1, .55, .35); draw_rect(Rect2(o - Vector2(5, 34), Vector2(10, 68)), k); draw_circle(o, 13, Color(k, .35)); draw_circle(o, 7, Color.WHITE)
				if mode == 1: for i in 6: draw_circle(ball - bv * i * .012, 9. - i, Color(1, .95, .7, 1. - i * .17))
		for q in bits: draw_rect(Rect2(q[0] - Vector2(1.5, 1.5), Vector2(3, 3)), Color(q[3], minf(q[2] * 3., 1.)))
		say("%06d" % score, 26, 20, Color.WHITE, HORIZONTAL_ALIGNMENT_LEFT); for i in lives: draw_circle(Vector2(W - 22 - i * 18, 20), 5, c)
		if mode == 2:
			draw_rect(Rect2(60, 120, W - 120, 160), Color(0, 0, 0, .8)); draw_rect(Rect2(60, 120, W - 120, 160), c, false, 2.); say("A NEW RECORD" if record else "GAME OVER", 172, 32, Color(1, .85, .5) if record else Color.WHITE); say("%d" % score, 214, 30, c); say("SPACE  again      E  step away", 258, 15, Color(1, 1, 1, .75))
	func _stone(p: Vector2, g: int, lit: bool) -> void:
		var k: Color = Color.WHITE if lit else GEMS[g]; draw_rect(Rect2(p - Vector2(12, 11.5), Vector2(24, 23)), k.darkened(.45)); draw_rect(Rect2(p - Vector2(10, 10), Vector2(20, 17)), k)
		match g: # told apart by shape as well as colour
			0: draw_circle(p - Vector2(0, 1.5), 5, Color(0, 0, 0, .35))
			1: draw_rect(Rect2(p - Vector2(5, 6), Vector2(10, 9)), Color(0, 0, 0, .35))
			2: draw_colored_polygon(PackedVector2Array([p + Vector2(0, -8), p + Vector2(7, 4), p + Vector2(-7, 4)]), Color(0, 0, 0, .35))
			3: draw_line(p + Vector2(-6, -7), p + Vector2(6, 4), Color(0, 0, 0, .4), 3.); draw_line(p + Vector2(6, -7), p + Vector2(-6, 4), Color(0, 0, 0, .4), 3.)
			4: draw_arc(p - Vector2(0, 1.5), 5, 0, TAU, 14, Color(0, 0, 0, .4), 2.5)
	func _car(p: Vector2, s: float, k: Color, other: bool) -> void:
		draw_rect(Rect2(p.x - s, p.y - s * .75, s * 2., s * .62), k.darkened(.25)); draw_rect(Rect2(p.x - s * .72, p.y - s * 1.2, s * 1.44, s * .5), k.darkened(.55)); draw_rect(Rect2(p.x - s * .95, p.y - s * .18, s * .5, s * .2), Color(.02, .02, .03)); draw_rect(Rect2(p.x + s * .45, p.y - s * .18, s * .5, s * .2), Color(.02, .02, .03))
		for e in [-1., 1.]: draw_rect(Rect2(p.x + e * s * .72 - s * .18, p.y - s * .62, s * .36, s * .2), Color(1, .25, .2) if other else Color(1, .5, .35))
