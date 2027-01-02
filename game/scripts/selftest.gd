class_name SelfTest extends Node
## Drives the real player through the real world and measures behaviour. Run: godot --path game -- --selftest
var m; var ok := 0; var bad := 0
func check(n: String, c: bool, info := "") -> void:
	if c: ok += 1
	else: bad += 1
	print("%s  %s  %s" % ["PASS" if c else "FAIL", n, info])
func frames(n: int) -> void: for i in n: await m.get_tree().process_frame
func secs(t: float) -> void: var a := 0.; while a < t: await m.get_tree().process_frame; a += minf(m.get_process_delta_time(), .05)
func speed_of(t: float) -> float:
	var p: Vector3 = m.pl.global_position; var a := 0.
	while a < t: await m.get_tree().process_frame; a += minf(m.get_process_delta_time(), .05)
	var q: Vector3 = m.pl.global_position; return p.distance_to(q) / a
func run(main) -> void:
	m = main; main.add_child(self); m.ui.open(""); m.env.auto_weather = false; var P: Player = m.pl; var W: World = m.world; await frames(5)
	for a in OS.get_cmdline_user_args(): if a.begins_with("--clear="): await clear(P, W, a.substr(8)); m.get_tree().quit(); return
	if "--span" in OS.get_cmdline_user_args(): await bridge(P, W); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	if "--wide" in OS.get_cmdline_user_args(): await wide(P, W); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	if "--vistas" in OS.get_cmdline_user_args(): await shapes(P, W); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	if "--climbs" in OS.get_cmdline_user_args(): await climbs(P, W); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	if "--lods" in OS.get_cmdline_user_args(): await lods(P, W); m.get_tree().quit(); return
	if "--pops" in OS.get_cmdline_user_args(): await pops(P, W); m.get_tree().quit(); return
	if "--quiet" in OS.get_cmdline_user_args(): await quiet(P, W); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	if "--gates" in OS.get_cmdline_user_args(): await gates(P, W); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	if "--trails" in OS.get_cmdline_user_args(): await trails(P, W); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	if "--sails" in OS.get_cmdline_user_args(): await sails(P, W); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	if "--swift" in OS.get_cmdline_user_args(): await swift(P, W); m.get_tree().quit(); return
	if "--caves" in OS.get_cmdline_user_args(): await caves(P, W); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	if "--atlas" in OS.get_cmdline_user_args(): await atlas(P, W); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	if "--corners" in OS.get_cmdline_user_args(): await corners(P, W); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	if "--champs" in OS.get_cmdline_user_args(): await champs(P, W); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	if "--six" in OS.get_cmdline_user_args(): await six(P, W); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	if "--doors" in OS.get_cmdline_user_args(): await behind(P, W); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	if "--deep" in OS.get_cmdline_user_args(): await delve(P, W); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	if "--duel" in OS.get_cmdline_user_args(): await duel(P, W); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	if "--seats" in OS.get_cmdline_user_args(): await perch_all(P, W); m.get_tree().quit(); return
	if "--lords" in OS.get_cmdline_user_args(): await lords(P, W); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	if "--errands" in OS.get_cmdline_user_args(): await errands(P, W); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	if "--citysit" in OS.get_cmdline_user_args(): await citysit(P, W); m.get_tree().quit(); return
	if "--realms" in OS.get_cmdline_user_args(): await realms(P, W); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	if "--cities" in OS.get_cmdline_user_args(): await cities(P, W); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	if "--homes" in OS.get_cmdline_user_args(): await homes(P, W); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	if "--shops" in OS.get_cmdline_user_args(): await shops(P, W); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	if "--hold" in OS.get_cmdline_user_args(): await stronghold(P, W); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	if "--six" in OS.get_cmdline_user_args(): await six(P, W); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	if "--tales" in OS.get_cmdline_user_args(): await tales(P, W); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	if "--greats" in OS.get_cmdline_user_args(): await ruins(P, W); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	if "--loose" in OS.get_cmdline_user_args(): await shatter(P, W); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	if "--dawn" in OS.get_cmdline_user_args(): await dawn(P); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	if "--fight" in OS.get_cmdline_user_args(): await brawl(P, W); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	if "--reap" in OS.get_cmdline_user_args(): await reap(P, W); await deal(P, W); await learn(P, W); await shelf(P, W); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	if "--rides" in OS.get_cmdline_user_args(): await rides(P, W); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	if "--west" in OS.get_cmdline_user_args(): await west(P, W); print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1); return
	await breeze()
	P.warp(Vector3(700, 30, 330)); P.global_position.y = W.height(700, 330) + .1; P.yaw = -PI / 2; await secs(.5); P.auto_in = Vector2(0, 1); await secs(1.); var wk: float = await speed_of(1.); check("walk speed", absf(wk - 6.) < .35, "%.2f m/s" % wk)
	P.auto_in = Vector2.ZERO; P.warp(Vector3(700, W.height(700, 330) + .1, 330), -PI / 2); P.set_mount("horse"); await secs(.4); P.auto_in = Vector2(0, 1); await secs(1.2); var h: float = await speed_of(1.); check("horse is 1.8x", absf(h / 6. - 1.8) < .1, "%.2fx" % (h / 6.))
	P.auto_in = Vector2.ZERO; P.set_mount("griffin"); P.warp(Vector3(0, 220, 300), 0.); P.auto_in = Vector2(0, 1); await secs(2.); var g: float = await speed_of(1.); check("griffin is 2.8x", absf(g / 6. - 2.8) < .1, "%.2fx" % (g / 6.))
	# speed stages, and whether the world keeps up with the fastest of them
	for i in 3:
		P.shift_stage(1); P.warp(Vector3(-1500, 330, 200), -PI / 2); await secs(2.2); var gs: float = await speed_of(1.); check("griffin +%d%%" % roundi(P.STAGES.griffin[i + 1] * 100), absf(gs / 6. - 1. - P.STAGES.griffin[i + 1]) < .15, "%.1f m/s" % gs)
	P.warp(Vector3(-1500, 330, 330), -PI / 2); await secs(1.); var late := 0; var deep := 0; var fr := 0; var a2 := 0.; var far0: float = P.global_position.x
	while a2 < 45. and P.global_position.x < 1500.:
		await m.get_tree().process_frame; a2 += minf(m.get_process_delta_time(), .05); fr += 1; deep = maxi(deep, W.stream_q.size()); var cc := Vector2i(floori(P.global_position.x / W.CC), floori(P.global_position.z / W.CC)); if W.col_cells.has(cc) and not W.col_live.has(cc): late += 1
	check("world keeps up at +900%", late == 0 and P.global_position.x - far0 > 2500., "%d m in %.0f s, %d of %d frames without collision, queue peak %d" % [P.global_position.x - far0, a2, late, fr, deep])
	P.auto_in = Vector2.ZERO; P.stage.griffin = 0; P.set_mount("horse"); P.warp(Vector3(600, W.height(600, 330) + .1, 330), -PI / 2); P.auto_in = Vector2(0, 1)
	for i in 3: P.shift_stage(1); P.warp(Vector3(600, W.height(600, 330) + .1, 330), -PI / 2); await secs(1.3); var hs: float = await speed_of(.8); check("horse +%d%%" % roundi(P.STAGES.horse[i + 1] * 100), absf(hs / 6. - 1. - P.STAGES.horse[i + 1]) < .2, "%.1f m/s" % hs)
	P.stage.horse = 0; P.auto_in = Vector2.ZERO; P.set_mount("griffin"); P.warp(Vector3(0, 220, 300), 0.); P.auto_in = Vector2(0, 1); await secs(2.)
	P.rmb = true; P.cpitch = .6; await secs(1.5); check("griffin climbs where you look", P.velocity.y > 7., "vy %.1f" % P.velocity.y); var g2: float = await speed_of(.6); check("speed holds while climbing", absf(g2 / 6. - 2.8) < .15, "%.2fx" % (g2 / 6.)); P.cpitch = -.6; await secs(1.6); check("griffin dives where you look", P.velocity.y < -7., "vy %.1f" % P.velocity.y); P.rmb = false; P.auto_in = Vector2.ZERO; P.set_mount("")
	P.warp(Vector3(700, W.height(700, 330) + .1, 330)); await secs(.6); var y0 := P.global_position.y; P.jump(); await secs(.3); var had := P.jumps; P.jump(); check("double jump on", had == 1 and P.jumps == 2); await secs(.35); var pk := P.global_position.y - y0; check("double jump height", pk > 2.2, "%.1f m" % pk); P.warp(Vector3(700, W.height(700, 330) + 45., 330)); await secs(1.2); check("featherfall slows the fall", absf(P.velocity.y + 2.3) < .5, "vy %.1f" % P.velocity.y)
	P.toggle("Skyhop Boots"); P.toggle("Featherfall Mantle"); P.warp(Vector3(700, W.height(700, 330) + .1, 330)); await secs(.8); P.jump(); await secs(.3); P.jump(); check("double jump off", P.jumps == 1); P.warp(Vector3(700, W.height(700, 330) + 45., 330)); await secs(.8); check("featherfall off falls fast", P.velocity.y < -9., "vy %.1f" % P.velocity.y); await secs(2.2)
	P.warp(Vector3(680, W.height(680, 330) + .1, 330), 0.); await secs(.4); var b0 := P.global_position; P.blink(); check("blink forward", b0.distance_to(P.global_position) > 9., "%.1f m" % b0.distance_to(P.global_position)); P.toggle("Blink Stone"); P.blink_cd = 0; b0 = P.global_position; P.blink(); check("blink off", b0.distance_to(P.global_position) < .1); for k in P.charms: P.charms[k] = true
	# solid trunks
	var id := -1; for i in W.inst_asset.size(): if W.assets[W.inst_asset[i]].name.begins_with("oak_") and Vector2(W.inst[i * 8] + 330, W.inst[i * 8 + 2] + 120).length() < 260 and W.normal(W.inst[i * 8], W.inst[i * 8 + 2]).y > .97: id = i; break
	var o := Vector3(W.inst[id * 8], W.inst[id * 8 + 1], W.inst[id * 8 + 2]); P.warp(o + Vector3(0, .5, 4), 0.); await secs(.6); m.ga.find(); check("tree prompt reaches 4 m", m.ga.target >= 0); P.auto_in = Vector2(0, 1); var mn := 99.; for i in 40: await secs(.05); mn = minf(mn, Vector2(P.global_position.x - o.x, P.global_position.z - o.z).length())
	P.auto_in = Vector2.ZERO; check("tree trunk is solid", mn > .55, "closest %.2f m" % mn)
	for v in [["axe", 0], ["axe", 1], ["pick", 0], ["pick", 1]]:
		var want: String = "wood" if v[0] == "axe" else "ore"; var gid := -1; for i in W.inst_asset.size(): if W.assets[W.inst_asset[i]].g == want and not W.hidden.has(i) and W.normal(W.inst[i * 8], W.inst[i * 8 + 2]).y > .93 and W.inst[i * 8 + 1] > 3: gid = i; if randf() < .02: break
		o = Vector3(W.inst[gid * 8], W.inst[gid * 8 + 1], W.inst[gid * 8 + 2]); P.warp(Vector3(o.x, W.height(o.x, o.z + 2.6) + .2, o.z + 2.6), 0.); await secs(.5); m.ga.kind = v[0]; m.ga.variant[v[0]] = v[1]; m.ga._show_tool(); m.ga.use(); var n0: int = m.ga.bag.values().reduce(func(a, b): return a + b, 0); var tm := 0.; while m.ga.state != "" and tm < 12.: await m.get_tree().process_frame; tm += minf(m.get_process_delta_time(), .05)
		check("%s variant %d gathers" % v, m.ga.bag.values().reduce(func(a, b): return a + b, 0) == n0 + 1, "%.1f s" % tm)
	for v in 2:
		var s: Dictionary = m.ga.spots[v]; var c := Vector2(s.pos.x + 90, s.pos.z + 390).normalized(); var pp := Vector3.ZERO; for k in range(3, 14): pp = s.pos + Vector3(c.x, 0, c.y) * k; if W.height(pp.x, pp.z) > .5: break
		pp.y = W.height(pp.x, pp.z) + .1; P.warp(pp); await secs(.5); m.ga.holster(); m.ga.kind = "rod"; m.ga.variant.rod = v; m.ga._show_tool(); m.ga.use(); if m.ga.state == "": m.ga.target = -1; m.ga.spot = v; m.ga.state = "cast"; P.busy = true; m.ga.t = 0.; m.ga.struck = false
		var tm := 0.; while m.ga.state != "wait" and tm < 4.: await m.get_tree().process_frame; tm += minf(m.get_process_delta_time(), .05)
		while m.ga.wait > 0 and tm < 12.: await m.get_tree().process_frame; tm += minf(m.get_process_delta_time(), .05)
		var n0: int = m.ga.bag.values().reduce(func(a, b): return a + b, 0); m.ga.use(); await secs(2.6); check("rod variant %d lands a fish" % v, m.ga.bag.values().reduce(func(a, b): return a + b, 0) == n0 + 1)
	# the film hands the player back exactly where it found them
	var p0 := Vector3(-190, 41, 150); P.warp(p0); await secs(.6); p0 = P.global_position; var h0: float = m.env.hour; m.tour.play(); await secs(1.5); check("tour starts", m.tour.on and m.tour.data.filter(func(q): return not q.get("rise", false)).size() >= 28, "%d chapters" % m.tour.data.size()); m.tour.stop = true; await secs(.8); check("tour gives the player back", P.global_position.distance_to(p0) < 1. and P.cam.current and absf(m.env.hour - h0) < .2 and not m.tour.on, "%.2f m, hour %.2f from %.2f" % [P.global_position.distance_to(p0), m.env.hour, h0])
	# interiors: floors hold, stairs climb
	var C := Vector3(-480, 104, -800)
	for q in [["tomb of the last king", Vector3(1074.68, 105.9, -900.02), 105.25], ["great hall", C + Vector3(0, 15., -20), 118.4], ["library", C + Vector3(30.1, 15., -20), 118.4], ["library side bay", C + Vector3(23.1, 15., -16.), 118.4], ["kitchen", C + Vector3(-27, 15., -9), 118.4], ["library gallery", C + Vector3(39, 20.2, -20), 123.6], ["bedchamber", C + Vector3(-33, 21., -12), 124.4], ["grocery", Vector3(828, 7, 350), 6.36]]: P.warp(q[1]); await secs(.7); check("stand in " + q[0], absf(P.global_position.y - q[2]) < .5, "y %.2f want %.2f" % [P.global_position.y, q[2]])
	P.warp(C + Vector3(16.6, 14.8, -31.0), 0.); await secs(.4); P.auto_in = Vector2(0, 1); for i in 8: await secs(.4); print("   at ", P.global_position - C)
	P.auto_in = Vector2.ZERO; check("library stairs climb", P.global_position.y > 122.4, "y %.1f" % P.global_position.y)
	# the lot with open doors (tools/rooms.py): in from the street, up the bookshop's stairs, and clean through the arcade to the yard
	var lot := func(a: float, b: float, y := .5) -> Vector3: return Vector3(1151. + b, 6.32 + y, 359. - a)
	P.warp(lot.call(7.4, 21.5), PI / 2); await secs(.4); P.auto_in = Vector2(0, 1); await secs(1.4); P.auto_in = Vector2.ZERO; var shop_x := P.global_position.x
	P.warp(lot.call(10.2, 9.95), PI); await secs(.4); P.auto_in = Vector2(0, 1); await secs(2.4); P.auto_in = Vector2.ZERO; await secs(.2); var up_y := P.global_position.y - 6.32
	var AR: Arcade = m.arcade; var key := func(k: int) -> void: var ke := InputEventKey.new(); ke.physical_keycode = k; ke.keycode = k; ke.pressed = true; Input.parse_input_event(ke)
	var machine: Transform3D = AR.spots[AR.spots.find_custom(func(q): return q[0].origin.distance_to(lot.call(8., -10.)) < 14. and q[1] == 0)][0]; P.warp(machine.origin + Vector3(machine.basis.z.x, 0, machine.basis.z.z) * .85 - Vector3.UP * 1.3, atan2(machine.basis.z.x, machine.basis.z.z)); await secs(.5); var woke: bool = AR.near >= 0 and AR.glass.visible
	key.call(KEY_E); await secs(.4); var on_: bool = AR.playing; AR.game.bot = true; await secs(1.2); var close_: float = P.cam.global_position.distance_to(AR.glass.global_position); key.call(KEY_ESCAPE); await secs(.2); var back: bool = not AR.playing and not P.cam_free; var pts := []
	for k in 4: AR.game.start(k); for q in 1200: AR.game.step(.025); if q == 1199: pts.append(AR.game.score)
	AR.game.bot = false; AR.game.show_title(0); check("the arcade machines can be played", woke and on_ and close_ < .6 and back and pts.min() > 0 and AR.spots.size() > 200, "%d machines, woke %s, played %s, face %.2f m from the glass, let go %s, half a minute of each: %s" % [AR.spots.size(), woke, on_, close_, back, pts])
	P.warp(lot.call(18.4, -8.7), PI); await secs(.4); P.auto_in = Vector2(0, 1); await secs(3.); P.auto_in = Vector2.ZERO; var yard_at := 359. - P.global_position.z
	check("shops you can walk into", shop_x < 1166.5 and up_y > 3.6 and up_y < 4.2 and yard_at < 4.6, "bookshop: %.1f m past the door, gallery %.2f m up; arcade: %.1f m past the back door" % [1168. - shop_x, up_y, 5.6 - yard_at])
	P.warp(C + Vector3(0, .6, 42), 0.); await secs(.4); P.auto_in = Vector2(0, 1); await secs(9.); P.auto_in = Vector2.ZERO; check("walk through the front door", P.global_position.z < -803., "z %.1f" % (P.global_position.z + 800))
	P.warp(Vector3(-480, 104. + 12.4 + 67.5, -800 - 58 + 6.)); await secs(1.); check("stand on the observatory", P.global_position.y > 104 + 12.4 + 65., "y %.1f" % (P.global_position.y - 116.4))
	P.warp(C + Vector3(62, 1.5, 44)); await secs(.6); check("stand in the chapel", absf(P.global_position.y - 104.1) < .4, "y %.2f" % P.global_position.y)
	var TB := Basis(Vector3.UP, .35); var TP := Vector3(-1140, W.height(-1140, 380), 380)
	P.warp(TP + TB * Vector3(0, .6, 37), .35); await secs(.6); P.auto_in = Vector2(0, 1); await secs(8.); P.auto_in = Vector2.ZERO; check("climb the jungle temple", P.global_position.y > TP.y + 20.5, "%.1f m up" % (P.global_position.y - TP.y))
	P.warp(TP + TB * Vector3(31, .6, 0), .35 + PI / 2); await secs(.6); P.auto_in = Vector2(0, 1); await secs(4.6); P.auto_in = Vector2.ZERO; var tl := TB.inverse() * (P.global_position - TP); check("walk into the temple chamber", tl.x < 7. and tl.y < 1.5 and tl.y > -.5, "%.1v" % tl)
	# townsfolk: enough of them about, and the paths they keep to are clear of everything solid and lie on the ground
	var PE: People = m.people; var sh := SphereShape3D.new(); sh.radius = .2; var qs := PhysicsShapeQueryParameters3D.new(); qs.shape = sh; var tried := 0; var hit := 0; var lift := 0; var least := 9999
	for spot in [Vector3(730, 0, 280), Vector3(1130, 0, 480), Vector3(512, 0, 604), Vector3(-480, 0, -722)]:
		P.warp(Vector3(spot.x, maxf(W.height(spot.x, spot.z), 6.18 if spot.x > 600. else 0.) + .3, spot.z)); await secs(2.); least = mini(least, PE.count); var sp := P.get_world_3d().direct_space_state; qs.exclude = [P.get_rid()]
		for i in range(0, PE.way.size(), 36):
			var p := Vector3(PE.way[i], PE.way[i + 1], PE.way[i + 2]); if Vector2(p.x - spot.x, p.z - spot.z).length() > 45.: continue
			tried += 1; qs.transform = Transform3D(Basis(), p + Vector3(0, 1.1, 0)); if not sp.intersect_shape(qs, 1).is_empty(): hit += 1
			var ry := PhysicsRayQueryParameters3D.create(p + Vector3(0, .9, 0), p - Vector3(0, 1.2, 0)); ry.exclude = [P.get_rid()]; var gd := sp.intersect_ray(ry); if gd.is_empty() or absf(gd.position.y - p.y) > .22: lift += 1
	check("people are about, on paths clear of walls and posts", least > 40 and tried > 300 and hit <= tried * .01 and lift <= tried * .04, "%d near at the quietest; of %d places on their paths %d blocked, %d off the ground" % [least, tried, hit, lift])
	# someone in reach can be spoken to, and points the right way
	var said := 0
	for i in PE.close:
		var at: Vector3 = PE.spot(i); if PE.folk[i + 4] > -.5 or absf(at.x + 480) > 90.: continue
		P.warp(at + Vector3(0, 0, 1.3) + Vector3.UP * .2, 0.); await secs(.4)
		if PE.beside(P.global_position, P.yaw) < 0: continue
		m.ui.hush = 0.; await secs(.1); var ev := InputEventKey.new(); ev.physical_keycode = KEY_E; ev.keycode = KEY_E; ev.pressed = true; Input.parse_input_event(ev); await secs(.15); var up := ev.duplicate(); up.pressed = false; Input.parse_input_event(up); said = m.ui.talk.text.length() if m.ui.hush > 0. else 0; if said > 0: break
	var hint := Talk.point(Vector3(-480, 0, -700), [["The Planted Sword", "x", -506, 262, 24]], {}); check("townsfolk answer when spoken to", said > 60 and hint.to_lower().contains("south") and not hint.to_lower().contains("south-"), "%d letters; %s" % [said, hint])
	# the sky-whales: over every hill, clear of the arch, through the middle of it
	var MO = m.motion; var c0: float = MO.clock; var low := INF; var near_ := INF; var thru := false; var fastest := 0.; var was: Vector3 = MO.whales[0][0].position
	for q in 460:
		MO.clock = c0 + q * 2.; MO._swim(0.)
		for k in MO.whales.size():
			var p: Vector3 = MO.whales[k][0].position; var size: float = MO.POD[k][0]; low = minf(low, p.y - maxf(W.height(p.x, p.z), 0.) - 30. * size); var v := p - Vector3(190, -70, -705); var out_: float = v.dot(MO.DIR.cross(Vector3.UP).normalized()); var side := Vector2(v.dot(MO.DIR), v.y); near_ = minf(near_, Vector2(side.length() - 965.8, out_).length() - 50. * size)
			if k == 0: fastest = maxf(fastest, p.distance_to(was) / 2. if q > 0 else 0.); was = p; if absf(out_) < 40. and side.length() < 900. and v.y > 0.: thru = true
	MO.clock = c0; check("the sky-whales keep clear of hills and arch, and swim through it", low > 40. and near_ > 25. and thru and fastest < 32., "lowest %.0f m, nearest the arch %.0f m, through %s, %.1f m/s at most" % [low, near_, thru, fastest])
	# and one can land on the big one and be carried
	P.set_mount(""); MO._swim(0.); var bk: Transform3D = MO.whales[0][0].transform; P.warp(bk * Vector3(0, 11.5, -6)); P.deck = -1; await secs(6.); var on1: bool = P.on_deck; var q0 := P.global_position; var l0: Vector3 = MO.whales[0][0].transform.affine_inverse() * q0; await secs(5.); var l1: Vector3 = MO.whales[0][0].transform.affine_inverse() * P.global_position; var went := q0.distance_to(P.global_position)
	var spine: Vector3 = MO.whales[0][0].transform.basis.z; P.yaw = atan2(-spine.x, -spine.z); P.cyaw = P.yaw # along its back, not over its side
	P.auto_in = Vector2(0, 1); await secs(1.); P.auto_in = Vector2.ZERO; var l2: Vector3 = MO.whales[0][0].transform.affine_inverse() * P.global_position; var still: bool = P.on_deck; P.jump(); await secs(.35); var air: bool = not P.on_deck; await secs(2.6)
	var slid := Vector2(l0.x - l1.x, l0.z - l1.z).length() * 2.3 # its back heaves as it swims, so only across it
	check("a sky-whale will carry you", on1 and still and air and P.on_deck and went > 60. and slid < .3 and l1.distance_to(l2) > 1.2, "standing %s, after a walk %s, jumped %s, went %.0f m, slid %.2f, walked %.1f, landed again %s" % [on1, still, air, went, slid, l1.distance_to(l2) * 2.3, P.on_deck])
	var top := -99.; var shoal := -99.
	for i in MO.DEEP.size(): shoal = maxf(shoal, W.height(MO.DEEP[i][0], MO.DEEP[i][1])); 
	MO.leapt = -1.; for q in 640: MO.clock = q * .1; MO._leap(Vector3(-60, 3, 1800)); top = maxf(top, MO.leaper[0].position.y)
	# the Sleepwalker: all the way round, feet that stay where they are put, legs that reach them, nothing in the way
	var WK: Wader = MO.walker; var slip := 0.; var reach_ := 0.; var shallow := -99.; var put := [Vector3.ZERO, Vector3.ZERO]; var stood := [false, false]; var hits := {}; var big := []
	for gi in W.inst_asset.size(): var gx: float = W.inst[gi * 8]; var gz: float = W.inst[gi * 8 + 2]; if gx > -2040. and W.height(gx, gz) < -3.: big.append([Vector2(gx, gz), W.assets[W.inst_asset[gi]].name])
	for k in int(WK.length / 3.):
		WK.pose(k * 3.); var on_way := Vector2(WK.rig.position.x, WK.rig.position.z)
		for i in 2:
			var fo: Array = WK.feet[i]; var sole: Vector3 = (WK.rig.transform * WK.rig.sk.get_bone_global_pose(WK.rig.b["foot_" + ["l", "r"][i]])).origin - Vector3.UP * 8.; var pl_: bool = fo[2] < 0.; shallow = maxf(shallow, fo[0].y)
			if pl_ and stood[i]: slip = maxf(slip, sole.distance_to(put[i]))
			if pl_: reach_ = maxf(reach_, sole.distance_to(fo[0]))
			put[i] = sole; stood[i] = pl_
		for e in big: if on_way.distance_squared_to(e[0]) < 1600.: hits[e[1]] = Vector2i(e[0])
	check("the Sleepwalker walks his round without sliding or running aground", slip < .8 and reach_ < 2.5 and shallow < -7. and hits.is_empty(), "%.1f km, foot slides %.2f m, misses its place by %.2f, shallowest %.0f m, in the way: %s" % [WK.length * .001, slip, reach_, shallow, hits])
	WK.ahead = 0.; MO.update(0., P.global_position); P.warp(WK.tf * Vector3(2, 122.5, 5)); P.deck = -1; await secs(5.); var up1: bool = P.on_deck; var g_a: Vector3 = WK.tf.affine_inverse() * P.global_position; var w_a := P.global_position; await secs(4.); var g_b: Vector3 = WK.tf.affine_inverse() * P.global_position
	check("he will carry you too", up1 and P.on_deck and g_a.distance_to(g_b) < .4 and w_a.distance_to(P.global_position) > 25., "standing %s and %s, slid %.2f m on the grass, carried %.0f m" % [up1, P.on_deck, g_a.distance_to(g_b), w_a.distance_to(P.global_position)])
	# the notes, and what they are for
	var ME: Mending = m.mending; var rung := 0; var tolds := 0
	for i in 5:
		MO.update(0., P.global_position); ME.update(0., P.global_position); var fk: Vector3 = ME.forks[i].global_position; if i == 4: for again in 3: MO.update(0., P.global_position); P.warp(MO.walker.tf * Vector3(-15, 123., 4.6)); P.deck = -1
		else: P.warp(fk + Vector3(2.9, 1.5, 0))
		await secs(1.2); if ui_prompt(m).contains("Wake"): tolds += 1
		key.call(KEY_E); await secs(.3); if ME.woken[i]: rung += 1
		else: print("     asleep: ", i, "  ", P.global_position, "  ", ME.forks[i].global_position, "  deck ", P.deck, " ", P.on_deck, "  ", ui_prompt(m))
	P.warp(Vector3(-7384 + 24, W.height(-7360, 1010) + 1., 1010)); await secs(1.); var last_ := ui_prompt(m); key.call(KEY_E); await secs(3.4); var showing: bool = m.tour.on; await secs(1.); m.tour.stop = true; await secs(.5)
	check("five notes and one blow mend the ring", rung == 5 and tolds == 5 and last_.contains("Strike") and showing and ME.whole and not m.tour.on and ME.spans[2].visible and P.global_position.distance_to(Vector3(-7360, P.global_position.y, 1010)) < 6. and ME.debris().size() == 9, "%d of 5 woken, %d prompts, anvil: %s, film %s, whole %s, %d loose pieces gone" % [rung, tolds, last_, showing, ME.whole, ME.debris().size()])
	ME.busy = true; ME.whole = false; ME.woken = [false, false, false, false, false]; ME._state(); P.warp(Vector3(0, W.height(0, 300) + 1., 300)); await secs(.5)
	MO.clock = c0; MO.leapt = -1.; check("the sea-whale leaps where the water is deep", top > 9. and shoal < -20., "%.1f m up, shallowest %.0f m" % [top, shoal])
	_shapes(W)
	if not "--east" in OS.get_cmdline_user_args(): await west(P, W)
	# finding a landmark names it and inks the map
	m.ui.found.clear(); m.ui.look_t = 0.; P.warp(Vector3(-42, W.height(-42, 250) + .5, 250)); await secs(5.2); check("landmarks announce themselves", m.ui.found.has("Chapel of the Last Lantern") and m.ui.region.text == "Chapel of the Last Lantern", str(m.ui.found.keys()) + " shown: " + m.ui.region.text)
	# mouse: right turns camera and character, left turns camera only
	P.warp(Vector3(700, W.height(700, 330) + .1, 330), 0.); await secs(.3); var mb := func(b: int, on: bool): var e := InputEventMouseButton.new(); e.button_index = b; e.pressed = on; e.position = Vector2(600, 300); m.get_viewport().push_input(e)
	var mv := func(x: float, y: float): var e := InputEventMouseMotion.new(); e.relative = Vector2(x, y); e.position = Vector2(600, 300); m.get_viewport().push_input(e)
	mb.call(MOUSE_BUTTON_LEFT, true); mv.call(-200, 0); await secs(.2); check("left drag turns the camera only", absf(P.cyaw) > .5 and absf(P.yaw) < .01, "cam %.2f body %.2f" % [P.cyaw, P.yaw]); mb.call(MOUSE_BUTTON_LEFT, false)
	mb.call(MOUSE_BUTTON_RIGHT, true); mv.call(100, 0); await secs(.2); check("right drag turns both", absf(P.cyaw - P.yaw) < .01 and absf(P.yaw) > .2, "cam %.2f body %.2f" % [P.cyaw, P.yaw])
	mb.call(MOUSE_BUTTON_LEFT, true); var bq := P.global_position; await secs(.8); check("both buttons run forward", bq.distance_to(P.global_position) > 3.); mb.call(MOUSE_BUTTON_LEFT, false); mb.call(MOUSE_BUTTON_RIGHT, false)
	# middle click: goes on by itself, can be steered, and stops at forward, back or another click
	mb.call(MOUSE_BUTTON_MIDDLE, true); mb.call(MOUSE_BUTTON_MIDDLE, false); bq = P.global_position; await secs(.8); var ran := bq.distance_to(P.global_position); mb.call(MOUSE_BUTTON_MIDDLE, true); mb.call(MOUSE_BUTTON_MIDDLE, false); var off1 := not P.auto_run; await secs(.5); bq = P.global_position; await secs(.5); var rested := bq.distance_to(P.global_position)
	mb.call(MOUSE_BUTTON_MIDDLE, true); key.call(KEY_S); await secs(.1); check("middle click runs by itself, and stops when told", ran > 3. and off1 and rested < .3 and not P.auto_run, "%.1f m, then %.2f m" % [ran, rested]); P.auto_run = false; var up := InputEventKey.new(); up.physical_keycode = KEY_S; up.keycode = KEY_S; up.pressed = false; Input.parse_input_event(up) # and let go of it again
	# swimming keeps you afloat; griffin wings move smoothly
	P.warp(Vector3(-90, .5, -390)); for i in 12: await secs(.5); if i > 2 and P.swim: break
	check("swims at the surface", P.swim and absf(P.global_position.y + 1.18) < .4, "y %.2f  on the ground %s  in a cave %s  land %.1f  tarn %.1f  touching %s" % [P.global_position.y, P.on_g, m.caves.inside(P.global_position), W.height(-90., -390.), W.tarn(-90., -390.), P.get_last_slide_collision().get_position() if P.get_last_slide_collision() else "nothing"])
	P.warp(Vector3(944, -1, 1200)); await secs(.5); P.rmb = true; P.cpitch = -.9; P.auto_in = Vector2(0, 1); await secs(1.6); var dy := P.global_position.y; check("dives where you look", P.diving and dy < -3.4, "y %.2f" % dy); P.auto_in = Vector2.ZERO; P.rmb = false; await secs(1.); check("hovers underwater", absf(P.global_position.y - dy) < 1.2, "y %.2f" % P.global_position.y)
	P.rmb = true; P.cpitch = .9; P.auto_in = Vector2(0, 1); await secs(3.); check("surfaces again", not P.diving and P.global_position.y > -1.6, "y %.2f" % P.global_position.y); P.rmb = false; P.auto_in = Vector2.ZERO; P.cpitch = -.2
	P.set_mount("griffin"); P.warp(Vector3(0, 220, 300), 0.); P.auto_in = Vector2(0, 1); await secs(3.); var sk: Skeleton3D = P.grif.sk; var wb: int = P.grif.b["w0l"]; var pr := sk.get_bone_pose_rotation(wb); var mx := 0.; var tot := 0.
	for i in 180: await m.get_tree().process_frame; var r := sk.get_bone_pose_rotation(wb); var a := pr.angle_to(r); mx = maxf(mx, a); tot += a; pr = r
	check("wing motion has no jumps", mx < .06 and tot > .5, "largest step %.1f deg at 60 Hz" % rad_to_deg(mx)); P.auto_in = Vector2.ZERO
	print("\n%d passed, %d failed" % [ok, bad]); m.get_tree().quit(0 if bad == 0 else 1)
func west(P: Player, W: World) -> void:
	if not "--west" in OS.get_cmdline_user_args(): await bridge(P, W)
	# the second island: every road, then on foot into both great halls
	var RD: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://world/roads.json"))
	for rn in ["pilgrim", "west", "south", "coastw"]: # every road the island has a name for, at a gallop
		var R: Array = RD[rn]; P.warp(Vector3(R[1][0], W.height(R[1][0], R[1][1]) + .3, R[1][1])); P.set_mount("horse"); P.stage.horse = 2; await secs(.5); var k := 2; var t2 := 0.; var idle := 0.; P.auto_in = Vector2(0, 1)
		while k < R.size() - {"pilgrim": 4, "west": 5, "south": 1, "coastw": 3}[rn] and t2 < 130. and idle < 5.:
			await m.get_tree().process_frame; var d2 := minf(m.get_process_delta_time(), .05); t2 += d2; idle += d2; var to := Vector2(R[k][0] - P.global_position.x, R[k][1] - P.global_position.z); P.yaw = atan2(-to.x, -to.y); P.cyaw = P.yaw
			if to.length() < 5.: k += 1; idle = 0.
		P.auto_in = Vector2.ZERO; P.stage.horse = 0; P.set_mount(""); check("ride the %s road" % rn, k >= R.size() - {"pilgrim": 4, "west": 5, "south": 1, "coastw": 3}[rn], "%d of %d points in %.0f s, stopped at %.0v" % [k, R.size(), t2, P.global_position])
	var F: Fiends = m.fiends; var f: Dictionary = F.all[0]; var was: float = f.s; P.warp(f.rig.position + Vector3(40, 1.5, 0)); await secs(1.2); var walked: float = absf(f.s - was); var r: Rig = f.rig; var fw := -r.global_basis.z; P.warp(Vector3(r.position.x + fw.x * 9., W.height(r.position.x + fw.x * 9., r.position.z + fw.z * 9.) + .3, r.position.z + fw.z * 9.)); await secs(3.)
	var tp := P.global_position - r.position; tp.y = 0.; var facing := (-r.global_basis.z).dot(tp.normalized()); check("a patrol walks its road, then stops and watches you", walked > .8 and f.a > .95 and f.v < .05 and facing > .9, "%d in all; walked %.1f m, attention %.1f, facing %.2f" % [F.all.size(), walked, f.a, facing])
	P.yaw = r.rotation.y + PI; P.auto_in = Vector2(0, 1); await secs(2.5); P.auto_in = Vector2.ZERO; var gap := Vector2(P.global_position.x - r.position.x, P.global_position.z - r.position.z).length(); check("nobody walks through a warden", gap > .8, "stopped %.2f m from its middle" % gap)
	var lost := []; var U: GDScript = load("res://scripts/ui.gd"); for tl in m.tales: if not U.TALES.has(tl[0]): lost.append(tl[0])
	P.warp(Vector3(m.tales[0][1], W.height(m.tales[0][1], m.tales[0][2] + 1.9) + .2, m.tales[0][2] + 1.9)); await secs(.5); var seen: String = m.tale; m.ui.read(seen); await secs(.2); check("a stone by the first gate can be read", lost.is_empty() and seen == "gate" and m.ui.panels.has("book") and m.ui.panels.book.visible, "%d stones, without words: %s" % [m.tales.size(), lost]); m.ui.open("book"); await secs(.2)
	var vf: int = m.ga.spots.filter(func(s): return s.name == "fish_vile").size(); check("the second island's shores can be fished", vf >= 3, "%d shoals" % vf)
	P.warp(Vector3(1400, W.height(1400, -776) + .1, -776)); await secs(4.); var MO: Motion = m.motion; var a0 := []; var off := 0.
	for q in MO.weed: a0.append(q[0])
	await secs(2.); var moved := 0; for i in MO.weed.size(): var q0: Vector3 = a0[i]; var q1: Vector3 = MO.weed[i][0]; if q0.x != INF and q0.distance_to(q1) > 1.: moved += 1; off = maxf(off, absf(q1.y - W.height(q1.x, q1.z)))
	check("tumbleweeds roll along the ground", MO.weeds.visible and moved >= 8 and off < 2.4, "%d of %d moved, highest %.1f m" % [moved, MO.weed.size(), off])
	var L0: Vector3 = m.world.first("vl_throne").origin; P.warp(L0 + Vector3(0, 14.6, 0) + Vector3(-9., 0, 9.)); await secs(3.4); var up: float = F.lord_a; P.warp(L0 + Vector3(72, 2, -58)); await secs(5.5); check("the lord of the throne gathers himself, and falls apart again", up > .98 and F.lord_a < .05, "%.2f with you inside, %.2f without" % [up, F.lord_a])
	var F0: float = F.fire_a; P.warp(F.LAKE + Vector3(62, 6, 40)); await secs(5.6); up = F.fire_a; F.beat = .001; await secs(1.); var bt: float = F.beat; P.warp(F.LAKE + Vector3(300, 60, 0)); await secs(8.); check("the lord of the lake rises for a visitor, swings, and sinks again", F0 < .01 and up > .98 and bt > .1 and F.fire_a < .02, "%.2f up, stroke %.2f, then %.2f" % [up, bt, F.fire_a])
	for q in [["the Unmade Throne", Vector3(-5844, 0, 150), Vector3(.779, 0, -.627), 82., 60., 7.5], ["the Hall of the Everkiln", Vector3(-7004, 0, 700), Vector3(.481, 0, -.877), 88., 1.5, 5.]]:
		var s0: Vector3 = q[1] + q[2] * q[3]; P.warp(Vector3(s0.x, W.height(s0.x, s0.z) + .4, s0.z), atan2(q[2].x, q[2].z)); await secs(.6); var from := P.global_position; P.auto_in = Vector2(0, 1); var nr := 99.
		for i in 40:
			await secs(.4); if "--west" in OS.get_cmdline_user_args(): print("   %.1v" % P.global_position)
			nr = minf(nr, Vector2(P.global_position.x - q[1].x, P.global_position.z - q[1].z).length())
			if nr < 21.: break
		P.auto_in = Vector2.ZERO; check("walk into " + q[0], nr < 21. and P.global_position.y > (q[4] if q[4] > 9. else W.height(q[1].x, q[1].z) + q[4]), "%.1f m from the middle, %.1f m up, from %.1v" % [nr, P.global_position.y - W.height(q[1].x, q[1].z), from])
func breeze() -> void: # the wind once ran faster the longer one played, because a changing wind was multiplied by the time
	var wrong := []; var odd := RegEx.create_from_string("(wind(\\.\\w+)?\\s*\\*\\s*(TIME|t|clock)\\b)|((TIME|clock)\\s*\\*\\s*wind)")
	for f in DirAccess.get_files_at("res://shaders"): if f.ends_with(".gdshader") and odd.search(FileAccess.get_file_as_string("res://shaders/" + f)): wrong.append(f)
	for f in ["env.gd", "life.gd"]: if odd.search(FileAccess.get_file_as_string("res://scripts/" + f)): wrong.append(f)
	var was: float = m.env.ct; m.env.ct += 20000.; await frames(3); var gone := 0.; var time := 0.
	for i in 90: var g0: Vector4 = m.env.gale; await m.get_tree().process_frame; gone += Vector2(m.env.gale.x - g0.x, m.env.gale.y - g0.y).length() / maxf(m.env.cur[6], .01); time += m.get_process_delta_time()
	m.env.ct = was; check("the wind keeps its own pace, however long one plays", wrong.is_empty() and gone < 1.4 * time and gone > .6 * time, "%.2f of it %s" % [gone / time, wrong])
func ui_prompt(m_) -> String: return m_.ui.prompt.text
func bridge(P: Player, _W: World) -> void: # from end to end on a horse at its fastest, down one strand of the coil and up the other
	var L: Array = JSON.parse_string(FileAccess.get_file_as_string("res://world/span.json"))
	P.warp(Vector3(-562, 104.5, -800), PI / 2); P.set_mount("horse"); P.stage.horse = 3; await secs(.6); P.auto_in = Vector2(0, 1); var worst := 0.; var tb := 0.; var off := 0.; var at := 0
	while at < L.size() - 3 and tb < 420. and worst < 9.:
		await m.get_tree().process_frame; tb += minf(m.get_process_delta_time(), .05); var p := P.global_position
		while at < L.size() - 2 and Vector3(L[at + 1][0], L[at + 1][1], L[at + 1][2]).distance_squared_to(p) < Vector3(L[at][0], L[at][1], L[at][2]).distance_squared_to(p): at += 1
		var to: Array = L[mini(at + 2, L.size() - 1)]; P.yaw = atan2(p.x - to[0], p.z - to[2]); P.cyaw = P.yaw; worst = maxf(worst, L[at][1] - p.y); off = maxf(off, Vector2(L[at][0] - p.x, L[at][2] - p.z).length())
	P.auto_in = Vector2.ZERO; P.stage.horse = 0; P.set_mount(""); check("cross the Forsworn Span", at >= L.size() - 3 and worst < 9., "%.0f s, %d of %d points, lowest %.1f m under the line, widest %.1f m off it" % [tb, at, L.size(), worst, off])
	# and off it: the steps at the middle bring a swimmer back up
	P.warp(Vector3(-2588, -.5, -746)); await secs(1.); P.yaw = 0.; P.cyaw = 0.; P.auto_in = Vector2(0, 1); await secs(6.); P.auto_in = Vector2.ZERO; check("steps out of the sea at the Turning", P.global_position.y > 7.4, "y %.1f, z %.0f" % [P.global_position.y, P.global_position.z])

func hold(k: Key, down: bool) -> void: var e := InputEventKey.new(); e.physical_keycode = k; e.keycode = k; e.pressed = down; Input.parse_input_event(e)
func wide(P: Player, W: World) -> void: # the land made as you travel; wants a graphics card, so tools run it without --headless
	var L: Land = W.land; check("the wide world is there", L != null and L.ok and L.zones.size() >= 32)
	if not L.ok: return
	var dry := 0; for i in 512 * 512: if L.form[i * 4] > 0.: dry += 1
	check("as much dry land as Oklahoma (181,037 km2)", dry * 1.024 * 1.024 > 180000., "%d km2 above the sea" % (dry * 1.024 * 1.024))
	var sp := W.get_world_3d().direct_space_state; var worst := 0.; var n := 0
	for i in [0, 13, 6, 24]: # ground underfoot is the ground in the picture
		var z: Dictionary = L.zones[i]; m.journey(z.at[0], z.at[1]); await secs(1.2); var p := P.global_position
		for k in 25:
			var x := p.x + (k % 5 - 2) * 9.; var zz := p.z + (k / 5 - 2) * 9.; var hit := sp.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x, W.height(x, zz) + 60., zz), Vector3(x, W.height(x, zz) - 60., zz), 1)); if hit and hit.collider is not Node: pass
			if hit: var q: float = hit.position.y - W.height(x, zz); if q < 1.2 and absf(W.height(x + 1., zz) - W.height(x - 1., zz)) + absf(W.height(x, zz + 1.) - W.height(x, zz - 1.)) < 2.5: worst = maxf(worst, absf(q)); n += 1
	check("feet and eyes agree about the ground", n > 60 and worst < .9, "%d places, worst %.2f m" % [n, worst])
	var a: Dictionary = L.zones[0]; m.journey(a.at[0], a.at[1]); P.set_mount(""); await secs(1.); P.auto_in = Vector2(0, 1); await secs(1.); var wk: float = await speed_of(2.); P.auto_in = Vector2.ZERO
	check("walking there is walking", absf(wk - 6.) < .9 and absf(P.global_position.y - W.height(P.global_position.x, P.global_position.z)) < 1.2 and m.env.region == a.name, "%.2f m/s in %s" % [wk, m.env.region])
	await secs(1.); var things := 0; for c in L.wilds.tiles: things += L.wilds.tiles[c][3]
	check("something grows", things > 2000 and L.wilds.woods.size() > 100, "%d things, %d squares of far trees" % [things, L.wilds.woods.size()])
	# a tree is as solid as it looks
	var tree := -1; for c in L.wilds.tiles: for id in range(L.wilds.tiles[c][2], L.wilds.tiles[c][2] + L.wilds.tiles[c][3]): if tree < 0 and W.assets[W.inst_asset[id]].imp > 0 and absf(W.inst[id * 8] - P.global_position.x) < 200.: tree = id
	var tp := Vector3(W.inst[tree * 8], 0, W.inst[tree * 8 + 2]); P.warp(Vector3(tp.x, W.height(tp.x, tp.z + 5.) + .2, tp.z + 5.), 0.); await secs(.8); P.auto_in = Vector2(0, 1); await secs(1.6); P.auto_in = Vector2.ZERO
	check("trees stand in the way", P.global_position.z > tp.z + .2 or absf(P.global_position.x - tp.x) > .3, "%s, %.1f m short" % [W.assets[W.inst_asset[tree]].name, P.global_position.z - tp.z])
	# the windroad, and the ground sliding back under it
	m.journey(-22000., -100000.); P.set_mount("griffin"); P.warp(P.global_position + Vector3.UP * 700., 0.); P.auto_in = Vector2(0, 1); hold(KEY_SHIFT, true); var o0 := L.org; var jump := 0.; var last := P.global_position + Vector3(L.org.x, 0, L.org.y); var top := 0.; var low := 1e9; var cost := 0.; var costs := []; var t := 0.; var shifts := 0; var o1 := L.org; var d0 := .05; var old_ := 0.; var at_ := ""; var slow_ := 0; var atshift := 0.
	while t < 34.:
		await m.get_tree().process_frame; var d: float = minf(m.get_process_delta_time(), .05); t += d; var now := P.global_position + Vector3(L.org.x, 0, L.org.y); var gone := (now - last).length(); old_ = maxf(old_, gone - P.velocity.length() * d * 1.5); var j_ := gone - P.velocity.length() * maxf(d, d0) * 1.5; slow_ += int(d >= .05) # a step is as long as the frame before this one was
		if j_ > jump: jump = j_; at_ = "%.0f m in a step of %.0f ms, then %.0f ms%s" % [gone, d0 * 1000., d * 1000., ", as the middle moved" if L.org != o1 else ""]
		if L.org != o1: atshift = maxf(atshift, j_)
		d0 = d; last = now; top = maxf(top, P.velocity.length()); low = minf(low, P.global_position.y - W.height(P.global_position.x, P.global_position.z)); costs.append(L.spent); if L.spent > 4.: print("   slow frame %.1f ms: %s%s" % [L.spent, L.wilds.why, ", shifted" if L.org != o1 else ""])
		if L.org != o1: shifts += 1; o1 = L.org
	hold(KEY_SHIFT, false); costs.sort()
	check("the windroad carries at 900 m/s", top > 850., "%.0f m/s; edge to edge in %.0f minutes" % [top, 512000. / top / 60.])
	check("the middle of the world moves and nobody notices", shifts >= 1 and jump < 2., "%d shifts, worst jump %.1f m (%.1f at a shift; %.1f by the old sum; %s; %d frames of 50 ms or more), %d km gone" % [shifts, jump, atshift, old_, at_, slow_, (last - Vector3(-22000, last.y, -100000)).length() / 1000.])
	check("it keeps off the mountains", low > 20., "%.0f m at the lowest" % low)
	check("making land costs little", costs[int(costs.size() * .99)] < 3., "script %.2f ms on average, 99%% %.2f ms, worst %.2f ms" % [costs.reduce(func(x, y): return x + y) / costs.size(), costs[int(costs.size() * .99)], costs[-1]])
	P.auto_in = Vector2.ZERO; await secs(4.); check("and lets go", P.velocity.length() < 5. and P.road < 1.)
	var ends := true
	for q in [Vector2(1, 0), Vector2(0, -1)]: m.journey(q.x * 250000., q.y * 250000.); P.set_mount("griffin"); P.warp(P.global_position + Vector3.UP * 500., -PI / 2 if q.x else 0.); P.auto_in = Vector2(0, 1); hold(KEY_SHIFT, true); await secs(16.); hold(KEY_SHIFT, false); P.auto_in = Vector2.ZERO; var g: float = absf(P.global_position.x + L.org.x if q.x else P.global_position.z + L.org.y); if g > Land.HALF - 1500.: ends = false; print("   edge ", g)
	check("the world has an edge, 256 km out", ends)
	P.set_mount(""); m.ui.go(Vector2(-60, 160)); await secs(1.5); check("and home again", L.org == Vector2.ZERO and m.env.region == "Hearthwood" and absf(P.global_position.y - W.height(P.global_position.x, P.global_position.z)) < 2., m.env.region)
func places(P: Player, W: World) -> void: # what stands in the wide world; wants a graphics card too
	var L: Land = W.land
	# a town: built, lived in, on level ground, with a way through it
	var T: Dictionary = L.ways.towns.filter(func(q): return q.n == "Haywain")[0]; var al := Vector2(sin(T.a), cos(T.a)); m.journey(T.x + al.x * 60., T.q + al.y * 60., T.a); await secs(2.5); var tw: Towns = L.wilds.towns; var key := "t%d" % T.i
	check("a town stands where the chart says", tw.up.has(key) and tw.up[key].done and tw.up[key].n > 80 and L.town.get("n", "") == "Haywain", "%d things in Haywain" % (tw.up[key].n if tw.up.has(key) else 0))
	check("and people live in it", tw.up.has(key) and tw.up[key].people >= 0 and tw.souls(T, tw.up[key].plan)[1].size() > 20, "%d of them" % (tw.souls(T, tw.up[key].plan)[1].size() if tw.up.has(key) else 0))
	Letters.held.clear(); Letters.done = 0; Letters.stamps.clear(); var said := ""; for i in 40: if said == "": said = Letters.give(L, T)
	var let: Dictionary = Letters.held[0] if Letters.held.size() else {}; check("people ask you to carry letters", said.length() > 40 and let.size() == 4 and Letters.give(L, T) == "", said)
	var bk: Dictionary = L.ways.towns[int(let.to)]; m.journey(bk.x, bk.q + 15.); await secs(2.5); var ans: Array = m._abroad_talk("goodwife"); check("and somebody is glad to have them", ans[0] == let.who and Letters.done == 1 and Letters.held.is_empty() and m.ga.bag.size() > 0, "%s in %s: %s" % [ans[0], bk.n, ans[1]])
	m.journey(T.x + al.x * 60., T.q + al.y * 60., T.a); await secs(1.5)
	P.set_mount(""); var s0 := Vector2(P.global_position.x + L.org.x, P.global_position.z + L.org.y); P.yaw = T.a + PI; P.auto_in = Vector2(0, 1); await secs(4.); P.auto_in = Vector2.ZERO; var s1 := Vector2(P.global_position.x + L.org.x, P.global_position.z + L.org.y); check("the street is clear to walk", s0.distance_to(s1) > 17., "%.1f m in 4 s" % s0.distance_to(s1))
	check("ships are about", m.ships.air.size() > 200 and m.ships.up.size() > 0, "%d lines in the air, %d in sight" % [m.ships.air.size(), m.ships.up.size()])
	# a bridge holds you up over water
	var br := -1; for i in L.ways.pts.size() / 4 - 3: if L.ways.pts[i * 4 + 3] < 0. and L.ways.pts[i * 4 + 7] < 0. and L.ways.pts[i * 4 + 1] > 6. and absf(L.ways.pts[i * 4 + 5] - L.ways.pts[i * 4 + 1]) < 1.: br = i; break
	var bx: float = (L.ways.pts[br * 4] + L.ways.pts[br * 4 + 4]) * .5; var bz: float = (L.ways.pts[br * 4 + 2] + L.ways.pts[br * 4 + 6]) * .5; var by_: float = (L.ways.pts[br * 4 + 1] + L.ways.pts[br * 4 + 5]) * .5; m.journey(bx, bz); await secs(1.); P.warp(Vector3(bx - L.org.x, by_ + 1.5, bz - L.org.y)); await secs(1.5)
	check("a bridge holds you up", absf(P.global_position.y - by_) < 1.2 and P.global_position.y > W.height(P.global_position.x, P.global_position.z) + 1., "deck at %.1f, feet at %.1f, ground %.1f" % [by_, P.global_position.y, W.height(P.global_position.x, P.global_position.z)])
	# a wonder is found once, and remembered
	Finds.seen.clear(); var wi := 0; for i in Finds.all.size(): if Finds.all[i][0] == "giant": wi = i; break
	var wq: Array = Finds.all[wi]; m.journey(wq[2] + sin(wq[4]) * 34., wq[3] + cos(wq[4]) * 34.); await secs(5.5); check("wonders announce themselves", Finds.seen.has(wi) and m.ui.region.text == Finds.title(wi) and tw.up.has("w%d" % wi), m.ui.region.text)
	check("and stand on level ground", absf(W.height(wq[2] - L.org.x, wq[3] - L.org.y) - wq[5]) < .8, "%.2f m off" % absf(W.height(wq[2] - L.org.x, wq[3] - L.org.y) - wq[5])); Finds.seen.clear()
	var ru := Finds.rumour(T.x, T.q); check("rumour knows of one", ru.size() == 3 and ru[2] < 60000., "%s, %.0f km" % [ru[0], ru[2] / 1000.] if ru.size() else "")
	# herds
	var hk := {}; for i in [0, 4, 9, 13]: m.journey(L.zones[i].at[0] + 900., L.zones[i].at[1] + 900.); await secs(4.); for c in m.beasts.herds: if m.beasts.herds[c] != null: hk[m.beasts.herds[c].kind] = true
	check("herds graze", hk.size() >= 2, ", ".join(hk.keys()))
	await rides(P, W)
	await behind(P, W); await reap(P, W); await deal(P, W); await learn(P, W); await shelf(P, W); await homes(P, W)
	if "--places" in OS.get_cmdline_user_args(): return # the long fights have commands of their own
	await brawl(P, W); await duel(P, W); await delve(P, W); await dawn(P)
func pic(n: String) -> void: # PICS=folder keeps pictures of what the tests see
	if OS.has_environment("PICS"): await RenderingServer.frame_post_draw; m.get_viewport().get_texture().get_image().save_png(OS.get_environment("PICS") + "/" + n + ".png")
func reap(P: Player, W: World) -> void: # wood, stone and fish out in the wide world, far from anything laid out by hand
	var G: Gather = m.ga; m.journey(-48000., -52000.); P.set_mount(""); await secs(4.); var t0 := Time.get_ticks_usec(); var tree := -1; var ore := -1
	for c in W.land.wilds.tiles: for id in range(W.land.wilds.tiles[c][2], W.land.wilds.tiles[c][2] + W.land.wilds.tiles[c][3]):
		var g: String = W.assets[W.inst_asset[id]].g; if g == "wood" and tree < 0: tree = id
		if g == "ore" and ore < 0: ore = id
	for q in [[tree, "a tree in the wide world can be felled"], [ore, "and a vein of ore broken"]]:
		if q[0] < 0: check(q[1], false, "none in sight"); continue
		var o := Vector3(W.inst[q[0] * 8], 0, W.inst[q[0] * 8 + 2]); var had := 0; for k in G.bag: had += G.bag[k]
		P.warp(Vector3(o.x, W.height(o.x, o.z + 2.4) + .3, o.z + 2.4), 0.); await secs(.6); G.find(); t0 = Time.get_ticks_usec(); G.find(); var us := Time.get_ticks_usec() - t0; G.use(); await secs(8.); G.cancel(); var now := 0; for k in G.bag: now += G.bag[k]
		check(q[1], now > had, "%d to %d, the search takes %d us" % [had, now, us])
	var where := Vector2.INF
	for h in Finds.all: if h[0] == "harbour": where = Vector2(h[2], h[3]); break
	if where != Vector2.INF:
		m.journey(where.x, where.y); P.set_mount(""); await secs(3.); var p := P.global_position; var bank := Vector3.INF
		for r in range(4, 160, 4): for i in 24:
			if bank != Vector3.INF: break
			var a := i * TAU / 24.; var x := p.x + cos(a) * r; var z := p.z + sin(a) * r; if W.height(x, z) > .5 and W.height(x, z) < 5. and W.height(x + cos(a) * 14., z + sin(a) * 14.) < -1.2: bank = Vector3(x, W.height(x, z) + .3, z)
		if bank != Vector3.INF: P.warp(bank, 0.); await secs(1.8)
		G.find(); check("and there is something to catch off any shore", G.spot >= 0 and G.spot == G.roam, "%s" % [G.spots[G.roam].get("call", "") if G.roam >= 0 else "no shoal"])
func deal(P: Player, W: World) -> void: # what a smith, a cook and a merchant do for you
	var T: Trade = m.trade; var G: Gather = m.ga; var town: Dictionary = {}; for q in W.land.ways.towns: if q.main and q.way == "down": town = q; break
	m.journey(town.x, town.q); P.set_mount(""); await secs(3.); G.holster(); await secs(.1)
	Trade.bag.clear(); for q in [["Oak", 20], ["Birch", 6], ["Azure Geode", 9], ["Brook Trout", 6]]: Trade.bag[q[0]] = q[1]
	Trade.temper = {axe = 0, pick = 0, rod = 0}; Trade.coin = 0; T.open("smith", ["Smith", "Good steel wants patience."]); await secs(.2); var shown: bool = m.ui.panels.trade.visible; var e0 := Trade.edge("axe"); T.temper_("axe")
	check("a smith makes an axe better", shown and Trade.temper.axe == 1 and Trade.edge("axe") > e0 * 1.1 and Trade.have("wood") == 20 and Trade.have("ore") == 6, "%.2f times as fast, %d logs left" % [Trade.edge("axe"), Trade.have("wood")])
	T.temper_("axe"); T.temper_("axe"); check("and asks for more each time", Trade.temper.axe < 3, "%s wants %s" % [Trade.TEMPER[Trade.temper.axe], Trade.cost("axe")])
	T.role = "cook"; T.cook("speed"); check("a meal puts a spring in your step", Trade.fed("speed") > 1.19 and Trade.bag.get("Brook Trout", 0) == 4, "%d minutes of it" % (Trade.left / 60.))
	T.role = "merchant"; T.sell(); var c0 := Trade.coin; Trade.coin += 100; T.chart(); T.dip("Poppy"); check("a merchant buys, sells maps, and dyes cloth", c0 > 20 and Trade.maps.size() == 1 and Trade.dye == "Poppy" and Trade.coin == c0, "%d coins for it" % c0)
	m.ui.open(""); Trade.meal = ""; Trade.left = 0.; T.dip("Harbour Teal"); Trade.temper = {axe = 0, pick = 0, rod = 0}; Trade.maps.clear(); Trade.bag.clear()
func learn(P: Player, _W: World) -> void: # doing things makes you better at them, and it shows
	var had := Skills.xp; Skills.xp = {}; Skills.still = false; Letters.quiet = true; var a := Skills.lv("ride"); Skills.gain("ride", 700.); var b := Skills.lv("ride"); var up_ := true; for l in range(2, Skills.TOP + 1): up_ = up_ and Skills.need(l) > Skills.need(l - 1)
	check("skills grow by use", a == 1 and b == 10 and up_ and Skills.line("ride") == "horse and friends 4.5% faster", "riding %d to %d; the top takes %d" % [a, b, int(Skills.need(Skills.TOP))])
	Skills.xp = {}; m.skills.acc = {}; m.journey(-48000., -52000.); P.set_mount(""); await secs(2.5); P.auto_in = Vector2(0, 1); await secs(12.); P.auto_in = Vector2.ZERO; var got_: float = Skills.xp.get("wander", 0.) + m.skills.acc.get("wander", 0.); check("and walking teaches walking", got_ > 2., "%.1f in 12 s" % got_); Skills.still = true; Skills.xp = had
func duel(P: Player, W: World) -> void: # the last lamplighter, met on the road and told
	var R: Fray = m.fray; var X := W.land.ways.pts; var k := 312600 * 4; m.journey(X[k] + 30., X[k + 2]); P.set_mount(""); await secs(2.); var was := Keeper.freed; Keeper.freed = false; R.walk(P.global_position, 34.); await secs(1.5); var K := R.keeper
	if K == null: check("the lamplighter walks the roads", false, "no road near"); return
	var a := K.global_position; await secs(2.); check("the lamplighter walks the roads", a.distance_to(K.global_position) > 4. and absf(K.global_position.y - W.height(K.global_position.x, K.global_position.z)) < 1.5, "%.1f m in 2 s" % a.distance_to(K.global_position))
	var hp0 := R.hp; await secs(1.); check("and leaves you be until you strike him", K.state == "rounds" and R.hp == hp0); R.draw_arm(0); R.taken = 0.; R.bot = .9; K.strike(1., Vector3.ZERO, 0.); var t := 0.; var seen_ := {}; var low := 100.
	while t < 230. and R.down <= 0. and R.keeper == K and K.state != "peace": await secs(.2); t += .2; seen_[K.mv] = seen_.get(K.mv, 0) + (1 if K.state == "blow" else 0); low = minf(low, R.hp)
	var won: bool = is_instance_valid(K) and K.state == "peace"; check("he fights, and can be told that it is over", won or R.down > 0. or t > 100., "%s after %.0f s, %d harm taken, lowest %d; his blows %s; %d left of him" % ["told" if won else "the hero fell", t, int(R.taken), int(low), seen_, int(K.hp) if is_instance_valid(K) else 0]); R.bot = 0.; P.auto_in = Vector2.ZERO
	if won: await secs(17.5); check("and he goes home", R.keeper == null and Keeper.freed)
	else: await secs(maxf(R.down, 0.) + 2.)
	if R.keeper: R.keeper.queue_free(); R.keeper = null
	Keeper.freed = was; R.draw_arm(-1)
func delve(P: Player, W: World) -> void: # down the stairs, through five chambers, and out with something on your head
	var R: Fray = m.fray; var X: Deep = m.deep; var had: Dictionary = Wear.deeps.duplicate(); var own_: Dictionary = Wear.own.duplicate(); var was: Dictionary = Wear.on.duplicate(); m.ui.open("")
	for k in Deep.PLACES.size():
		var only := ""; for a in OS.get_cmdline_user_args(): if a.begins_with("--at="): only = a.substr(5)
		if only != "" and Deep.PLACES[k].id != only: continue # only one of them: --at=kiln
		var i := -1; for q in Finds.all.size(): if Finds.all[q][0] == "deep" and int(Finds.all[q][1]) == k and i < 0: i = q
		var D: Array = Finds.all[i]; var P_: Dictionary = Deep.PLACES[k]; var f := Vector2(0, 14.).rotated(-D[4]); m.journey(D[2] + f.x, D[3] + f.y, D[4]); await secs(3.); P.auto_in = Vector2(0, 1); P.yaw = D[4]; P.cyaw = P.yaw; var t := 0.
		while X.seek(P.global_position) != "Go down" and t < 6.: await secs(.1); t += .1
		P.auto_in = Vector2.ZERO; check("there is a way down to %s" % P_.name, t < 6., "%.1f s from the grass" % t); await pic("deep%d" % k)
		if t >= 6.: X.stair = i
		X.enter(X.stair); await secs(3.5); check("and it leads there", X.at == k and absf(P.global_position.y - Deep.UP) < 1.5 and P.is_on_floor()); if X.at != k: continue
		R.hp = 100.; R.sips = 3; R.glow = 0.; R.draw_arm(k % 3); R.taken = 0.; R.by = {}; Skills.xp.blade = [0., 4000., 16000., 6000., 12000., 20000.][k]; var falls := 0; var log_ := []
		for c in 5:
			t = 0.; var limit := 140. if c < 4 else 200.; var to := X.room.position + X.mid(c)
			while c and t < 14. and Vector2(X.room.position.x + X.marks["gate%d" % c][0].x - P.global_position.x, X.room.position.z + X.marks["gate%d" % c][0].z - 2. - P.global_position.z).length() > 1.5: var g: Vector3 = X.room.position + X.marks["gate%d" % c][0] + Vector3(0, 0, -2.); P.yaw = atan2(-(g.x - P.global_position.x), -(g.z - P.global_position.z)); P.cyaw = P.yaw; P.auto_in = Vector2(0, 1); await secs(.1); t += .1
			t = 0.
			var was_ := P.global_position; var shy := 0.; var way_ := 1.
			while t < 40. and Vector2(to.x - P.global_position.x, to.z - P.global_position.z).length() > 9.:
				P.yaw = atan2(-(to.x - P.global_position.x), -(to.z - P.global_position.z)); P.cyaw = P.yaw; P.auto_in = Vector2(way_, .25).normalized() if shy > 0. else Vector2(0, 1); await secs(.1); t += .1; shy -= .1
				if P.global_position.distance_to(was_) < .12 and shy <= 0.: way_ = -way_; shy = 1.4 # round the corner, one way and then the other
				was_ = P.global_position
			var walked := t < 40.; if not walked: print("    stuck at ", P.global_position - X.room.position, " on the way to ", X.mid(c))
			if not walked: P.warp(to + Vector3(0, .5, 11), 0.)
			P.auto_in = Vector2.ZERO; t = 0.; var n: int = R.camps[X.key_(c)].foes.size() if R.camps.has(X.key_(c)) else 0; R.bot = .85; var down_ := false
			while t < limit and (X.open == c and not X.won): 
				await secs(.2); t += .2
				if R.down > 0. and not down_: down_ = true; falls += 1
				if R.down <= 0.: down_ = false
				if falls > 3: break
			R.bot = 0.; P.auto_in = Vector2.ZERO; log_.append("%d in %.0f s%s" % [n, t, ("" if walked else " (not reached on foot)") + ("" if X.open > c or X.won else " left " + str(R.camps[X.key_(c)].foes.map(func(z): return [z.kind, z.state, int(z.hp), z.global_position.distance_to(P.global_position)]) if R.camps.has(X.key_(c)) else []))]); print("    room %d: %s; hero at %s, %d falls" % [c + 1, log_[-1], P.global_position - X.room.position, falls]); if X.open == c and not X.won: break
			await secs(3.4)
		check("its five chambers can be fought through", X.won, "%s; %d falls, %d harm %s" % [", ".join(log_), falls, int(R.taken), str(R.by)]); await pic("deepend%d" % k)
		if X.won: P.warp(X.room.position + X.marks.prize[0] + Vector3(0, .4, 3.), 0.); await secs(1.); X.act(); await secs(.5); check("and there is a prize", Wear.deeps.has(P_.id) and X.prize == null)
		R.draw_arm(-1); R.hp = 100.; if X.at >= 0: P.warp(X.room.position + Vector3(0, .4, 1.5), 0.); await secs(.5); X.act(); await secs(2.6)
		check("and a way up again", X.at < 0 and P.global_position.y < 1500. and m.env.beyond.is_empty() and R.pit == null)
	Wear.deeps = had; Wear.own = own_; Wear.on = was; m.wear.dress()
func perch_all(P: Player, W: World) -> void: # not a test: finds where the landmark of every country stands, for world/seats.json. Delete that file first
	var out := []
	for i in W.land.zones.size():
		var z: Dictionary = W.land.zones[i]; m.journey(z.at[0], z.at[1]); P.set_mount("griffin"); await secs(1.2); if not W.land.reads(z.at[0], z.at[1], 700.): await secs(4.)
		var q: Array = z.mark[0]; var b: AABB = W.lib[q[0]].mesh.get_aabb(); var room := clampf(maxf(b.size.x, b.size.z) * .5 * q[1], 14., 60.); var s: Vector2 = W.land.wilds.seat(z.at[0], z.at[1], room)
		if W.land.height(s.x - W.land.org.x, s.y - W.land.org.y) < 4.: # its heart is under water: the nearest low shore
			for j in 900:
				var c := Vector2(z.at[0], z.at[1]) + Vector2.from_angle(j * 2.39996) * sqrt(float(j)) * 420.; var h: float = W.land.broad(c.x, c.y)[0]
				if W.land.wilds.zone_of(c.x, c.y) == i and h > 26. and h < 90. and j % 7 == 0: m.journey(c.x, c.y); await secs(2.5); s = W.land.wilds.seat(c.x, c.y, room); if W.land.height(s.x - W.land.org.x, s.y - W.land.org.y) > 5.: break
		var y := 0.; for k in 9: y += W.land.height(s.x + (k % 3 - 1) * room * .6 - W.land.org.x, s.y + (k / 3 - 1) * room * .6 - W.land.org.y) / 9.
		out.append([i, s.x, s.y, snappedf(y, .01), snappedf(room, .1)]); print("    ", z.name, "  ", out[-1])
	var f := FileAccess.open("res://world/seats.json", FileAccess.WRITE); f.store_string(JSON.stringify(out)); f.close(); print("PASS seats for %d countries" % out.size())
func brawl(P: Player, W: World) -> void: # the Unlit stand round a dead lamp; put them out and it burns
	var R: Fray = m.fray; R.lit = {}; R.hard = true; var won := 0; var fell := 0; var n := 0; var spent := 0.; var hurt_ := 0.
	for zi in [0, 9, 28, 3, 21]:
		var z: Dictionary = W.land.zones[zi]; var key := Vector2i(1 << 20, 0); m.journey(z.at[0], z.at[1]); P.set_mount(""); await secs(1.5)
		for ring_ in 5:
			for k in W.land.wilds.sites: if key.x == 1 << 20 and W.land.wilds.sites[k].size() and R.stands(k): key = k
			if key.x < 1 << 20: break
			m.journey(z.at[0] + [5000., -5000., 0., 0., 7000.][ring_], z.at[1] + [0., 0., 5000., -5000., 7000.][ring_]); await secs(1.5)
		if key.x == 1 << 20: print("    %s: no camp" % z.name); continue
		n += 1; var s: Array = W.land.wilds.sites[key]; m.journey(s[4].x + 30., s[4].y + 30.); P.set_mount(""); R.look = 0.; await secs(1.); if not R.camps.has(key): print("    %s: not pitched" % z.name); continue
		var c: Dictionary = R.camps[key]; var out: Vector2 = (c.mid - s[4]).normalized() * 16.; m.journey(c.mid.x + out.x, c.mid.y + out.y); P.set_mount(""); R.hp = 100.; R.sips = 3; R.glow = 0.; R.draw_arm(n % 3); R.bot = .6; R.taken = 0.; var t := 0.; var many: int = c.foes.size(); var who: Array = c.foes.map(func(f): return f.kind)
		while t < 60. and R.down <= 0. and not c.lit:
			await secs(.25); t += .25
		if c.lit: won += 1
		if R.down > 0.: fell += 1
		spent += t; print("   ", "%s %s with %s: %s in %.0f s, %d harm taken" % [z.name, who, Fray.ARMS[n % 3].name, "lit" if c.lit else "fell" if R.down > 0. else "still at it, %d of %d left" % [c.foes.size(), many], t, int(R.taken)]); hurt_ += R.taken; R.bot = 0.; P.auto_in = Vector2.ZERO; await secs(2.5 if R.down <= 0. else R.down + 1.5)
	check("the Unlit stand round dead lamps, and can be put out", n >= 4 and won >= 2 and won + fell >= n - 1 and hurt_ > 40., "%d camps, %d lit, %d falls, %.0f s each" % [n, won, fell, spent / maxi(n, 1)])
	check("and a hero who falls gets up in the next town", R.down <= 0. and not P.busy and P.tool_state != "down" and R.hp > 0., "%d health" % int(R.hp)); R.draw_arm(-1); R.hard = false; R.lit = {}; for k in R.camps.keys(): R.strike_camp(k)
func behind(P: Player, W: World) -> void: # through a door that stands alone in a field, and what is on the other side
	var E: Elsewhere = m.behind; var had: Dictionary = Letters.gifts.duplicate(); Letters.gifts.clear(); m.ui.open(""); var i := -1
	for q in Finds.all.size(): if Finds.all[q][0] == "door" and i < 0: i = q
	var D: Array = Finds.all[i]; var f := Vector2(0, 11.).rotated(-D[4]); m.journey(D[2] + f.x, D[3] + f.y, 0.); await secs(2.5); var o: Vector2 = W.land.org; P.yaw = atan2(-(D[2] - o.x - P.global_position.x), -(D[3] - o.y - P.global_position.z)); P.cyaw = P.yaw
	P.auto_in = Vector2(0, 1); var t := 0.
	while E.seek(P.global_position) != "Go through" and t < 6.: await secs(.1); t += .1
	P.auto_in = Vector2.ZERO; var s0: Vector3 = P.global_position + Vector3(o.x, 0, o.y); check("a door in a field says go through", t < 6., "%.1f s from the grass" % t); await pic("door0"); if t >= 6.: Letters.gifts = had; return
	E.act(); await secs(2.6); check("and leads somewhere", E.at >= 0 and absf(P.global_position.y - Elsewhere.UP) < 3. and P.is_on_floor(), Elsewhere.PLACES[maxi(E.at, 0)][1]); await pic("door1")
	var to: Vector3 = E.room.position + E.gift_at; t = 0.
	while E.gift and P.global_position.distance_to(to) > 3. and t < 14.: P.yaw = atan2(-(to.x - P.global_position.x), -(to.z - P.global_position.z)); P.cyaw = P.yaw; P.auto_in = Vector2(0, 1); await secs(.1); t += .1
	P.auto_in = Vector2.ZERO; await pic("door2"); E.act(); await secs(.4); check("there is something to take home", Letters.gifts.size() == 1, "%s, after a walk of %.0f s" % [str(Letters.gifts.keys()), t])
	P.warp(E.room.position + Vector3(0, .5, 27.5), PI); await secs(.4); E.act(); await secs(2.4); var s1: Vector3 = P.global_position + Vector3(W.land.org.x, 0, W.land.org.y); check("and the same door leads home", E.at < 0 and s1.distance_to(s0) < 3. and P.cam.far > 50000. and m.env.beyond.is_empty(), "%.1f m from where we went in" % s1.distance_to(s0)); await pic("door3"); Letters.gifts = had
func _shapes(W: World) -> void: # is every animal and every figure the shape it was made? (people.bin and beasts.bin share a reader; one of them was once left in an older form and came out as splinters)
	var bad := []; var n := 0; var B: Beasts = m.beasts
	for k in B.kinds:
		for l in B.kinds[k].mm.size(): var q: AABB = (B.kinds[k].mm[l].multimesh as MultiMesh).mesh.get_aabb(); var t: float = B.kinds[k].tall; n += 1; if absf(q.end.y - t) > t * .12 or q.position.y < -t * .2 or maxf(q.size.x, q.size.z) > t * 4.: bad.append("%s %s" % [k, q])
	for i in W.folk.mms.size():
		for l in 2: var q: AABB = (W.folk.mms[i][l].multimesh as MultiMesh).mesh.get_aabb(); n += 1; if q.end.y < 1.1 or q.end.y > 2.7 or q.position.y < -.2 or maxf(q.size.x, q.size.z) > 2.6: bad.append("%s %s" % [W.folk.names[i], q])
	check("every animal and every figure has its own shape", bad.is_empty() and n > 60, "%d meshes%s" % [n, "" if bad.is_empty() else ": " + str(bad.slice(0, 4))])
func rides(P: Player, W: World) -> void: # animals that come to look at you, and one that does not notice
	_shapes(W)
	var L: Land = W.land; var B: Beasts = m.beasts; var got_ := ""; m.env.hour = 16.; m.env.speed = 0.; Letters.friends.clear(); Letters.steed = ""; m.ui.open("")
	for i in range(L.zones.size()): # until something rideable grazes near
		m.journey(L.zones[i].at[0] + 700., L.zones[i].at[1] + 900.); await secs(2.5)
		if OS.has_environment("HERDS"): print(L.zones[i].name, " ", B.herds.values().filter(func(q): return q != null).map(func(q): return q.kind))
		for c in B.herds: if B.herds[c] != null and Beasts.STEEDS.has(B.herds[c].kind) and got_ == "" and range(9).all(func(q): return absf(L.height(B.herds[c].x - L.org.x + q * 4., B.herds[c].z - L.org.y + q) - L.height(B.herds[c].x - L.org.x, B.herds[c].z - L.org.y)) < 3.):
			var H: Dictionary = B.herds[c]; got_ = H.kind; m.journey(H.x + 34., H.z + 8.); P.set_mount("")
		if got_ != "": break
	await secs(2.); var t := 0.
	while t < 40. and B.friend(P.global_position).is_empty(): await secs(.5); t += .5
	var pal := B.friend(P.global_position); check("stand still and one comes to look", pal.size() == 2, "a %s, after %.0f s" % [got_, t]); if pal.size(): P.yaw = atan2(-(pal[1].x - L.org.x - P.global_position.x), -(pal[1].z - L.org.y - P.global_position.z)) + .5; P.cyaw = P.yaw + .4
	await secs(1.); await pic("ride0"); m.befriend(); await secs(.6); var p0 := P.global_position; P.auto_in = Vector2(0, 1); await secs(2.2); P.cyaw = P.yaw + 1.1; await secs(.4); await pic("ride1"); check("and carries you", P.mount == "horse" and P.steed == got_ and B.mine.size() == 6 and P.global_position.distance_to(p0) > 12., "%.0f m" % P.global_position.distance_to(p0)); P.auto_in = Vector2.ZERO; await secs(.5)
	P.set_mount(""); await secs(.3); check("and goes when you get down", B.mine.is_empty()); P.set_mount("horse"); await secs(.3); check("and comes when called", P.steed == got_); P.set_mount("")
	var at := []
	for i in [0, 9, 14, 2, 5]:
		m.journey(L.zones[i].at[0], L.zones[i].at[1]); await secs(1.)
		for q in B.giants: if int(B.giants[q]) >= 2: var s := B.stride(q, 0); if L.reads(s[0], s[1], 60.) or true: var y := L.broad(s[0], s[1]); if y[0] > 6.: at = [q, 0]; break
		if at.size(): break
	if at.is_empty(): check("a hillwalker can be climbed", false, "none about"); return
	var s := B.stride(at[0], 0); m.journey(s[0], s[1] + 6.); await secs(1.5); m.climb(); await secs(1.); var a := P.global_position + Vector3(L.org.x, 0, L.org.y); P.cyaw = P.yaw + .7; P.cpitch = -.16; P.zoom_t = 9.; await secs(2.); await pic("climb0"); var b := P.global_position + Vector3(L.org.x, 0, L.org.y)
	check("a hillwalker can be climbed", P.perch.size() == 5 and P.global_position.y - W.height(P.global_position.x, P.global_position.z) > 11., "%.1f m up" % (P.global_position.y - W.height(P.global_position.x, P.global_position.z))); check("and takes you with it", a.distance_to(b) > 2.5, "%.1f m in 2 s" % a.distance_to(b))
	P.zoom_t = 26.; P.cpitch = -.3; await secs(2.); await pic("climb1"); P.jump(); await secs(1.); check("and lets you jump down", P.perch.is_empty() and not P.on_g); P.zoom_t = 6.
## a tool, not a check: --clear=x,z;x,z finds level, dry, empty ground near each place, for a fight
func clear(P: Player, W: World, q: String) -> void:
	var sh := SphereShape3D.new(); sh.radius = 1.6; var pq := PhysicsShapeQueryParameters3D.new(); pq.shape = sh; pq.exclude = [P.get_rid()]; P.set_process(false); P.set_physics_process(false)
	for s in q.split(";"):
		var c := Vector2(float(s.split(",")[0]), float(s.split(",")[1])); if c.length() > 21000.: m.journey(c.x, c.y); await secs(9.); c -= W.land.org
		P.warp(Vector3(c.x, W.height(c.x, c.y) + 1., c.y)); await secs(3.); var best := []
		for i in range(-12, 13): for j in range(-12, 13):
			var p := c + Vector2(i, j) * 10.; var y := W.height(p.x, p.y); if y < 2.5: continue
			var rough := 0.; var full := 0
			for k in 21:
				var e := p + (Vector2.from_angle(k * TAU / 7.) * (5. + 5. * (k / 7)) if true else p); var h := W.height(e.x, e.y); rough = maxf(rough, absf(h - y)); pq.transform = Transform3D(Basis(), Vector3(e.x, maxf(h, y) + 2.6, e.y)); full += int(m.get_world_3d().direct_space_state.intersect_shape(pq, 1).size() > 0)
			best.append([rough + full * 1.2 + p.distance_to(c) * .015, p + W.land.org, y, rough, full])
		best.sort_custom(func(a, b): return a[0] < b[0]); print("clear ", c, "  ", best.slice(0, 3))
## the wardrobe, the book, and what the world shows for a lamp
func shelf(P: Player, W: World) -> void:
	var bad_ := []; var was := Wear.on.duplicate()
	for id: String in Wear.ALL:
		Wear.on = Wear.BARE.duplicate(); Wear.on[id[0]] = id; m.wear.dress(); if not Wear.has(id) or m.wear.nodes.size() < (2 if id[0] in ["s", "g", "l"] else 1) or m.wear.nodes[0].get_child_count() == 0: bad_.append(id)
	Wear.on = was; m.wear.dress(); check("every hat, back and shoulder can be worn", bad_.is_empty(), "%d of them%s" % [Wear.ALL.size(), "" if bad_.is_empty() else ": not " + str(bad_)])
	var lost := []
	for n: String in Pets.ALL: if not Pets.has(n) or not ResourceLoader.exists("res://textures/skills/pet_%s.png" % n): lost.append(n)
	for n: String in Armoury.ALL: if not Armoury.has(n) or not ResourceLoader.exists("res://textures/skills/arm_%s.png" % n): lost.append(n)
	for n: String in Stable.ALL: if not Stable.has(n) or not Stable.AT.has(n) or not ResourceLoader.exists("res://textures/skills/mount_%s.png" % n): lost.append(n)
	check("every companion, weapon and mount has a body and a picture", lost.is_empty(), str(lost) if lost.size() else "%d, %d and %d" % [Pets.ALL.size(), Armoury.ALL.size(), Stable.ALL.size()])
	var rode := []
	for n: String in Stable.ALL: # each is called, sat on, and goes
		var c_: String = Stable.ALL[n][2]; var o_: String = Stable.on.get(c_, ""); Stable.on[c_] = n; P.set_mount(""); await frames(2); P.set_mount(c_); await secs(.3); if P.mount != c_ or P.stable.id != n: rode.append(n)
		P.set_mount(""); Stable.on[c_] = o_
	check("every mount can be ridden", rode.is_empty(), str(rode))
	m.ui.open("wear"); await frames(3); var a: int = m.wear.box.get_child_count(); m.ui.open("book_"); await frames(3); var b: int = m.book.box.get_child_count(); check("the wardrobe and the book open", a > 4 and b > 15 and m.ui.panels.book_.visible, "%d and %d lines" % [a, b]); m.ui.open("")
	var l := Fray.lit; Fray.lit = {Vector2i(1, 1): [500., 300., 20.], Vector2i(1, 2): [9000., 300., 20.]}; await frames(3); var n: int = m.book.pil.multimesh.instance_count; var x: float = m.book.pil.multimesh.get_instance_transform(0).origin.x + W.land.org.x; Fray.lit = l; await frames(2)
	check("a lit lamp shows as a pillar of light", n == 2 and absf(x - 500.) < 1.)
	var R: Fray = m.fray; R.hp = 30.; R.sips = 2; P.set_mount(""); R.draw_arm(0); await secs(.3); R.sip(); await secs(1.2); check("a drink from the flask heals", R.hp > 70. and R.sips == 1, "%d health, %d left" % [R.hp, R.sips]); R.draw_arm(-1); R.hp = 100.; R.sips = 3
func dawn(P: Player) -> void: # everything in the book is done: go and look at the sea, and what comes out of it
	P.set_mount(""); P.warp(Vector3(-2588, 9., -790)); await secs(2.); m.fray.calm = 9.; FirstLamp.risen = false; m.book.over = true; m.book.due = true; var t := 0.
	while not m.tour.on and t < 12.: await m.get_tree().process_frame; t += m.get_process_delta_time()
	check("the end begins when you stand by the sea", m.tour.on and FirstLamp.risen and not m.book.due, "after %.1f s" % t); t = 0.; var top := 0.
	while m.tour.on and t < 240.: await m.get_tree().process_frame; t += m.get_process_delta_time(); top = maxf(top, m.lamp.fire)
	await secs(1.); check("the First Lamp has risen and burns", m.lamp.up >= 1. and m.lamp.fire >= 1. and m.lamp.visible and top > .9 and not m.pl.cam_free and not m.pl.busy, "a film of %.0f s" % t)
	var a := deg_to_rad(200.); P.warp(Vector3(FirstLamp.AT.x + 92. * sin(a), 66., FirstLamp.AT.y + 92. * cos(a))); await secs(3.); var y := P.global_position.y; check("one can stand on its gallery", absf(y - 62.) < 1.5 and P.on_g, "y %.1f" % y)
	P.yaw = a + PI / 2.; P.cyaw = P.yaw; var p0 := P.global_position; P.auto_in = Vector2(0, 1); await secs(2.); P.auto_in = Vector2.ZERO; check("and walk about on it", P.global_position.distance_to(p0) > 3. and P.global_position.y > 60., "%.1f m" % P.global_position.distance_to(p0)); FirstLamp.risen = false; m.book.over = false
func citysit(_p: Player, W: World) -> void: # not a test: works out how high everything in the great towns stands, on the finest land there is, and writes it into world/cities.bin. A house has its door level with the street, and its footing reaches down the slope
	var L: Land = W.land; var T: Towns = L.wilds.towns; var js: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://world/cities.json")); var B := FileAccess.get_file_as_bytes("res://world/cities.bin").to_float32_array(); var gone := 0; var set_ := 0; var low := 0
	for c: Dictionary in js.towns:
		m.journey(c.x, c.z); await secs(1.); var s := 0.; var R: float = c.r + 40.
		while s < 30. and (not L.got.has(0) or [Vector2(R, R), Vector2(-R, R), Vector2(R, -R), Vector2(-R, -R)].any(func(v): return is_nan(Land.hat({0: L.got[0]}, c.x + v.x, c.z + v.y)))): await m.get_tree().process_frame; s += m.get_process_delta_time()
		await secs(1.5); var g := {0: L.got[0]}; var n := 0
		for p: Array in c.parts:
			for i in int(p[3]):
				var o := (int(p[2]) + i) * 9; var k := int(B[o]); if k < 0: continue
				var nm: String = js.names[k]; if B[o + 8] > -9000. and nm.ends_with("_mark") or nm in Towns.LEANS: continue
				var b: AABB = T.size[nm]; var x := B[o + 1]; var z := B[o + 2]; var a := B[o + 3]; var q := B[o + 4]; var lo := 1e9; var hi := -1e9; var at := func(u: float, v: float) -> float: return Land.hat(g, x + cos(a) * u * q + sin(a) * v * q, z - sin(a) * u * q + cos(a) * v * q)
				for u in 5: for v in 5:
					if u % 4 and v % 4 and u != 2: continue
					var y: float = at.call(lerpf(b.position.x, b.end.x, .06 + .22 * u), lerpf(b.position.z, b.end.z, .06 + .22 * v)); lo = minf(lo, y); hi = maxf(hi, y)
				var h := lo - B[o + 5]
				if Home.lived(nm):
					var front: float = at.call(b.get_center().x, b.end.z + .9); var deep := -b.position.y * q - .15; h = minf(front + .02, lo + deep)
					if h < front - .7 or hi > h + 4.6: B[o] = -1.; gone += 1; continue
					if h < front - .2: low += 1
				if is_nan(h): continue
				B[o + 8] = h; B[o + 5] = 0.; set_ += 1; n += 1
		print("sat %s: %d of them in %.0f s" % [L.ways.towns[int(c.i)].n, n, s])
	var f := FileAccess.open("res://world/cities.bin", FileAccess.WRITE); f.store_buffer(B.to_byte_array()); f.close(); print("sat all: %d pieces, %d taken away where it is too steep, %d doorsteps a little low" % [set_, gone, low])
func cities(P: Player, W: World) -> void: # the quarters round the old towns: everything stands, on the ground, with people in the streets, a way through and doors that open
	var L: Land = W.land; var H: Home = m.home; var T: Towns = L.wilds.towns; var seen := {}; var lost := []; var inside := 0; var told := []; Letters.quiet = true; m.ui.open("")
	for t: Dictionary in L.ways.towns:
		if not Surrounds.city.has(int(t.i)) or seen.has(t.way) or Array(OS.get_cmdline_user_args()).any(func(a_): return a_.begins_with("--way=") and a_ != "--way=" + t.way): continue
		seen[t.way] = true; var C: Dictionary = Surrounds.city[int(t.i)]; m.journey(t.x + C.r * .5, t.q); var s := 0.; await secs(.5)
		while s < 40. and (T.todo.size() or W.stream_q.size() > 4): await m.get_tree().process_frame; s += m.get_process_delta_time()
		await secs(2.); var parts := 0; var near := 0; var hang := []; var houses := []
		for k: String in T.up:
			var u: Dictionary = T.up[k]; if not u.has("quarter") or u.quarter != int(t.i): continue
			parts += 1
			for q: Array in u.items: if Home.lived(q[0]): houses.append(q)
			for id in range(u.at, u.at + u.n):
				var nm: String = W.assets[W.inst_asset[id]].name; if not Home.lived(nm): continue
				var o := id * 8; var x0 := W.inst[o]; var z0 := W.inst[o + 2]; var k_ := W.inst[o + 7]; if Vector2(x0 - P.global_position.x, z0 - P.global_position.z).length() > 560.: continue
				var b: AABB = T.size[nm]; var tf := W.xform(id); var lo := 1e9; near += 1
				for c in 4: var v: Vector3 = tf * Vector3(b.position.x if c & 1 else b.end.x, 0, b.position.z if c & 2 else b.end.z); lo = minf(lo, W.height(v.x, v.z))
				var foot: float = W.inst[o + 1] + b.position.y * k_; if foot > lo + .12: hang.append([snappedf(foot - lo, .1), nm, roundi(x0 + L.org.x), roundi(z0 + L.org.y)])
		hang.sort_custom(func(x, y): return x[0] > y[0]); var who := 0
		for b_: Array in m.people.blocks.slice(m.people.blocks.size() - People.GS): for i: int in b_[3]: if Vector2(m.people.spot(i).x - P.global_position.x, m.people.spot(i).z - P.global_position.z).length() < 160.: who += 1
		houses.sort_custom(func(x, y): return Vector2(x[1] - t.x - C.r * .5, x[2] - t.q).length() < Vector2(y[1] - t.x - C.r * .5, y[2] - t.q).length()); var tried := {}
		for q: Array in houses.slice(0, 120):
			if tried.has(q[0]) or tried.size() > 3: continue
			tried[q[0]] = true; var a: float = q[3]; var e: float = T.size[q[0]].end.z * q[4] + 1.3; var p := Vector3(float(q[1]) + sin(a) * e - L.org.x, 0, float(q[2]) + cos(a) * e - L.org.y); p.y = W.height(p.x, p.z) + 1.; P.set_mount(""); P.warp(p, a); await secs(.8)
			if not H.seek(P.global_position).begins_with("Go in"): lost.append("%s: no way in (%.1v off)" % [q[0], P.global_position - p]); continue
			H.act(); await secs(2.); if H.at == "" or absf(P.global_position.y - Home.HIGH) > 1.: lost.append("%s: not inside" % q[0])
			else: inside += 1
			if H.at != "": H.leave(true); await secs(.5)
		told.append("%s: %d parts in %.0f s, %d houses, %d of the %d nearer ones hang %s, %d people" % [t.n, parts, s, houses.size(), hang.size(), near, str(hang.slice(0, 4)), who]); print("city ", told[-1]); if who < (20 if houses.size() > 1000 else 5): lost.append("%s: only %d people" % [t.n, who])
		if parts < 3: lost.append("%s: only %d parts stand" % [t.n, parts])
		if hang.size() > houses.size() * .04 + 3: lost.append("%s: %d houses hang in the air" % [t.n, hang.size()])
	check("the great towns stand, are lived in and open their doors", lost.is_empty() and inside >= 2 * seen.size(), "%d doors in %d towns%s" % [inside, seen.size(), "" if lost.is_empty() else "; " + str(lost)])
func _tread(P: Player, W: World, pts: Array, name_: String) -> String: # on foot from point to point (true metres); what stopped us, if anything
	var L: Land = W.land; var far_ := 0
	for i in pts.size():
		var v := Vector3(pts[i][0] - L.org.x, pts[i][1], pts[i][2] - L.org.y); var s := 0.; var side := 0.; var was := P.global_position; var from := was.y; var stuck := 0.
		while Vector2(P.global_position.x - v.x, P.global_position.z - v.z).length() > 1.2:
			var to := v - P.global_position; P.yaw = atan2(-to.x, -to.z) + side; P.auto_in = Vector2(0, 1); await m.get_tree().physics_frame; var d := 1. / Engine.physics_ticks_per_second; s += d; stuck += d
			if stuck > 1.: side = 0. if P.global_position.distance_to(was) > 1.5 else (.9 if side <= 0. else -.9); was = P.global_position; stuck = 0.
			if P.global_position.y < minf(v.y, from) - 6. or s > 30.: 
				P.auto_in = Vector2.ZERO; var hits := ""
				for k in P.get_slide_collision_count(): var c := P.get_slide_collision(k); hits += " against %.1v at %.1v;" % [c.get_normal(), c.get_position() - P.global_position]
				return "%s: at point %d of %d %s (%.1v from it)%s" % [name_, i, pts.size(), "fell" if s <= 30. else "got stuck", P.global_position - v, hits]
		far_ = i
	P.auto_in = Vector2.ZERO; return ""
func realms(P: Player, W: World) -> void: # the realms: all of each stands soon after we come, it is known by name, and the ways up can be walked
	var L: Land = W.land; var R: Realms = m.realms; var lost := []; Letters.quiet = true; m.ui.open(""); var n := 0
	for i in Realms.at.size():
		var q: Dictionary = Realms.at[i]; if Array(OS.get_cmdline_user_args()).any(func(a_): return a_.begins_with("--only=") and a_ != "--only=" + q.id): continue
		n += 1; m.journey(q.x + sin(q.yaw) * (q.room + 60.), q.z + cos(q.yaw) * (q.room + 60.), q.yaw); var s := 0.
		while s < 40. and (R.R.is_empty() or R.R[i] == null or L.wilds.towns.todo.size() or W.stream_q.size() > 4): await m.get_tree().process_frame; s += m.get_process_delta_time()
		await secs(4.); var near := 0; var body := 0; for p: Array in R.R[i].put: near += int(p[1] != null)
		for p: Dictionary in q.parts: body += p.put.size()
		if near == 0: lost.append(q.id + ": nothing near")
		if not range(Finds.all.size()).any(func(k): return Finds.all[k][0] == "realm" and int(Finds.all[k][1]) == i and Finds.seen.has(k)): lost.append(q.id + ": not told where we are")
		var way: Array = q.walk
		var why := ""
		if way.size():
			P.set_mount(""); P.warp(Vector3(way[0][0] - L.org.x, way[0][1] + 1.2, way[0][2] - L.org.y)); await secs(1.); why = await _tread(P, W, way, q.id); if why != "": lost.append(why); pic("realm_" + q.id); await secs(.4)
		if not q.get("rings", []).is_empty(): # and its boats carry whoever steps aboard
			var S: Ships = m.ships; var a0: Vector2 = Vector2(sin(q.yaw), cos(q.yaw)) * (q.rings[0][0] + 20.); P.warp(Vector3(q.x + a0.x - L.org.x, q.y + 1.5, q.z + a0.y - L.org.y)); await secs(5.); var b := []
			for k: String in S.up: if k.begins_with("g") and S.up[k][0].visible: var d_: float = (S.up[k][0] as Node3D).position.distance_to(P.global_position); if b.is_empty() or d_ < b[0]: b = [d_, S.up[k]]
			if b.is_empty(): lost.append(q.id + ": no boats")
			else:
				P.warp((b[1][0] as Node3D).transform * Vector3(0, .8, -.3)); await secs(1.); var c := P.global_position; await secs(5.); pic("realm_boat"); await secs(.4)
				var rel: Vector3 = (b[1][0] as Node3D).transform.affine_inverse() * P.global_position; if P.deck != b[1][3] or c.distance_to(P.global_position) < 6.: lost.append("%s: put down by its boat (%.1f m, %.1v)" % [q.id, c.distance_to(P.global_position), rel])
				P.warp(Vector3(q.x + a0.x / (q.rings[0][0] + 20.) * (q.rings[0][0] + 1.) + cos(q.yaw) * 30. - L.org.x, q.y - .5, q.z + a0.y / (q.rings[0][0] + 20.) * q.rings[0][0] - sin(q.yaw) * 30. - L.org.y)); await secs(2.); if not P.swim: lost.append("%s: no swimming in the canal (%.2f below the quay)" % [q.id, q.y - P.global_position.y])
		print("realm %s: stands after %.1f s, %d great pieces near, %d on the ground, %d points walked%s" % [q.id, s, near, body, way.size(), "" if why == "" else " NOT TO THE END: " + why])
	check("the realms stand, and the ways up in them can be walked", lost.is_empty() and n > 0, str(lost) if lost.size() else "%d realms" % n)
func homes(P: Player, W: World) -> void: # in at a door in one town of each way of building, and out again
	var L: Land = W.land; var H: Home = m.home; var seen := {}; var inside := 0; var lost := []; Letters.quiet = true; m.ui.open("")
	for t: Dictionary in L.ways.towns:
		if seen.has(t.way) or not t.main or Array(OS.get_cmdline_user_args()).any(func(a_): return a_.begins_with("--way=") and a_ != "--way=" + t.way): continue
		seen[t.way] = true; m.journey(t.x, t.q); await secs(1.5); var k := "t%d" % t.i; var s := 0.
		while s < 25. and not (W.land.wilds.towns.up.has(k) and W.land.wilds.towns.up[k].done): await m.get_tree().process_frame; s += m.get_process_delta_time()
		if not W.land.wilds.towns.up.has(k): lost.append(t.way + ": no town"); continue
		var u: Dictionary = W.land.wilds.towns.up[k]; var got := false; var tried := 0; var kinds := {}
		for q in u.plan:
			if not Home.lived(q[0]) or kinds.has(q[0]): continue
			kinds[q[0]] = true; tried += 1; var c: Vector2 = W.land.wilds.towns.where_(t, q[1], q[2]); var a: float = t.a + q[3]; var e: float = W.land.wilds.towns.size[q[0]].end.z * q[4] + 1.4; var p := Vector3(c.x + sin(a) * e - L.org.x, 0, c.y + cos(a) * e - L.org.y); p.y = W.height(p.x, p.z) + 1.; P.set_mount(""); P.warp(p, a); await secs(.8)
			if not H.seek(P.global_position).begins_with("Go in"): lost.append("%s: no way in (%.1v)" % [q[0], P.global_position - p]); continue
			var was := P.global_position + Vector3(L.org.x, 0, L.org.y); H.act(); await secs(2.); var hi := P.global_position.y
			if H.at == "" or not P.on_g or absf(hi - Home.HIGH) > 1.: lost.append("%s: not inside, y %.1f" % [q[0], hi]); if H.at != "": H.leave(true); continue
			if got == false:
				got = true; pic("home_" + H.at); P.auto_in = Vector2(0, 1); await secs(1.2); P.auto_in = Vector2.ZERO; if absf(P.global_position.y - Home.HIGH) > 4.: lost.append(H.at + ": walked out of the room")
				var who := 0; for i in m.people.close: if absf(m.people.spot(i).y - Home.HIGH) < 6.: who += 1
				if who == 0: lost.append(H.at + ": nobody in")
			P.warp(H.room.position + H.marks.door[0] + Vector3(0, .2, -.5)); await secs(.3); if H.seek(P.global_position) != "Go out": lost.append(H.at + ": no way out")
			H.act(); await secs(1.6); var now := P.global_position + Vector3(L.org.x, 0, L.org.y); if H.at != "" or now.distance_to(was) > 3.: lost.append("%s: came out %.0f m off" % [q[0], now.distance_to(was)])
			else: inside += 1
	check("the doors of houses open, and lead home again", lost.is_empty() and inside >= 2 * seen.size(), "%d houses in %d ways of building%s" % [inside, seen.size(), "" if lost.is_empty() else "; " + str(lost)])
	if Home.any(): # a night's sleep
		P.warp(Vector3(0, Home.HIGH + 1., 0)); H.build("down_a", Vector3(0, Home.HIGH, 0)); P.warp(H.room.position + H.marks.bed[0] + Vector3(0, .3, 0)); m.env.hour = 23.; await secs(.3); var s1 := H.seek(P.global_position); H.act(); await secs(4.); check("sleep until morning", s1.begins_with("Sleep") and absf(m.env.hour - 6.9) < .3 and Skills.rested > 500., "%s, hour %.1f, rested %.0f; %s %s %.1v" % [s1, m.env.hour, Skills.rested, H.at, H.busy, P.global_position - H.room.position if H.room else P.global_position]); H._clear()
func shops(P: Player, W: World) -> void: # in at the shop of one town of each way of building, buy what is on the three stands, and out
	var L: Land = W.land; var H: Home = m.home; var seen := {}; var lost := []; var sold := 0; Letters.quiet = true; m.ui.open("")
	for t: Dictionary in L.ways.towns:
		if seen.has(t.way) or not t.main: continue
		seen[t.way] = true; m.journey(t.x, t.q); await secs(1.5); var T: Towns = W.land.wilds.towns; var k := "t%d" % t.i; var s := 0.
		while s < 25. and not (T.up.has(k) and T.up[k].done): await m.get_tree().process_frame; s += m.get_process_delta_time()
		if not T.up.has(k): lost.append(t.way + ": no town"); continue
		var u: Dictionary = T.up[k]; var i := Shop.house(u); if i < 0: lost.append(t.way + ": no shop"); continue
		var q: Array = u.plan[i]; var c: Vector2 = T.where_(t, q[1], q[2]); var a: float = t.a + q[3]; var e: float = T.size[q[0]].end.z * q[4]; var p := Vector3(c.x + sin(a) * (e + 1.4) - L.org.x, 0, c.y + cos(a) * (e + 1.4) - L.org.y); p.y = W.height(p.x, p.z) + 1.
		P.set_mount(""); P.warp(p + Vector3(sin(a), 0, cos(a)) * 9., a); P.cyaw = a + .3; await secs(1.6); pic("shop_out_" + t.way); P.warp(p, a); await secs(.8); var w_ := H.seek(P.global_position)
		if not w_.begins_with("Go in to"): lost.append("%s: no way in (%s)" % [t.way, w_]); continue
		H.act(); await secs(2.2); if not H.at.ends_with("_s"): lost.append("%s: we are in %s" % [t.way, H.at]); continue
		if H.goods.size() != 3: lost.append("%s: %d goods" % [t.way, H.goods.size()])
		pic("shop_" + t.way); Trade.coin = 0; var short := false
		for g in H.goods:
			var v: Vector3 = g[1]; var way_ := Vector3(-v.x, 0, -v.z).normalized() * 1.3; P.warp(H.room.position + v + way_ + Vector3(0, .1 - v.y + .2, 0)); await secs(.5); Wear.own.erase(g[0]); w_ = H.seek(P.global_position)
			if not w_.begins_with("Buy " + Wear.ALL[g[0]][0]): lost.append("%s: %s is not for sale (%s, %.1v)" % [t.way, g[0], w_, P.global_position - H.room.position]); continue
			if not short: short = true; H.act(); await secs(.1); if Wear.own.has(g[0]): lost.append(t.way + ": gave it away")
			Trade.coin = g[2] + 5; H.act(); await secs(.2); if not Wear.own.has(g[0]) or Trade.coin != 5: lost.append("%s: %s not bought" % [t.way, g[0]])
			else: sold += 1
		P.warp(H.room.position + H.marks.host[0] + (H.marks.face[0] - H.marks.host[0]) * 1.9 + Vector3(0, .3, 0)); await secs(.4); w_ = H.seek(P.global_position); if not w_.begins_with("Speak"): lost.append("%s: the keeper is deaf (%s, %.1v)" % [t.way, w_, P.global_position - H.room.position])
		P.warp(H.room.position + H.marks.door[0] + Vector3(0, .2, -.5)); await secs(.3); H.act(); await secs(1.6); if H.at != "": lost.append(t.way + ": no way out"); H.leave(true)
	check("a shop in every town, and everything in it can be bought", lost.is_empty() and sold == 21, "%d things in %d shops%s" % [sold, seen.size(), "" if lost.is_empty() else "; " + str(lost)])
func along(P: Player, tf: Transform3D, L: Array) -> String: # walk through these points as a player would, eyes on the next; says where it got stuck
	for i in L.size():
		var g: Vector3 = tf * Vector3(L[i][0], L[i][1], L[i][2]); var t := 0.; var from := P.global_position; var lim := 3. + from.distance_to(g) / 3.
		while Vector2(g.x - P.global_position.x, g.z - P.global_position.z).length() > .9:
			P.yaw = atan2(-(g.x - P.global_position.x), -(g.z - P.global_position.z)); P.cyaw = P.yaw; P.cpitch = -.12; P.auto_in = Vector2(0, 1); await m.get_tree().process_frame; t += minf(m.get_process_delta_time(), .05)
			if t > lim:
				var on := []; for k in P.get_slide_collision_count(): var c := P.get_slide_collision(k); var cb := c.get_collider_rid(); on.append("%s at %s facing %s" % [c.get_collider() if c.get_collider() else "a body at %.1v, shape %s" % [(tf.affine_inverse() * (PhysicsServer3D.body_get_state(cb, PhysicsServer3D.BODY_STATE_TRANSFORM) as Transform3D).origin), PhysicsServer3D.shape_get_type(PhysicsServer3D.body_get_shape(cb, 0))], (tf.affine_inverse() * c.get_position()).snapped(Vector3.ONE * .1), c.get_normal().snapped(Vector3.ONE * .1)])
				P.auto_in = Vector2.ZERO; return "stuck at %s on the way to %s; against %s" % [(tf.affine_inverse() * P.global_position).snapped(Vector3.ONE * .1), Vector3(L[i][0], L[i][1], L[i][2]).snapped(Vector3.ONE * .1), on]
		if absf(P.global_position.y - g.y) > 2.2: P.auto_in = Vector2.ZERO; return "at %.1f high instead of %.1f by %s" % [(tf.affine_inverse() * P.global_position).y, L[i][1], Vector3(L[i][0], L[i][1], L[i][2]).snapped(Vector3.ONE * .1)]
	P.auto_in = Vector2.ZERO; return ""
func stronghold(P: Player, W: World) -> void: # the Stillwatch: walked from the causeway to the crown, both levers, the lift, then everybody in it
	var H: Hold = m.hold; var R: Fray = m.fray; m.ui.open(""); Letters.quiet = true; Hold.S = {gate = false, lift = false, gaunt = true, castellan = false, fire = false, rest = 0, chests = {}, reads = {}, been = false}; var D_ := Hold.load_(); var hard := R.hard; R.hard = false
	var only := ""; for a in OS.get_cmdline_user_args(): if a.begins_with("--who="): only = a.substr(6)
	var walk := only == "" or only == "walk"
	var W_: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://world/keep_way.json")); m.env.hour = 16.4; m.env.speed = 0.; m.journey(D_.x + sin(D_.yaw) * 168., D_.z + cos(D_.yaw) * 168., D_.yaw); P.set_mount(""); await secs(5.)
	for i in 300: if H.near == null: await secs(.1)
	check("the fortress stands, all of it", H.near != null and H.marks.get("rest", []).size() == 2 and H.marks.has("fire"), str(H.marks.keys().map(func(k): return "%s %d" % [k, H.marks[k].size()]))); if H.near == null: return
	var tf := H.root.global_transform; var lost := []; await pic("hold_0")
	for r: Array in W_.legs if walk else []:
		if r[0] == "Lift exit": P.warp(H.levers.lift.global_position + tf.basis * Vector3(0, .3, 1.4), D_.yaw); await secs(.6); print("    lever: ", H.seek(P.global_position)); H.act(); await secs(1.); H.lift_y = 16.; H.lift_to = 16.; H.lift.position.y = 16.; await secs(.3)
		var a: Array = r[1][0]; if P.global_position.distance_to(tf * Vector3(a[0], a[1], a[2])) > 12.: P.warp(tf * Vector3(a[0], a[1] + .3, a[2]), P.yaw); await secs(.6)
		var said := await along(P, tf, r[1]); if said != "": lost.append(r[0] + ": " + said)
		await pic("hold_" + String(r[0]).to_lower().replace(" ", "_"))
		for n in ["gate", "lift"]: if not Hold.S[n] and H.levers.has(n):
			var at_: Vector3 = H.levers[n].global_position; if P.global_position.distance_to(at_) < 16. and absf(at_.y - P.global_position.y) < 2.: P.warp(at_ + tf.basis * Vector3(0, .3, 1.4), D_.yaw); await secs(.6); print("    lever: ", H.seek(P.global_position)); H.act(); await secs(7.)
	if walk: check("every stretch of the way can be walked, foot by foot", lost.is_empty(), "%d of %d; %s" % [W_.legs.size() - lost.size(), W_.legs.size(), str(lost)]); check("both levers work", Hold.S.gate and Hold.S.lift, "gate at %.1f, lift at %.1f" % [H.port.position.y, H.lift_y])
	if walk and Hold.S.lift: P.warp(tf * Vector3(30, H.lift_y + .4, -9), D_.yaw); await secs(1.); var y0 := P.global_position.y; H.act(); await secs(6.); check("and the lift carries you", absf(absf(P.global_position.y - y0) - 16.) < 1.2, "%.1f m" % (P.global_position.y - y0))
	Hold.S.gaunt = false; R.hard = true; Skills.xp.blade = 24000.; H.gone = {}; H._stand(); await secs(1.); var log_ := []; var left := []; var falls := 0
	for i in H.groups.size():
		var g: Array = H.groups[i]; if only != "" and g[0] != only and str(i) != only: continue
		var off := Vector3(0, .4, 11.) if g[0] != "" else Vector3(0, .4, 3.); P.warp(tf * (g[1] + off), D_.yaw); R.hp = 100.; R.sips = Fray.SIPS; R.taken = 0.; R.by = {}; R.draw_arm(i % 3); R.bot = .85; var t := 0.; var dn := false; var f_ := 0; var k := H.key_(i); var n: int = R.camps[k].foes.size() if R.camps.has(k) else 0; var names := str(g[2].map(func(q): return q[0]))
		await secs(1.5); if g[0] != "" or i % 4 == 0: await pic("hold_fight%d" % i)
		var goal := H.groups[i][1] as Vector3; var lim := 60. if g[0] == "" else 200.
		while t < lim and R.camps.has(k) and not H.gone.has(i):
			await secs(.25); t += .25
			if R.down > 0. and not dn: dn = true; f_ += 1
			if R.down <= 0. and dn: dn = false; if f_ > 2: break
			if R.down <= 0. and P.global_position.distance_to(tf * goal) > 26.: P.warp(tf * (goal + off), D_.yaw)
		if g[0] != "" and fmod(t, 1.) >= 0.: await pic("hold_after%d" % i)
		R.bot = 0.; P.auto_in = Vector2.ZERO; falls += f_; var done := H.gone.has(i); if not done: left.append([i, names, R.camps[k].foes.map(func(z): return [z.kind, z.state, int(z.hp), (tf.affine_inverse() * z.global_position).snapped(Vector3.ONE)]) if R.camps.has(k) else "not standing"])
		log_.append("%s %d: %.0f s %d harm %d falls" % [g[0], n, t, int(R.taken), f_]); print("    ", names, "  ", log_[-1], "  ", R.by, "" if done else "  LEFT"); R.draw_arm(-1)
	check("everybody who keeps the watch can be put down", left.is_empty(), "%d groups, %d falls; left %s" % [log_.size(), falls, str(left)])
	if only == "": H.gone = {}; H._sit(1); await secs(.5); check("they stand up again when you rest, and the masters do not", R.camps.size() > 4 and Hold.S.gaunt and Hold.S.castellan, "%d groups stand" % R.camps.size()); H._strike()
	Hold.S.castellan = true; m.env.hour = 20.6; P.warp(tf * (H.marks.fire[0] + Vector3(0, .5, 4.4)), D_.yaw); await secs(1.5); var what := H.seek(P.global_position); H.act(); await secs(4.); check("and the crown can be lit", Hold.S.fire, what); await pic("hold_fire"); R.hard = hard
	m.journey(D_.x + sin(D_.yaw) * 900., D_.z + cos(D_.yaw) * 900., D_.yaw); await secs(5.); await pic("hold_far"); check("and one can leave it", not H.here and R.pit == null)
func six(P: Player, W: World) -> void: # the six places people remember: walked into, looked over, and what is in each set going
	var Q: Quarters = m.quarters; m.ui.open(""); Letters.quiet = true; Quarters.done = {}; Quarters.seen = {}; Trade.maps = {}; var coin := Trade.coin; Trade.coin = 50; var lost := []; var said := {}
	var only := []; for a in OS.get_cmdline_user_args(): if a.begins_with("--who="): only = Array(a.get_slice("=", 1).split(","))
	for i in Quarters.D.size():
		var d_: Dictionary = Quarters.D[i]; var id: String = d_.id; if only.size() and not only.has(id): continue
		if not Quarters.has(i): lost.append(id + ": not made yet"); continue
		m.env.hour = 21. if id == "evening" else 11.; m.env.speed = 0.; m.journey(d_.x + sin(d_.yaw) * 96., d_.z + cos(d_.yaw) * 96., d_.yaw); P.set_mount(""); await secs(4.); for k in 100: if Q.nodes.is_empty() or Q.nodes[i] == null or Q.nodes[i][2] == null: await secs(.1)
		if Q.nodes[i] == null or Q.nodes[i][2] == null: lost.append(id + ": does not stand"); continue
		var M: Dictionary = Q.nodes[i][4]; var tf: Transform3D = Q.nodes[i][0].global_transform; await pic("place_%s_0" % id); print("    ", id, " ", M.keys().map(func(k): return "%s %d" % [k, M[k].size()]))
		if d_.up > 0.: P.warp(Vector3(Q._low(i).x, d_.y + .9, Q._low(i).y), d_.yaw); await secs(1.); if Q.seek(P.global_position) != "Step up": lost.append(id + ": no way up")
		if d_.up > 0.: Q.act(); await secs(2.); if absf(P.global_position.y - tf.origin.y) > 6.: lost.append(id + ": was not carried up")
		for n in ["entry", "view", "read", "secret", "act"]:
			if not M.has(n): lost.append(id + ": no " + n); continue
			var v: Vector3 = tf * M[n][0]; P.warp(v + Vector3.UP * .4, d_.yaw); await secs(1.2); if absf(P.global_position.y - v.y) > .8: lost.append("%s: %s has no floor, %.1f off" % [id, n, P.global_position.y - v.y])
			if n in ["view", "act"]: await pic("place_%s_%s" % [id, n])
			if n in ["entry", "view"]: continue
			var w_ := Q.seek(P.global_position); if w_ == "": lost.append("%s: nothing to do at %s" % [id, n]); continue
			for k in (3 if n == "act" and id in ["white", "evening", "temple"] else 1): Q.clock = 100. if id == "evening" else Q.clock; Q.act(); await secs(1.2 if n != "act" else {white = 7.2, evening = 1.2, house = 16.5, wrecks = 8., walker = 8.}.get(id, 3.4))
			if n == "act": await pic("place_%s_done" % id)
			m.ui.open("")
		said[id] = [Quarters.done.get(id, 0), m.people.close.size()]; if not Quarters.done.has(id): lost.append(id + ": nothing happened")
		if m.people.close.size() < 6: lost.append("%s: %d people" % [id, m.people.close.size()])
		m.env.hour = 21.5; await secs(1.); await pic("place_%s_night" % id)
	check("places to remember, each walked into and set going", lost.is_empty(), "%s; %s" % [str(said), str(lost)]); Trade.coin = coin
func lods(P: Player, W: World) -> void: # how much the colour of a thing changes when its plainer shape takes over: each pair is looked at from the distance at which they change places, before black and before white
	m.ui.root.visible = false; m.env.speed = 0.; m.env.hour = 14.; m.env.auto_weather = false; m.env.weather = "Clear"; await secs(3.); m.env.env.glow_enabled = false; P.set_process(false); P.cam_free = true; var cam := P.cam; var c0 := Vector3(-190, W.height(-190, 150) + 60., 150); var out := {}; var vp := m.get_viewport() as Viewport; W.set_process(false)
	var back := MeshInstance3D.new(); var qm := QuadMesh.new(); qm.size = Vector2(4000, 4000); back.mesh = qm; var bm := StandardMaterial3D.new(); bm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; bm.disable_fog = true; back.material_override = bm; back.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.add_child(back); vp.use_taa = false
	var it := MeshInstance3D.new(); m.add_child(it); it.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for a in W.assets:
		if float(a.get("far", 0.)) <= 0. or a.cell <= 1 or a.cell >= 4096: continue
		var e := W.load_asset(a.name); if e.far == null or e.mesh == null: continue
		for q in [e.mesh, e.mid, e.far, e.imp]: if q: W.skin_mesh(q)
		var L := [["mesh", e.mesh]]; var D := []
		if e.mid: L.append(["mid", e.mid]); D.append(a.far * .38)
		L.append(["far", e.far]); D.append(float(a.far)); if e.imp and a.imp > 0: L.append(["imp", e.imp]); D.append(float(a.imp))
		var bb: AABB = e.mesh.get_aabb(); var mid := c0 + Vector3.UP * (bb.position.y + bb.size.y * .5); it.position = c0; var row := []
		for s in D.size():
			var got := []
			for yaw in [.5, .5 + PI]:
				var f := Vector3(-sin(yaw), 0, -cos(yaw)); cam.global_position = mid - f * D[s]; cam.rotation = Vector3(0, yaw, 0); cam.fov = clampf(rad_to_deg(2. * atan(maxf(bb.size.y, bb.size.x * .6) * .56 / D[s])), 1.5, 90.); back.global_position = mid + f * 120.; back.rotation.y = yaw; W.focus = c0
				for k in 2:
					it.mesh = L[s + k][1]; var pic_ := []
					for w in 2: bm.albedo_color = Color.BLACK if w == 0 else Color.WHITE; for z in 3: await RenderingServer.frame_post_draw; if z == 2: var im: Image = vp.get_texture().get_image(); im.convert(Image.FORMAT_RGBF); im.resize(160, 90, Image.INTERPOLATE_TRILINEAR); pic_.append(im)
					var sum := Vector3.ZERO; var n := 0.
					for y in 90: for x in 160: var b: Color = pic_[0].get_pixel(x, y); var wh: Color = pic_[1].get_pixel(x, y); var al := clampf(1. - (wh.g - b.g) / .8, 0., 1.); if al > .5: var li := b.srgb_to_linear(); sum += Vector3(li.r, li.g, li.b); n += 1.
					got.append([sum / maxf(n, 1.), n])
			var r0: Vector3 = (got[0][0] + got[2][0]) * .5; var r1: Vector3 = (got[1][0] + got[3][0]) * .5; row.append([L[s + 1][0], snappedf(r0.x / maxf(r1.x, .001), .001), snappedf(r0.y / maxf(r1.y, .001), .001), snappedf(r0.z / maxf(r1.z, .001), .001), snappedf((got[0][1] + got[2][1]) / maxf(got[1][1] + got[3][1], 1.), .01)])
		out[a.name] = row; print("lod %s %s" % [a.name, str(row)])
	var fl := FileAccess.open(OS.get_environment("PICS") + "/lods.json", FileAccess.WRITE); fl.store_string(JSON.stringify(out)); fl.close(); print("PASS  lods %d" % out.size())
func pops(P: Player, W: World) -> void: # what is not there yet when it ought to be: a gallop, a flight and a fast flight, stopped dead; the picture then against the same picture four seconds later
	m.ui.open(""); m.ui.root.visible = false; m.env.speed = 0.; m.env.hour = 14.; m.env.auto_weather = false; m.env.weather = "Clear"; var only := ""; for a in OS.get_cmdline_user_args(): if a.begins_with("--who="): only = a.substr(6)
	var all_ := 0.; var of := 0
	for R in [["hearth", -300., 420., 2.1], ["city", 620., 330., -1.571], ["downs", 41200., 30500., .6], ["thorn", -60000., -52000., 2.4], ["amber", 128000., -52000., 1.2], ["kiln", -6900., 360., -.4], ["patch", 1100., 5900., 2.6]]:
		if only != "" and not only.contains(R[0]): continue
		for S in [[24., 7.], [70., 45.], [160., 130.]]:
			m.journey(R[1], R[2], R[3]); P.set_mount(""); await secs(3.); P.set_process(false); P.cam_free = true; var o: Vector2 = W.land.org; var p := Vector3(R[1] - o.x, 0., R[2] - o.y); var f := Vector3(-sin(R[3]), 0., -cos(R[3])); var y: float = W.height(p.x, p.z) + S[1]; var t := 0.
			while t < (7. if not S[0] > 100. or R[1] > 9000. or R[1] < -9000. else 5.):
				await m.get_tree().process_frame; var d := minf(m.get_process_delta_time(), .05); t += d; p += f * S[0] * d; y = lerpf(y, maxf(W.height(p.x, p.z), W.height(p.x + f.x * 30., p.z + f.z * 30.)) + S[1], d * 2.); P.cam.global_position = Vector3(p.x, y, p.z); P.cam.rotation = Vector3(-.10, R[3], 0.); P.global_position = P.cam.global_position + Vector3.DOWN * 400.
			Engine.time_scale = .0001; await RenderingServer.frame_post_draw; await RenderingServer.frame_post_draw; var a: Image = m.get_viewport().get_texture().get_image(); Engine.time_scale = 1.; for i in 240: await m.get_tree().process_frame
			Engine.time_scale = .0001; await RenderingServer.frame_post_draw; await RenderingServer.frame_post_draw; var b: Image = m.get_viewport().get_texture().get_image(); Engine.time_scale = 1.
			a.convert(Image.FORMAT_RGB8); b.convert(Image.FORMAT_RGB8); var two := Image.create(a.get_width(), a.get_height() / 2, false, Image.FORMAT_RGB8); var a1: Image = a.duplicate(); var b1: Image = b.duplicate(); for q in [a1, b1]: q.resize(a.get_width() / 2, a.get_height() / 2, Image.INTERPOLATE_LANCZOS)
			two.blit_rect(a1, Rect2i(0, 0, a1.get_width(), a1.get_height()), Vector2i.ZERO); two.blit_rect(b1, Rect2i(0, 0, a1.get_width(), a1.get_height()), Vector2i(a1.get_width(), 0)); two.save_jpg("%s/pop_%s_%03d.jpg" % [OS.get_environment("PICS"), R[0], int(S[0])], .9)
			a.resize(80, 45, Image.INTERPOLATE_TRILINEAR); b.resize(80, 45, Image.INTERPOLATE_TRILINEAR); var d0 := a.get_data(); var d1 := b.get_data(); var c := 0; for k in range(0, 80 * 45 * 3, 3): c += int(maxi(maxi(absi(d0[k] - d1[k]), absi(d0[k + 1] - d1[k + 1])), absi(d0[k + 2] - d1[k + 2])) > 14)
			print("PASS  late %-8s at %3d m/s: %4.1f%% of the picture" % [R[0], int(S[0]), c / 36.]); all_ += c / 36.; of += 1; P.cam_free = false; P.set_process(true)
	print("PASS  late in all %.2f%%" % (all_ / maxi(of, 1)))
func quiet(P: Player, W: World) -> void: # the world with no game in it: run with --world
	check("there is no game", not Play.game); var R: Fray = m.fray; R.hard = true; m.env.speed = 0.; m.env.hour = 15.; m.ui.open(""); var u := func(n: String): m.ui.open(""); m.ui.open(n)
	u.call("help"); await secs(.4); await pic("q_help"); m.ui.open("map"); await secs(.4); await pic("q_map"); m.ui.open("patch"); await secs(.4); await pic("q_patch"); m.ui.open("wide"); await secs(.4); await pic("q_wide"); m.ui.atlas.hide(); m.ui.open("book_"); await secs(.4); await pic("q_places"); m.ui.open("bag"); await secs(.4); await pic("q_bag"); m.ui.open("")
	await secs(1.); await pic("q_start"); check("four blades and tools are off the bar", m.ui.slots.size() == 5, str(m.ui.slots.keys()))
	for k in [KEY_1, KEY_4, KEY_K]: var e := InputEventKey.new(); e.physical_keycode = k; e.pressed = true; Input.parse_input_event(e)
	await secs(.3); check("no blade, no axe, no skills", R.arm < 0 and m.ga.kind == "" and not m.ui.panels.skills.visible)
	var said := {}; var hurt := 0; var seen_ := []
	for q in [["a street", -360., 90.], ["the plaza", 700., 300.]]: P.warp(Vector3(q[1], W.height(q[1], q[2]) + .3, q[2])); await secs(1.5); said[m.ui.prompt.text] = true
	for k in [0, 3, 6, 9, 11]: # beside the lamps of the two islands, where the unlit used to stand
		var L: Array = Fray.OLD[k]; m.journey(L[0].x + 9., L[0].y + 9., 0.); P.set_mount(""); await secs(3.); var c: Dictionary = R.camps.get(Fray.old(k), {}); if c.is_empty(): seen_.append("%d: no lamp" % k); continue
		if not c.lit: seen_.append("%d is dark" % k)
		for f: Foe in c.foes: if not f.D.has("boss"): seen_.append("%d: a %s" % [k, f.kind])
		if k in [6, 11]: P.warp(c.foes[0].global_position + Vector3(0, .5, 16)) if c.foes.size() else seen_.append("%d: nobody there" % k); P.yaw = 0.; await secs(5.); await pic("q_lord_%d" % k); hurt += int(R.hp < 100. or c.foes.any(func(f): return f.state not in ["idle", "walk"]))
	check("the lamps burn and nobody stands round them", seen_.is_empty(), "; ".join(seen_)); var n := 0; var back := []
	for i in Vistas.at.size(): # beside six of those who stand alone
		var v: Array = Vistas.at[i]; if v.size() < 8 or not Champs.made(Vistas.KEY[int(v[0])]) or int(v[0]) % 5: continue
		m.journey(v[6] + 14., v[7] + 14., PI * .25); P.set_mount(""); await secs(3.5); var c: Dictionary = R.camps.get(Fray.old(Champs.FIRST + int(v[0])), {}); if c.is_empty() or c.foes.is_empty(): back.append(Vistas.KEY[int(v[0])] + " is not there"); continue
		var f: Foe = c.foes[0]; var to := f.global_position - P.global_position; P.yaw = atan2(-to.x, -to.z); P.cyaw = P.yaw; await secs(6.); n += 1; await pic("q_" + Vistas.KEY[int(v[0])]); if f.state not in ["idle", "walk"] or R.hp < 100.: back.append(Vistas.KEY[int(v[0])] + " " + f.state)
	check("the great ones only look", back.is_empty() and hurt == 0, "%d of them;  %s" % [n, "; ".join(back)])
	var bad_ := []
	for k in Deep.PLACES.size(): # every place under the ground, from the stair to the heart of it
		var j: int = range(Finds.all.size()).filter(func(i): return Finds.all[i][0] == "deep" and int(Finds.all[i][1]) % Deep.PLACES.size() == k)[0]; m.journey(Finds.all[j][2], Finds.all[j][3], 0.); await secs(2.); m.deep.enter(j, true); await secs(1.); if m.deep.at != k: bad_.append("%d would not open" % k); continue
		for i in 5: P.warp(m.deep.room.position + m.deep.mid(i) + Vector3(0, .4, 9. if i == 4 else 0.)); P.yaw = 0.; await secs(1.2); if i in [1, 4]: await pic("q_deep%d_%d" % [k, i])
		if m.deep.gates.size() or R.hp < 100. or R.all().any(func(q): return q[1].state not in ["idle", "walk"]): bad_.append("%d is not at peace" % k)
		m.deep.leave(true); await secs(.5)
	check("the places under the ground stand open", bad_.is_empty(), "; ".join(bad_))
	m.journey(Hold.D.x, Hold.D.z + 30., 0.); P.set_mount(""); await secs(4.); P.warp(m.hold.root.transform * Vector3(0, 1., 40)); await secs(4.); await pic("q_hold"); check("nobody keeps the Stillwatch", not R.all().any(func(q): return not q[1].D.has("boss")), str(R.all().size()))
	var live: Array = m.tour.data.filter(func(c): return c.has("live") and c.live != "keeper").map(func(c): return c.id); check("there are no fights in the tour", live.is_empty(), str(live))
func trails(P: Player, W: World) -> void: # every trail on the first two islands, on foot, from where it leaves to the place it leads to. `--trails`, or `--trails --only=NAME`
	var C: Corners = m.nooks; m.ui.open(""); m.env.hour = 15.; m.env.speed = 0.; var lost := []; var off := []; var far := 0.; var n := 0; m.ui.found.clear(); var only := ""
	for a in OS.get_cmdline_user_args(): if a.begins_with("--only="): only = a.substr(7).replace("_", " ")
	for i in C.rows.size():
		var q: Dictionary = C.rows[i]; if q.name == "" or only != "" and q.name != only: continue
		n += 1; var T: Array = q.track; await m.ui.go(Vector2(T[0][0], T[0][1])); P.set_mount(""); await secs(1.); var k := 1; var still := 0.; var hops := 0; var was := 1e9; var stuck := ""
		while k < T.size():
			var to := Vector2(T[k][0] - P.global_position.x, T[k][1] - P.global_position.z); var l := to.length()
			if l < 2.4: k += 1; was = 1e9; still = 0.; continue
			if l < was - .15: was = l; still = 0.
			else:
				still += .1
				if still > 9.: stuck = "%s at %.0f, %.0f (%d of %d)" % [q.name, P.global_position.x, P.global_position.z, k, T.size()]; break
				if fmod(still, 1.5) < .1: P.jump(); hops += 1
			P.yaw = atan2(-to.x, -to.y); P.cyaw = P.yaw; P.auto_in = Vector2(0, 1); await secs(.1)
		P.auto_in = Vector2.ZERO; await secs(.6); far += 8. * k
		if stuck != "": lost.append(stuck)
		elif not m.ui.found.has(q.name): lost.append(q.name + " said nothing")
		print("  %-28s %4d m, %d hops %s" % [q.name, 8 * k, hops, stuck])
		if C.up.has(i): for v: Array in C.up[i].parts: var y: float = v[0].global_position.y - W.height(v[0].global_position.x, v[0].global_position.z) - float(v[2][5]); if absf(y) > .35: off.append("%s in %s %.1f" % [v[2][0], q.name, y])
	check("every trail on the islands can be walked, and the place at its end says its name", lost.is_empty(), "%d of %d, %.1f km%s" % [n - lost.size(), n, far / 1000., "" if lost.is_empty() else "; " + str(lost)]); check("and what stands there stands on the ground", off.is_empty(), str(off.slice(0, 8)) if off.size() else "")
func corners(P: Player, W: World) -> void: # from the road along the path into every corner of the Patchwork, on foot
	var C: Corners = m.corners; m.ui.open(""); m.env.hour = 15.; m.env.speed = 0.; Corners.seen.clear(); var lost := []; var off := []; var slow := []
	for i in Corners.D.size():
		var q: Dictionary = Corners.D[i]; var T: Array = q.track; m.journey(T[0][0], T[0][2], q.yaw + PI); P.set_mount(""); await secs(2.); var t := 0.
		while (not C.up.has(i) or C.up[i].todo.size() or C.up[i].body == null) and t < 12.: await secs(.25); t += .25
		if t >= 12.: slow.append(q.id); continue
		var k := 1; t = 0.
		while k < T.size() and t < 45.:
			var to := Vector2(T[k][0] - W.land.org.x - P.global_position.x, T[k][2] - W.land.org.y - P.global_position.z)
			if to.length() < 2.2: k += 1; continue
			P.yaw = atan2(-to.x, -to.y); P.cyaw = P.yaw; P.auto_in = Vector2(0, 1); await secs(.1); t += .1
		P.auto_in = Vector2.ZERO; var l := Vector2(q.x - W.land.org.x - P.global_position.x, q.z - W.land.org.y - P.global_position.z).length()
		if not Corners.seen.has(q.id): lost.append("%s (%d of %d, %.0f m off)" % [q.id, k, T.size(), l])
		for v: Array in C.up[i].parts: var y: float = v[0].global_position.y - W.height(v[0].global_position.x, v[0].global_position.z) - float(v[2][5]); if absf(y) > .35: off.append("%s in %s %.1f" % [v[2][0], q.id, y])
		if i % 4 == 0: await pic("corner_%d" % i)
	check("every corner of the Patchwork can be walked to, and knows its name", lost.is_empty() and slow.is_empty(), "%d of %d%s%s" % [Corners.seen.size(), Corners.D.size(), "" if lost.is_empty() else "; not reached: " + str(lost), "" if slow.is_empty() else "; never stood up: " + str(slow)])
	check("and everything in them stands on the ground", off.is_empty(), str(off.slice(0, 8)) if off.size() else "")
	m.journey(20000., 20000.); await secs(1.); check("and they go when one has gone", C.up.is_empty() and C.get_child_count() == 0, "%d left" % C.up.size())
func gates(P: Player, W: World) -> void: # through the doors on foot, out on the other side and back; then over the long bridge, feeling for the floor
	var G: Gates = m.gates; m.ui.open(""); var lost := []; m.env.hour = 10.; m.env.speed = 0.
	for i: int in [64, 65, 0, 32, 9, 20, 47, 27, 59]:
		var a: Array = Gates.at[i]; var s := Vector2(sin(a[4]), cos(a[4])); m.journey(a[1] + s.x * 7., a[2] + s.y * 7., a[4]); P.set_mount(""); await secs(2.2)
		if not G.up.has(i) or G.up[i][1] == null: lost.append("%d does not stand" % i); continue
		if absf(P.global_position.y - a[3]) > 2.5: lost.append("%d: %.1f m off the level %s" % [i, P.global_position.y - a[3], str(range(-12, 24, 3).map(func(e): return snappedf(W.land.height(a[1] + s.x * e - W.land.org.x, a[2] + s.y * e - W.land.org.y) - a[3], .1)))])
		P.yaw = a[4]; P.cyaw = P.yaw; await secs(.2); await pic("gate_%02d" % i); P.auto_in = Vector2(0, 1.); var t := 0.
		while t < 4. and not G.busy: await m.get_tree().process_frame; t += m.get_process_delta_time()
		P.auto_in = Vector2.ZERO; if not G.busy: lost.append("%d: walked into it and nothing happened" % i); continue
		await secs(2.); var b: Array = Gates.at[a[7]]; var d := Vector2(P.global_position.x + W.land.org.x - b[1], P.global_position.z + W.land.org.y - b[2]).length(); await pic("gate_%02d_other" % i)
		if d > 9.: lost.append("%d: came out %.0f m from the other side" % [i, d])
		elif absf(P.global_position.y - b[3]) > 2.5: lost.append("%d: came out %.1f m off the level" % [i, P.global_position.y - b[3]])
	check("the doors lead where they show", lost.is_empty(), "; ".join(lost))
	var Y: Ways = W.land.ways; var gaps := []; var n := 0; var o := Y.piece[int(Y.span[0]) * 2]; var last: int = int(Y.span[0]) + int(Y.span[1]) - 1; var end := Y.piece[last * 2] + Y.piece[last * 2 + 1] - 1
	for k in range(o, end, 1):
		var x := (Y.pts[k * 4] + Y.pts[k * 4 + 4]) * .5; var z := (Y.pts[k * 4 + 2] + Y.pts[k * 4 + 6]) * .5; var y := (Y.pts[k * 4 + 1] + Y.pts[k * 4 + 5]) * .5
		if (k - o) % 5 == 0: m.journey(x, z); P.warp(Vector3(x - W.land.org.x, y + 1., z - W.land.org.y), atan2(Y.pts[k * 4] - Y.pts[k * 4 + 4], Y.pts[k * 4 + 2] - Y.pts[k * 4 + 6])); await secs(1.6); if k == o: await secs(2.)
		if k == o + 45: await pic("gate_bridge")
		var q := PhysicsRayQueryParameters3D.create(Vector3(x - W.land.org.x, y + 3., z - W.land.org.y), Vector3(x - W.land.org.x, y - 4., z - W.land.org.y), 1, [P.get_rid()]); var r := W.get_world_3d().direct_space_state.intersect_ray(q); n += 1
		if r.is_empty() or absf(r.position.y - y) > .6: gaps.append("%d%s" % [k - o, "" if r.is_empty() else " %.1f" % (r.position.y - y)])
	check("the long bridge holds all the way over", gaps.is_empty(), "%d of %d: %s" % [gaps.size(), n, ", ".join(gaps.slice(0, 12))])
func climbs(P: Player, W: World) -> void: # the ways up that nobody made, each jumped from the first ledge to the last with the hero's own legs. `--who=needles_red,stump_brown` only those
	var V: Vistas = m.vistas; m.ui.open(""); Letters.quiet = true; Vistas.stood = {}; Vistas.read_ = {}; Trade.maps = {}; var lost := []; var only := []; var n := 0
	for a in OS.get_cmdline_user_args(): if a.begins_with("--who="): only = Array(a.get_slice("=", 1).split(","))
	for z in range(32, Vistas.KEY.size()):
		var id: String = Vistas.KEY[z]; if only.size() and not only.has(id): continue
		if V.bad.has(id): lost.append(id + ": not made yet"); continue
		var i := -1; for j in Vistas.at.size(): if int(Vistas.at[j][0]) == z: i = j; break
		if i < 0: lost.append(id + ": stands nowhere"); continue
		var a: Array = Vistas.at[i]; m.env.hour = [9., 17., 11., 7.6][z % 4]; m.env.speed = 0.; m.journey(a[1] + sin(a[4]) * 120., a[2] + cos(a[4]) * 120., a[4]); P.set_mount(""); await secs(3.); for k in 80: if not V.up.has(i) or V.up[i][2] == null: await secs(.1)
		if not V.up.has(i) or V.up[i][2] == null: lost.append(id + ": does not stand"); continue
		await pic("climb_" + id); var S: Array = V.up[i][4].get("step", []); var helped := 0; var where := []; var t0 := Time.get_ticks_msec(); var gy := 0.
		var foot: Vector3 = V.up[i][0].global_transform * V.up[i][4]["foot"][0]; foot.y = W.height(foot.x, foot.z); P.warp(foot + Vector3.UP * .3, 0.); await secs(1.)
		for s in S.size():
			var tries := 0; var there := false
			while not there and tries < 4:
				tries += 1; var to: Vector3 = V.up[i][0].global_transform * S[s]; var c := 0.; var up_ := false; var from := P.global_position
				while c < 3.2:
					var d := to - P.global_position; var f := Vector2(d.x, d.z).length()
					if f < .75 and P.on_g and absf(d.y) < .9: there = true; break
					if P.on_g and c > .5 and P.global_position.y < minf(from.y, to.y) - 2.2 and s > 0: break # he fell
					P.yaw = atan2(-d.x, -d.z); P.cyaw = P.yaw; P.auto_in = Vector2(0, clampf(f * 1.1, .22, 1.))
					if P.on_g and c > .08 and (d.y > .3 or (f > 2.2 and s > 0)) and (not up_ or c > 1.2): P.jump(); up_ = true
					await m.get_tree().process_frame; c += minf(m.get_process_delta_time(), .05)
				P.auto_in = Vector2.ZERO
				if not there and s > 0: P.warp(V.up[i][0].global_transform * S[s - 1] + Vector3.UP * .25, P.yaw); await secs(.45)
			if not there:
				var hit := []; for k in P.get_slide_collision_count(): var kc := P.get_slide_collision(k); hit.append("%s %s" % [kc.get_collider().get_path() if kc.get_collider() is Node else "?", kc.get_normal().snappedf(.1)])
				print("      step %d: he is at %s, the ledge at %s, ground %.2f, touching %s" % [s, P.global_position.snappedf(.01), (V.up[i][0].global_transform * S[s]).snappedf(.01), W.height(P.global_position.x, P.global_position.z), str(hit)]); await pic("climb_%s_stuck" % id)
				helped += 1; where.append("%d (%.1f up, %.1f on)" % [s, S[s].y - (S[s - 1].y if s else 0.), Vector2(S[s].x - S[maxi(s - 1, 0)].x, S[s].z - S[maxi(s - 1, 0)].z).length()]); P.warp(V.up[i][0].global_transform * S[s] + Vector3.UP * .25, P.yaw); await secs(.3)
			if s == S.size() / 2: await pic("climb_%s_half" % id)
		await secs(.6); await pic("climb_%s_top" % id); print("    %s: %d ledges, %.0f m, %.0f s, helped at %s" % [id, S.size(), S[-1].y if S.size() else 0., (Time.get_ticks_msec() - t0) * .001, str(where)])
		if helped: lost.append("%s: %d ledges out of reach" % [id, helped])
		if not Vistas.stood.has(id): lost.append(id + ": no view")
		if helped == 0 and Vistas.stood.has(id): n += 1
	check("the ways up that nobody made, climbed", lost.is_empty(), "%d right; %s" % [n, str(lost)])
func shapes(P: Player, W: World) -> void: # the shape of the land: the first of each kind that stands gone up to, looked out from, and what was left there read. `--who=thorn,jade` only those
	var V: Vistas = m.vistas; m.ui.open(""); Letters.quiet = true; Vistas.stood = {}; Vistas.read_ = {}; Trade.maps = {}; var lost := []; var only := []; var n := 0
	for a in OS.get_cmdline_user_args(): if a.begins_with("--who="): only = Array(a.get_slice("=", 1).split(","))
	for z in 32:
		var id: String = Vistas.KEY[z]; if only.size() and not only.has(id): continue
		if V.bad.has(id): lost.append(id + ": not made yet"); continue
		var i := -1; for j in Vistas.at.size(): if int(Vistas.at[j][0]) == z: i = j; break
		if i < 0: lost.append(id + ": stands nowhere"); continue
		var a: Array = Vistas.at[i]; m.env.hour = [9., 17., 11., 7.6][z % 4]; m.env.speed = 0.; m.journey(a[1] + sin(a[4]) * 330., a[2] + cos(a[4]) * 330., a[4]); P.set_mount(""); await secs(3.); for k in 80: if not V.up.has(i) or V.up[i][2] == null: await secs(.1)
		if not V.up.has(i) or V.up[i][2] == null: lost.append(id + ": does not stand"); continue
		await pic("shape_" + id); var M: Dictionary = V.up[i][4]; var said := []
		for k in ["foot", "sign", "ledge"]:
			if not M.has(k): said.append("no " + k); continue
			var v: Vector3 = V.up[i][0].global_transform * M[k][0]; P.warp(v + Vector3.UP * .5, a[4]); await secs(1.5); var o := P.global_position.y - v.y
			if k == "foot" and o > 0. and o < 14.: continue # the ground lies over it here
			if absf(o) > 1.: said.append("%s has no floor, %.1f off" % [k, o])
			if k == "sign": if V.seek(P.global_position) == "": said.append("nothing to read")
			if k == "sign": V.act(); await secs(.4); m.ui.open("")
			if k == "ledge": await pic("shape_%s_ledge" % id)
		if not Vistas.stood.has(id): said.append("no view")
		if not Vistas.read_.has(id): said.append("not read")
		if said.size(): lost.append(id + ": " + ", ".join(said))
		else: n += 1
	check("the shape of the land, gone up to and looked out from", lost.is_empty(), "%d right, %d places marked; %s" % [n, Trade.maps.size(), str(lost)])
func tales(P: Player, W: World) -> void: # each of the sixteen places by the roads, walked up to and looked at closely
	m.ui.open(""); Letters.quiet = true; Tales.seen = {}; Trade.maps = {}; var lost := []; var ways: Ways = W.land.ways; var np := ways.piece.size() / 2; var at_ := {}
	for i in np: # where each may be found; the first of them that the ground lets stand is used
		for s: Array in ways.spots(i): if String(s[0]).begins_with("sc_"): at_.get_or_add(s[0], []).append(s)
	print("    ", at_.keys().map(func(k): return "%s %d" % [k, at_[k].size()]))
	var j := 0
	for k in Tales.SAW:
		var L: Array = at_.get("sc_" + String(k), []); var done := false; j += 1
		for try in mini(5, L.size()):
			var s: Array = L[(try * 37 + 11) % L.size()]; m.env.hour = [9., 17.4, 12., 7.2][j % 4]; m.env.speed = 0.; m.journey(s[1] + sin(s[3]) * 13., s[2] + cos(s[3]) * 13., s[3]); P.set_mount(""); await secs(4.)
			var o := W.land.org; var up := false
			for q: Dictionary in W.land.wilds.towns.up.values(): for w_: Array in q.get("told", []): if w_[0] == s[0] and absf(w_[1] - s[1]) < 1.: up = true
			if not up: continue
			await pic("tale_%s" % k); var a: Vector3 = m.tales_.look(s[0]).rotated(Vector3.UP, s[3]); var x: float = s[1] - o.x + a.x + sin(s[3]) * 1.9; var z: float = s[2] - o.y + a.z + cos(s[3]) * 1.9
			P.warp(Vector3(x, W.height(x, z) + .6, z), s[3]); await secs(1.2)
			if m.tales_.seek(P.global_position) == "": lost.append(String(k) + ": nothing to look at"); done = true; break
			m.tales_.act(); await secs(.3); done = true
			if j < 4: await pic("tale_page%d" % j)
			m.ui.open(""); break
		if not done: lost.append(String(k) + ": stands nowhere")
	check("sixteen places by the roads, each with something to look at", Tales.seen.size() == 16, "%d%s" % [Tales.seen.size(), "" if lost.is_empty() else "; " + str(lost)]); check("and each points the way to a great ruin", m.tales_.led == 16 and Trade.maps.size() > 3, "%d do, %d different ruins between them" % [m.tales_.led, Trade.maps.size()])
func ruins(P: Player, W: World) -> void: # the thirty-two great ruins: seen from their lookouts, climbed, read, and every round closes
	var G: Greats = m.greats; m.ui.open(""); Letters.quiet = true; Greats.told = {}; Greats.climbed = {}; Trade.maps = {}; var lost := []; var seen_ := 0; var high := 0; var words := {}; var n := Greats.at.size(); var some := ""
	for a in OS.get_cmdline_user_args(): if a.begins_with("--kind="): some = a.substr(7)
	for i in n:
		var q: Array = Greats.at[i]; if some != "" and q[0] != some: continue
		var name_ := "%s in %s" % [q[0], W.land.zones[Greats.country(W.land, i)].name if Greats.country(W.land, i) >= 0 else "?"]
		m.env.hour = [8., 17.6, 11., 19.2][i % 4]; m.env.speed = 0.; m.journey(q[7] - sin(q[10]) * 6., q[8] - cos(q[10]) * 6., q[10] + PI); P.set_mount(""); P.cyaw = q[10] + PI; P.cpitch = -.02; var s := 0.
		while s < 20. and (G.org != W.land.org or G.nodes.size() <= i or G.nodes[i][2] == null): await m.get_tree().process_frame; s += m.get_process_delta_time()
		await secs(1.4); if G.nodes.size() <= i or G.nodes[i][2] == null: lost.append(name_ + ": not there"); continue
		var o := W.land.org; var top := Vector3(q[2] - o.x, q[5] + G.model(W, "gw_" + String(q[0])).far.get_aabb().end.y * .7, q[3] - o.y); var eye := Vector3(q[7] - o.x, W.height(q[7] - o.x, q[8] - o.y) + 2.4, q[8] - o.y); var clear_ := true
		for k in 60: var v := eye.lerp(top, (k + 1) / 62.); if W.height(v.x, v.z) > v.y + 2.: clear_ = false
		if clear_: seen_ += 1
		else: lost.append(name_ + ": hidden from its lookout")
		await secs(1.6); await pic("gw_%02d_%s_look" % [i, q[0]]); if not Trade.maps.has(Greats.first + i): lost.append(name_ + ": the lookout marks nothing (%.1f m off)" % P.global_position.distance_to(eye))
		m.journey(q[2] + sin(q[4]) * 400., q[3] + cos(q[4]) * 400., q[4]); await secs(3.); o = W.land.org; await pic("gw_%02d_%s_foot" % [i, q[0]])
		var sc := G.mark(i, "secret"); if sc == Vector3.INF: lost.append(name_ + ": no secret"); continue
		P.warp(sc + Vector3.UP * .6); await secs(1.2); var w_ := G.seek(P.global_position); if w_ == "": lost.append("%s: nothing cut in the stone (%.1f m off, ground %.1f)" % [name_, P.global_position.distance_to(sc), W.height(sc.x, sc.z) - sc.y])
		else: G.act(); words[i] = true; await secs(.3); if some != "": pic("gw_%02d_words" % i)
		m.ui.open(""); var vt := G.mark(i, "vantage"); P.warp(vt + Vector3.UP * .8, q[4] + PI); await secs(1.4); if Greats.climbed.has(i): high += 1; await pic("gw_%02d_%s_high" % [i, q[0]])
		else: lost.append("%s: no footing at the height (%.1f m off)" % [name_, P.global_position.distance_to(vt)])
	if some != "": print("    ", lost); return
	var turns := 0
	for r in 4:
		var a0 := range(n).filter(func(i): return int(Greats.at[i][1]) == r); var j: int = a0[0]; var been := {}
		for k in 8: been[Greats.at[j][0]] = true; j = Greats.next[j]
		if j == a0[0] and been.size() == 8: turns += 1
	check("thirty-two great ruins, each seen from its lookout", n == 32 and seen_ == 32, "%d of %d" % [seen_, n]); check("each has a height that can be stood on", high == 32, "%d" % high); check("and words cut in it, in four rounds that close", words.size() == 32 and turns == 4 and Greats.rounds() == 4, "%d read, %d rounds%s" % [words.size(), Greats.rounds(), "" if lost.is_empty() else "; " + str(lost)])
func shatter(P: Player, W: World) -> void: # what stands about in a town of each way of building can be broken with a real blow, and its bell rings
	var X: Loose = m.loose; var R: Fray = m.fray; var seen := {}; var lost := []; var most := 0; m.ui.open(""); Letters.quiet = true
	for t: Dictionary in W.land.ways.towns:
		if seen.has(t.way) or not t.main: continue
		seen[t.way] = true; m.journey(t.x, t.q); P.set_mount(""); await secs(1.5); var T: Towns = W.land.wilds.towns; var k := "t%d" % t.i; var s := 0.
		while s < 25. and not (T.up.has(k) and T.up[k].done): await m.get_tree().process_frame; s += m.get_process_delta_time()
		await secs(2.5); var n := 0; var one = null; var bell = null; var kinds := {}
		for key: String in X.nests: for q: Dictionary in X.nests[key]:
			if q.name == "bell": bell = q
			elif key.begins_with(k): n += 1; kinds[q.kind] = true; if one == null: one = q
		print("    %s: %d things (%s)%s" % [t.way, n, ", ".join(kinds.keys()), ", a bell" if bell else ""]); most = maxi(most, n)
		if bell == null: lost.append(t.way + ": no bell")
		else:
			var b: Vector3 = bell.node.global_position; var out: Vector3 = bell.node.global_basis.z; var was := X.rung; P.warp(b + out * 1.7 + Vector3.UP * .1, atan2(out.x, out.z)); P.cyaw = P.yaw + .5; await secs(.4); R.draw_arm(0); R.swing(); await secs(.5); pic("bell_" + t.way); await secs(.6)
			if X.rung == was: lost.append("%s: the bell is dumb (%.1f m off)" % [t.way, P.global_position.distance_to(b)])
		if one == null: lost.append(t.way + ": nothing to break"); continue
		var o: Vector3 = one.node.global_position; var id: String = one.key; var a: Vector3 = Vector3(t.x - W.land.org.x - o.x, 0, t.q - W.land.org.y - o.z).normalized(); P.warp(o + a * 1.7 + Vector3.UP * .3, atan2(a.x, a.z)); P.cyaw = P.yaw + .4; await secs(.5); pic("pots_" + t.way); R.draw_arm(1); R.swing(); var u := 0.
		while u < 1.6 and not X.gone.has(id): await m.get_tree().process_frame; u += m.get_process_delta_time()
		await secs(.12); pic("smash_" + t.way); if not X.gone.has(id): lost.append("%s: %s would not break (%.1f m off)" % [t.way, one.name, P.global_position.distance_to(o)])
		await secs(1.2); await pic("bits_" + t.way); R.draw_arm(-1)
	check("pots, crates and barrels break, and every town has a bell", lost.is_empty() and seen.size() == 7, "%d towns, %d broken, %d rung%s" % [seen.size(), X.broke, X.rung, "" if lost.is_empty() else "; " + str(lost)])
func errands(P: Player, W: World) -> void: # every one of the thirty-two, from the first word to the last
	var E: Errand = m.errand; Letters.quiet = true; m.ui.open(""); m.env.speed = 0; var lost := []; var whole := 0; var far_ := 0.; var ab := ""; var bag_ := Trade.bag.duplicate()
	for a_ in OS.get_cmdline_user_args(): if a_.begins_with("--who="): ab = a_.substr(6)
	for i in Errand.ALL.size():
		if ab != "" and not str(i) in ab.split(","): continue
		Errand.got = {}; m.env.hour = 15.; var c := E.seat(i); var name_: String = W.land.zones[i].name; m.journey(c[0] + 7., c[1] + E.front(i) + 13.); await secs(2.6); var s := 0.
		while s < 12. and (E.stand != i or E.spot == Vector3.ZERO): await secs(.2); s += .2
		if E.stand != i: lost.append(name_ + ": nobody there"); continue
		P.set_mount(""); P.warp(E.spot + Vector3(1.5, .6, 1.7), 0.); P.cyaw = -.3; await secs(1.2); m.ui.hush = 0.; if E.seek(P.global_position) == "": lost.append("%s: cannot be spoken to (%.1v, %s)" % [name_, P.global_position - E.spot, P.on_g]); continue
		pic("errand_%02d" % i); E.act(); await secs(.3); var n := 0; var ok_ := Errand.got.has(i)
		while ok_ and Errand.got[i][0] != Errand.END and n < 6:
			n += 1; var st := E.step(i); var was: int = Errand.got[i][0]; if st.is_empty(): was = -1
			else: var g := E.goal(i); far_ = maxf(far_, g.distance_to(Vector2(c[0], c[1]))); if E.line() == "" or "%" in E.asks(i): lost.append(name_ + ": no word of what to do")
			match st[0] if st.size() else "back":
				"find": var g := E.goal(i); m.journey(g.x + 20., g.y); await secs(2.2)
				"town": E.asked(E.town_of(i))
				"lamp": Fray.lit[Vector2i(1 << 21, i)] = [c[0], c[1], c[2]]; await secs(.8)
				"night":
					if E.stand != i or P.global_position.distance_to(E.spot) > 40.: m.journey(c[0] + 7., c[1] + E.front(i) + 13.); await secs(2.6)
					m.env.hour = 22.; await secs(.8)
				"high": P.warp(Vector3(c[0] - W.land.org.x, c[2] + st[1] + 20., c[1] - W.land.org.y)); await secs(.7)
				_:
					if st.size(): Trade.bag = {"Oak log": 40, "Iron ore": 40, "Perch": 40}; for k in Trade.ORE: Trade.bag[k] = 40
					if st.size(): for k in Trade.FISH: Trade.bag[k] = 40
					if P.global_position.distance_to(E.spot) > 4.: m.journey(c[0] + 7., c[1] + E.front(i) + 13.); await secs(2.6); s = 0.; while s < 10. and (E.stand != i or E.spot == Vector3.ZERO): await secs(.2); s += .2
					P.set_mount(""); P.warp(E.spot + Vector3(0, .6, 1.9), 0.); await secs(.8); m.ui.hush = 0.; E.act(); await secs(.3 if st.is_empty() or n < Errand.ALL[i].steps.size() else 3.8)
			Fray.lit.erase(Vector2i(1 << 21, i)); if was >= 0 and Errand.got[i][0] == was: lost.append("%s: stuck at '%s'" % [name_, E.asks(i)]); break
		var fine: bool = ok_ and Errand.got[i][0] == Errand.END; whole += int(fine)
		if fine and i in [1, 16, 22, 26]: m.env.hour = 21.4; P.warp(E.spot + Vector3(0, .6, 45.), 0.); await secs(5.); m.ui.hush = 0.; pic("errand_done_%02d" % i); await secs(.6)
		if not fine: lost.append(name_ + ": not finished")
	check("the errands of the countries can be done", lost.is_empty() and whole > 0, "%d of 32, the furthest step %.0f km off%s" % [whole, far_ / 1000., "" if lost.is_empty() else "; " + str(lost)]); Errand.got = {}; Trade.bag = bag_
func champs(P: Player, W: World) -> void: # whoever stands alone in each country: woken, fought until he stops holding back, put out. `--who=thorn,jade` only those
	var R: Fray = m.fray; Letters.quiet = true; m.ui.open(""); m.env.speed = 0; var had: Dictionary = Skills.xp.duplicate(); var was: Dictionary = Fray.lit.duplicate(); R.hard = true; var only := []; var lost := []; var said := {}; var n := 0
	for a in OS.get_cmdline_user_args(): if a.begins_with("--who="): only = Array(a.get_slice("=", 1).split(","))
	for id: String in Champs.ALL:
		if only.size() and not only.has(id): continue
		if not Champs.made(id): lost.append(id + ": not made yet"); continue
		var v: Array = []; for q: Array in Vistas.load_(): if q.size() > 7 and Vistas.KEY[int(q[0])] == id: v = q
		if v.is_empty(): lost.append(id + ": stands nowhere"); continue
		var k := Fray.old(Champs.num(id)); Fray.lit.erase(k); if R.camps.has(k): R.strike_camp(k)
		n += 1; m.env.hour = [15., 9., 17.5, 12.][n % 4]; m.journey(v[6] + 15., v[7] + 15.); P.set_mount(""); await secs(3.5)
		if not R.camps.has(k) or R.camps[k].foes.is_empty(): lost.append(id + ": nobody there"); continue
		var f: Foe = R.camps[k].foes[0]; if absf(f.global_position.y - f.hover() - R.floor_(f.global_position)) > 1.6: lost.append(id + ": not on the ground")
		R.hp = 100.; R.sips = 3; R.glow = 0.; R.taken = 0.; R.by = {}; Skills.xp.blade = 24000.; R.draw_arm(n % 3); R.bot = .9; var t := 0.; var falls := 0; var dn := false; var blows := {}; var last := ""; var turned := false; var left := 1.; pic("champ_%s_0" % id)
		while t < 200. and is_instance_valid(f) and f.state != "dead" and falls < 5:
			await secs(.1); t += .1; if not is_instance_valid(f): break
			if R.down > 0. and not dn: dn = true; falls += 1
			if R.down <= 0.: dn = false
			left = f.hp / f.full; if f.turned and not turned: turned = true; pic("champ_%s_1" % id)
			if f.state != last: last = f.state; if last == "blow": blows[f.mv[0]] = blows.get(f.mv[0], 0) + 1
		var won := not is_instance_valid(f) or f.state == "dead"; R.bot = 0.; P.auto_in = Vector2.ZERO; await secs(2.5); await pic("champ_%s_2" % id); said[id] = "%ds %d falls %d harm %s" % [int(t), falls, int(R.taken), str(blows)]; print("    ", id, " ", said[id])
		if not won: lost.append("%s: %d%% left of it after %d s" % [id, int(left * 100.), int(t)]); continue
		if not turned: lost.append(id + ": never stopped holding back")
		if not Champs.beaten(id): lost.append(id + ": his lamp is dark")
		var arm := ""; for a in Armoury.ALL: if Armoury.ALL[a][7] == ["champ", id]: arm = a
		if arm == "" or not Armoury.has(arm) or not m.armoury.due(arm): lost.append(id + ": leaves nothing")
	check("the champions of the countries", lost.is_empty() and n > 0, "%d fought; %s" % [n, str(lost)]); Skills.xp = had; Fray.lit = was; R.hard = false; R.draw_arm(-1)
func lords(P: Player, W: World) -> void: # the four lords of the wide world, each fought at its own lamp
	var R: Fray = m.fray; Letters.quiet = true; m.ui.open(""); m.env.speed = 0; m.env.hour = 15.; var had: Dictionary = Skills.xp.duplicate(); var was: Dictionary = Fray.lit.duplicate(); R.hard = true
	for i in range(12, Fray.OLD.size()):
		if Array(OS.get_cmdline_user_args()).any(func(a_): return a_.begins_with("--who=") and a_ != "--who=" + Fray.OLD[i][2]): continue
		var O: Array = Fray.OLD[i]; var k := Fray.old(i); Fray.lit.erase(k); if R.camps.has(k): R.strike_camp(k)
		m.journey(O[0].x + 15., O[0].y + 15.); P.set_mount(""); await secs(4.); var nm: String = Foe.KIND[O[2]].name
		if not R.camps.has(k) or R.camps[k].foes.is_empty(): check(nm + " keeps a lamp", false, "nobody there"); continue
		var f: Foe = R.camps[k].foes[0]; check(nm + " keeps a lamp", absf(f.global_position.y - f.hover() - R.floor_(f.global_position)) < 1.6, "%.0f m tall, %d to strike off, %.0f m away" % [f.D.h, int(f.full), f.global_position.distance_to(P.global_position)])
		R.hp = 100.; R.sips = 3; R.glow = 0.; R.taken = 0.; R.by = {}; Skills.xp.blade = 24000.; R.draw_arm(i % 3); R.bot = .9; var t := 0.; var falls := 0; var dn := false; var blows := {}; var last := ""; var left := 1.; var spent := {}; pic("lord_%s0" % O[2])
		while t < 240. and is_instance_valid(f) and f.state != "dead" and falls < 4:
			await secs(.1); t += .1; if not is_instance_valid(f): break
			left = f.hp / f.full; spent[f.state] = spent.get(f.state, 0) + 1
			if R.down > 0. and not dn: dn = true; falls += 1
			if R.down <= 0.: dn = false
			if f.state != last: last = f.state; if last == "blow": blows[f.mv[0]] = blows.get(f.mv[0], 0) + 1; if blows.size() == 2 and not has_meta(O[2]): set_meta(O[2], 1); pic("lord_%s1" % O[2])
		var won := not is_instance_valid(f) or f.state == "dead"; R.bot = 0.; P.auto_in = Vector2.ZERO; await secs(3.); check(nm + " can be beaten, and its lamp burns", won and Fray.lit.has(k), "%.0f s, %d falls, %d harm %s, blows %s%s" % [t, falls, int(R.taken), str(R.by), str(blows), "" if won else "; %.0f%% left of it; %s" % [left * 100., str(spent)]]); await pic("lord_%s2" % O[2])
	Skills.xp = had; Fray.lit = was; R.hard = false; R.draw_arm(-1)
func _ship(kind: int, line := -1) -> Array: # a ship of this sort that is about: [name, what is known of it]
	for k in m.ships.up: if m.ships.want.has(k) and int(m.ships.want[k][0]) == kind: return [k, m.ships.up[k]]
	return []
func _still(P: Player, no: int, t: float) -> Array: # does it keep one where one stands? [metres slid across the deck, metres gone over the ground, always on its feet]
	var S: Ships = m.ships; var l0: Vector3 = S.carrier(no).affine_inverse() * P.global_position; var a := P.global_position + Vector3(W_().x, 0, W_().y); var feet := true; var s := 0.
	while s < t: await m.get_tree().process_frame; s += minf(m.get_process_delta_time(), .05); feet = feet and P.on_g and P.deck == no
	if not S.carries(no): return [999., 0., false]
	return [l0.distance_to(S.carrier(no).affine_inverse() * P.global_position), a.distance_to(P.global_position + Vector3(W_().x, 0, W_().y)), feet]
func _beside(P: Player, no: int) -> void: # on the wing anywhere about a ship under way: does one go along with it?
	var n: Node3D = m.ships.by_no[no][0]; var b: AABB = n.get_child(0).mesh.get_aabb(); var mid := b.get_center(); var bad_ := []; P.auto_in = Vector2.ZERO
	for q in [["under a wing", Vector3(b.end.x * .7, b.position.y - 5., mid.z)], ["over the mast", Vector3(mid.x, b.end.y + 5., mid.z)], ["behind the stern", Vector3(mid.x, mid.y, b.end.z + 6.)], ["before the bow", Vector3(mid.x, mid.y, b.position.z - 6.)], ["off to the side", Vector3(b.position.x - 7., mid.y, mid.z)]]:
		P.set_mount("griffin"); P.warp(n.global_transform * q[1], n.global_rotation.y); P.velocity = Vector3.ZERO; await secs(.5); var l0 := n.global_transform.affine_inverse() * P.global_position; var g0 := P.global_position; await secs(5.)
		if not m.ships.carries(no): bad_.append("the ship has gone"); break
		var l1 := n.global_transform.affine_inverse() * P.global_position; if P.deck != no or l0.distance_to(l1) > 1.2 or g0.distance_to(P.global_position) < 4.: bad_.append("%s: slid %.1f m, went %.0f m, held by %d" % [q[0], l0.distance_to(l1), g0.distance_to(P.global_position), P.deck])
	await pic("sail_wing"); check("on the griffin one is carried along anywhere about her", bad_.is_empty(), str(bad_))
	P.warp(n.global_transform * Vector3(mid.x, b.end.y + 40., mid.z), 0.); await secs(.4); check("and let go further off", P.deck < 0, "%d" % P.deck); P.set_mount("")
func W_() -> Vector2: return m.world.land.org
func sails(P: Player, W: World) -> void: # boats and skyships carry people: every way aboard, and every sort of deck
	var S: Ships = m.ships; P.set_mount(""); m.env.speed = 0.; var all: float = TAU * Ships.HOME[0][2] / Ships.STOP[4] + Ships.STOP[3] + Ships.STOP[2]
	S.clock = all * 3. - 12.; var st := S.stop(17., -4.); var sq := S.stop(); P.warp(Vector3(st.x, W.height(st.x, st.y) + .1, st.y), atan2(st.x - sq.x, st.y - sq.y)); m.ui.open(""); m.env.hour = 16.5; P.cpitch = .22; P.zoom_t = 7.; await secs(6.); m.ui.open(""); await secs(.2); await pic("sail_come"); await secs(9.); await pic("sail_stop"); P.cpitch = -.2
	var f := _ship(4); check("the ferry stops outside the city", f.size() > 0 and S.ferry(S.want[f[0]][1])[2] >= 0. if f.size() else false); if f.is_empty(): return
	while S.lowered(S.want[f[0]], 0) < 1.: await m.get_tree().process_frame
	var c: Node3D = f[1][5][0]; var g := W.height(c.position.x, c.position.z); check("its cradle comes down to the ground", absf(c.position.y - g - .31) < .12, "%.2f m up" % (c.position.y - g))
	var side := c.transform * Vector3(4., 0, 0); P.warp(Vector3(side.x, W.height(side.x, side.z) + .1, side.z)); await secs(.3); var to := c.position - P.global_position; P.yaw = atan2(-to.x, -to.z); P.auto_in = Vector2(0, 1); await secs(.66); P.auto_in = Vector2.ZERO; await secs(.3); await pic("sail_cradle")
	var no: int = f[1][3]; check("one can step on", P.deck == no + 1 and P.on_g, "deck %d, %.2f above its floor" % [P.deck, P.global_position.y - c.position.y])
	while S.lowered(S.want[f[0]], 0) > .5: await m.get_tree().process_frame
	await pic("sail_rise"); while S.lowered(S.want[f[0]], 0) > 0.: await m.get_tree().process_frame
	await secs(.3); check("and is lifted to the rail", P.deck == no + 1 and P.on_g and P.global_position.y > g + 30., "%.1f m up" % (P.global_position.y - g)); await pic("sail_rail")
	to = (f[1][0] as Node3D).transform * Vector3(0, 6, -11.) - P.global_position; P.yaw = atan2(-to.x, -to.z); P.auto_in = Vector2(0, 1); await secs(.9); P.auto_in = Vector2.ZERO; await secs(.8)
	var l: Vector3 = S.carrier(no).affine_inverse() * P.global_position; check("and steps over onto the deck", P.deck == no and P.on_g and l.y > 5. and l.y < 6.5, "%.1f, %.1f, %.1f as the ship sees it" % [l.x, l.y, l.z])
	P.zoom_t = 20.; var fw := InputEventMouseButton.new(); fw.button_index = MOUSE_BUTTON_WHEEL_DOWN; fw.pressed = true; for i in 40: P._unhandled_input(fw)
	P.cpitch = -.25; await secs(3.); var hull: AABB = S.by_no[no][0].get_child(0).mesh.get_aabb(); var eye_: Vector3 = (S.by_no[no][0] as Node3D).global_transform.affine_inverse() * P.cam.global_position; await pic("sail_far"); check("the whole ship can be seen from her own deck", P.cdist > 120. and not hull.has_point(eye_), "%.0f m out" % P.cdist)
	P.zoom_t = 24.; await secs(2.); eye_ = (S.by_no[no][0] as Node3D).global_transform.affine_inverse() * P.cam.global_position; check("and the eye never rests inside her", not hull.has_point(eye_), "%.0f m out" % P.cdist); await pic("sail_mid")
	P.zoom_t = 9.; await secs(6.); await pic("sail_deck"); var r: Array = await _still(P, no, 20.); check("the ferry carries one off", r[2] and r[0] < .25 and r[1] > 80., "slid %.2f m while going %.0f m, always on deck: %s" % r)
	to = (f[1][0] as Node3D).transform.basis.z; P.yaw = atan2(-to.x, -to.z); var y0 := P.global_position.y; var v0: Vector3 = S.carrier(no).affine_inverse() * P.global_position; P.velocity.y = 8.2; P.on_g = false; await secs(1.2); var v1: Vector3 = S.carrier(no).affine_inverse() * P.global_position; check("a jump comes down where it went up", P.on_g and P.deck == no and v0.distance_to(v1) < .4, "%.2f m off" % v0.distance_to(v1))
	to = (f[1][0] as Node3D).transform * Vector3(2.9, 6, -10.) - P.global_position; P.yaw = atan2(-to.x, -to.z); P.auto_in = Vector2(0, 1); await secs(to.length() / 6. - .05); to = (f[1][0] as Node3D).transform.basis.z; P.yaw = atan2(-to.x, -to.z); await secs(3.2); P.auto_in = Vector2.ZERO; await secs(.3); l = S.carrier(no).affine_inverse() * P.global_position; check("one can walk about on it", P.deck == no and P.on_g and l.z > v1.z + 8., "%.1f, %.1f, %.1f" % [l.x, l.y, l.z])
	await secs(30.); P.cpitch = -.25; P.zoom_t = 12.; await secs(.9); await pic("sail_high"); check("and it takes one high above the city", P.deck == no and P.global_position.y > 150., "%.0f m" % P.global_position.y)
	# one above a town far away
	var T: Dictionary = S.moor[3]; m.journey(T.x + cos(T.a) * (T.r + 24.), T.q - sin(T.a) * (T.r + 24.)); await secs(4.); f = _ship(3); check("one lies above a town", f.size() > 0)
	if f.size():
		no = f[1][3]; var t0 := 0.; while S.lowered(S.want[f[0]], no) < 1. and t0 < 60.: await m.get_tree().process_frame; t0 += m.get_process_delta_time()
		c = f[1][5][0]; P.warp(c.position + Vector3.UP * .1); await secs(.5); check("its cradle is down, and holds", P.deck == no + 1 and P.on_g); await pic("sail_town")
		t0 = 0.; while S.lowered(S.want[f[0]], no) > 0. and t0 < 60.: await m.get_tree().process_frame; t0 += m.get_process_delta_time()
		to = (f[1][0] as Node3D).transform * Vector3(0, 6, -11.) - P.global_position; P.yaw = atan2(-to.x, -to.z); P.auto_in = Vector2(0, 1); await secs(.9); P.auto_in = Vector2.ZERO; await secs(.6); check("and leads aboard", P.deck == no and P.on_g); await pic("sail_town2")
	# one under way, landed on from above
	var A: Array = S.air[5]; var at0: Array = []; for i in S.many(A): at0 = S.at([2, A, i]); break
	m.journey(at0[0], at0[2]); await secs(1.); at0 = S.at([2, A, 0]); P.warp(Vector3(at0[0] - W_().x, at0[1] + 12., at0[2] - W_().y)); P.set_mount("griffin"); var t1 := 0.
	while t1 < 6. and not (P.on_g and P.deck >= 100): await m.get_tree().process_frame; t1 += minf(m.get_process_delta_time(), .05); at0 = S.at([2, A, 0]); P.velocity = Vector3(at0[3], 0, at0[4]) * (0. if P.deck >= 100 else 17.) + Vector3.DOWN * 5.
	P.velocity = Vector3.ZERO; P.set_mount(""); await secs(1.); no = P.deck; check("a griffin can land on one under way", no >= 100 and P.on_g, "deck %d" % no); if no >= 100: r = await _still(P, no, 12.); await pic("sail_way"); check("and it carries one on", r[2] and r[0] < .3 and r[1] > 150., "slid %.2f m while going %.0f m, always on deck: %s" % r)
	if no >= 100: await _beside(P, no)
	# at sea
	for kind in [1, 0]:
		var q: Array = []; for v in S.sea.values(): for s in v: if int(s[3]) == kind and q.is_empty(): q = s
		var p := S.at([kind, q]); m.journey(p[0] + p[3] * 30., p[2] + p[4] * 30.); await secs(3.); f = []; for k in S.up: if S.want.has(k) and S.want[k][1] == q: f = [k, S.up[k]]
		var nm: String = ["sloop", "galleon"][kind]; check("a %s is about" % nm, f.size() > 0); if f.is_empty(): continue
		no = f[1][3]; var n: Node3D = f[1][0]; var w := n.transform * Vector3(Ships.HULL[kind][0] + 4., 0, 1.); P.warp(Vector3(w.x, -1., w.z)); await secs(.3); await pic("sail_swim%d" % kind); check("one in the water beside the %s can climb up" % nm, P.swim and S.seek(P.global_position) == no, "swims: %s" % P.swim)
		P.board(no); await secs(1.1); await pic("sail_climb%d" % kind); t1 = 0.; while P.haul.size() and t1 < 9.: await m.get_tree().process_frame; t1 += minf(m.get_process_delta_time(), .05)
		await secs(.5); r = await _still(P, no, 8.); l = S.carrier(no).affine_inverse() * P.global_position; check("and stands on the %s" % nm, r[2] and r[0] < .3 and r[1] > 15., "slid %.2f m while going %.0f m, always on deck: %s" % r); await pic("sail_sea%d" % kind)
	# and in harbour
	var H := -1; for i in Finds.all.size(): if Finds.all[i][0] == "harbour" and int(Finds.all[i][6]) > 4: H = i; break
	if H >= 0:
		var p := S.at([5, Finds.all[H], 1. if H % 2 else -1.]); m.journey(p[0], p[2]); await secs(4.); f = _ship(5); check("a ship lies in harbour", f.size() > 0); if f.size(): no = f[1][3]; var w: Vector3 = (f[1][0] as Node3D).transform * Vector3(-(Ships.HULL[1][0] + 3.) * (1. if H % 2 else -1.), 0, 0); P.warp(Vector3(w.x, maxf(W.height(w.x, w.z), 0.) + 2., w.z)); await secs(.5); check("and can be boarded", S.seek(P.global_position) == no); P.board(no); await secs(4.); check("from the quay", P.deck == no and P.on_g); await pic("sail_quay")
func swift(P: Player, W: World) -> void: # the griffin at its fastest, climbing and diving: which frames take too long, and what was done in them
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); m.env.speed = 0.; m.env.hour = 15.
	var dr := [0, 0.]; RenderingServer.frame_pre_draw.connect(func(): dr[0] = Time.get_ticks_usec()); RenderingServer.frame_post_draw.connect(func(): dr[1] = (Time.get_ticks_usec() - dr[0]) / 1000.)
	for leg in [["island", 700., 330., -PI * .5], ["city", 1500., 900., .6], ["second", -7200., 300., 1.2], ["wide", -48000., -52000., .8], ["woods", 60000., 30000., 2.2], ["woods2", 61000., 27500., 2.2], ["coast", 20000., -60000., 4.], ["chief", 180900., -43440., PI * .5], ["sands", -137824., 13300., 0.]]:
		if Array(OS.get_cmdline_user_args()).any(func(a_): return a_.begins_with("--leg=") and not leg[0] in a_.substr(6).split(",")): continue
		if absf(leg[1]) > 10000.: m.journey(leg[1], leg[2])
		else:
			if W.land.org != Vector2.ZERO: m.journey(0., 0.)
			P.warp(Vector3(leg[1], W.height(leg[1], leg[2]) + 60., leg[2]))
		P.set_mount("griffin"); P.stage.griffin = 3; P.yaw = leg[3]; P.cyaw = P.yaw; await secs(5.); var L := []; var ms := []; var t := 0.; W.slow_log = []; var last := Time.get_ticks_usec(); P.auto_in = Vector2(0, 1)
		var jobs: Callable = func(): return W.stream_q.size()
		while t < 30.:
			var climb: bool = fmod(t, 10.) < 5.; P.global_position.y += (34. if climb else -34. if P.global_position.y > W.height(P.global_position.x, P.global_position.z) + 30. else 0.) * minf(m.get_process_delta_time(), .05)
			W.slow_log.clear(); var pp: int = m.tour._pipes(); await m.get_tree().process_frame; var now := Time.get_ticks_usec(); var d := (now - last) / 1000.; last = now; t += d * .001; ms.append(d)
			L.append([d, t, climb, P.global_position.y, Performance.get_monitor(Performance.TIME_PROCESS) * 1000., Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000., RenderingServer.viewport_get_measured_render_time_gpu(m.get_viewport().get_viewport_rid()), jobs.call(), m.tour._pipes() - pp, dr[1], str(W.slow_log.duplicate())])
		P.auto_in = Vector2.ZERO; var s := ms.duplicate(); s.sort(); var mid: float = s[s.size() / 2]; var slow := 0; for d in ms: if d > mid * 2. and d > 20.: slow += 1
		print("swift %-7s middle %.1f ms   99%% %.1f   worst %.1f   frames over twice the middle and 20 ms: %d in 30 s, video memory %.2f GB" % [leg[0], mid, s[int(s.size() * .99)], s[-1], slow, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1073741824.])
		L.sort_custom(func(x, y): return x[0] > y[0]); for q in L.slice(0, 12): print("swift    %6.1f ms at %4.1f s  climbing %s  height %4.0f   scripts %5.1f  physics %5.1f  gpu %5.1f  waiting %d  shaders %d  handing over %.1f  %s" % q)
	W.slow_log = null
func _mouse(at: Vector2, b := 0, down := false, twice := false, by := Vector2.ZERO) -> void: # as if by hand, in the measure of the interface
	var vp: Viewport = m.get_viewport(); var x: Transform2D = vp.get_final_transform(); var e: InputEventMouse
	if b: var q := InputEventMouseButton.new(); q.button_index = b; q.pressed = down; q.double_click = twice; e = q
	else: var q := InputEventMouseMotion.new(); q.relative = x.basis_xform(by); q.button_mask = MOUSE_BUTTON_MASK_LEFT if down else 0; e = q
	e.position = x * at; e.global_position = e.position; var deaf: bool = vp.gui_disable_input; vp.gui_disable_input = false; vp.push_input(e); vp.gui_disable_input = deaf; await m.get_tree().process_frame
func atlas(P: Player, W: World) -> void: # the map as a window of its own: everything one does with it, by mouse, while the hero walks on
	var A = m.ui.atlas; m.env.hour = 11.; m.ui.open(""); P.warp(Vector3(700, W.height(700, 330) + .1, 330), -PI / 2); await secs(1.); A.small = false; A._take(); A.hide(); A.toggle(); await secs(.4)
	check("M opens the map without stopping anything", A.visible and not P.ui_open and A.leaf == "map"); await pic("at_large"); var p0 := P.global_position; P.auto_in = Vector2(0, 1); await secs(2.); check("one walks on with it open", p0.distance_to(P.global_position) > 8., "%.1f m" % p0.distance_to(P.global_position)); await pic("at_walk")
	var vp_: Viewport = m.get_viewport(); var deaf_: bool = vp_.gui_disable_input; vp_.gui_disable_input = false # going deaf in between lets go of whatever is held
	var q0: Vector2 = A.position; await _mouse(q0 + Vector2(260, 14), 1, true); A.moving = true; for i in 10: await _mouse(q0 + Vector2(260 - i * 12., 14 - i * 6), 0, true, false, Vector2(-12, -6)); A.moving = true
	await _mouse(A.position + Vector2(260, 14), 1, false); vp_.gui_disable_input = deaf_; check("its bar moves it, and it remembers", A.position.distance_to(q0) > 60. and (A.rects.big.position as Vector2).distance_to(A.position) < 1., "%s to %s" % [q0, A.position])
	A._grip_test(Vector2i(1, 1), A.position + A.size - Vector2(300, 120)); var s1: Vector2 = A.size; check("its corner sizes it", s1.x < 960. and s1.y < 520., "%s" % s1)
	await secs(.2); var z0: float = A.L.map.z; var c: Vector2 = A.position + A.clip.position + A.clip.size * .5; for i in 6: await _mouse(c, MOUSE_BUTTON_WHEEL_UP, true)
	check("the wheel magnifies it", A.L.map.z > z0 * 2.5, "%.2f to %.2f" % [z0, A.L.map.z]); var mid: Vector2 = A.L.map.off + A._hero() * A.L.map.z; check("with the hero in the middle", mid.distance_to(A.clip.size * .5) < 40., "%.0f off" % mid.distance_to(A.clip.size * .5)); await secs(.3); await pic("at_zoom")
	var o0: Vector2 = A.L.map.off; await _mouse(c, 1, true); A.panning = true
	for i in 6: A.panning = true; await _mouse(c + Vector2(20, 9) * (i + 1), 0, true, false, Vector2(20, 9))
	await _mouse(c + Vector2(120, 54), 1, false); var went: float = (A.L.map.off as Vector2).distance_to(o0); check("it can be drawn about", went > 60. and not A.follow, "%.0f" % went); await secs(.3); await pic("at_pan")
	P.auto_in = Vector2.ZERO; A.follow = false; A.size = Vector2(1000, 560); A._zoom(1., A.clip.size * .5); await secs(.2); var goal := Vector2(-460., 120.); var sp: Vector2 = A.position + A.clip.position + A.L.map.off + m.ui._chart(goal.x, goal.y) * A.L.map.z; await _mouse(sp, 1, true); await _mouse(sp, 1, false); await secs(.4); check("one click goes nowhere", Vector2(P.global_position.x, P.global_position.z).distance_to(goal) > 300.)
	await _mouse(sp, 1, true, true); await _mouse(sp, 1, false); await secs(1.5); check("two clicks travel", Vector2(P.global_position.x, P.global_position.z).distance_to(goal) < 15. and A.visible, "%.1f m off" % Vector2(P.global_position.x, P.global_position.z).distance_to(goal))
	A.resize_(); A.follow = true; await secs(.5); check("there is a small one", A.size.x < 500.); P.set_mount("griffin"); P.stage.griffin = 3; P.auto_in = Vector2(0, 1); await secs(3.); A._zoom(3., A.clip.size * .5); await secs(.5); await pic("at_small")
	m.journey(-48000., -52000.); await secs(3.); check("it turns to the leaf one is on", A.leaf == "wide" and A.visible, A.leaf); P.auto_in = Vector2(0, 1); await secs(2.); A._zoom(6., A.clip.size * .5); await secs(.5); await pic("at_small2"); A.resize_(); A._zoom(3., A.clip.size * .5); await secs(.6); await pic("at_wide"); A.show_leaf("patch"); A.follow = false; await secs(.4); await pic("at_patch")
	A.hide(); await secs(.2); check("and it goes away again", not A.visible)
func caves(P: Player, W: World) -> void: # every way through every cave on foot, from the open to the open. `--caves`, or `--caves --only=ID`
	var C: Caves = m.caves; m.ui.open(""); m.env.hour = 12.; m.env.speed = 0.; Caves.seen.clear(); var only := ""; for a in OS.get_cmdline_user_args(): if a.begins_with("--only="): only = a.substr(7)
	for i in Caves.D.size():
		var q: Dictionary = Caves.D[i]; if only != "" and q.id != only: continue
		if DisplayServer.get_name() == "headless" and q.has("tomb"): Land.still = q.org[1]
		var k := 0
		for w: Array in q.ways:
			k += 1; var L := []; var d0 := 0.; var last := Vector3(1e9, 0, 0)
			for n: Array in w:
				var v := Vector3(n[0], n[1], n[2]); if v.distance_to(last) > 5. or n == w[-1]: L.append([v.x, v.y, v.z]); last = v
			P.set_mount(""); m.journey(L[0][0], L[0][2], 0.); var o := W.land.org; P.warp(Vector3(L[0][0] - o.x, L[0][1] + .6, L[0][2] - o.y)); P.velocity = Vector3.ZERO; await secs(1.5)
			var t := 0.; while (not C.up.has(i) or C.up[i].next < C.up[i].got.size() or C.up[i].task >= 0 or C.up[i].hard.size() or C.up[i].put.size()) and t < (120. if DisplayServer.get_name() == "headless" else 15.): await secs(.25); t += .25
			P.warp(Vector3(L[0][0] - o.x, L[0][1] + .6, L[0][2] - o.y)); await secs(.5); d0 = P.global_position.y - L[0][1]
			var s := await along(P, Transform3D(Basis.IDENTITY, Vector3(-o.x, 0, -o.y)), L); await pic("cave_%s_%d" % [q.id, k]); check("%s, way %d, is walked from end to end" % [q.name, k], s == "", s if s != "" else "%.0f m" % (Vector3(L[0][0], 0, L[0][2]).distance_to(Vector3(L[-1][0], 0, L[-1][2]))))
		check("and it says its name", Caves.seen.has(q.id))
		for l: Array in q.pools: if Caves.base(q) != 3:
			P.warp(Vector3(l[0] - W.land.org.x, l[1] + .5, l[2] - W.land.org.y)); await secs(2.5); check("one swims in its water", P.swim and absf(P.global_position.y - l[1]) < 2.2, "%.1f above it" % (P.global_position.y - l[1]))
