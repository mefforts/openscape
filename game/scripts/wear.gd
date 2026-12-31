class_name Wear extends Node
## What the hero has on. Hats, backs and shoulders (models wr_*, tools/wear.py) are earned, not bought, save a few that merchants keep under the counter. O opens the wardrobe. Kept in user://wear.cfg.
## what it is, what is said of it, how one comes by it: [of what, how many]
const ALL := {
	h_hive = ["The Queen's Lodger", "She has the top floor. You have the stairs.", ["shop", 180]],
	h_brim = ["Table for Two", "Save the other apple. Someone always turns up.", ["shop", 260]],
	b_sledge = ["Downhill Fare", "The walk up is included.", ["shop", 240]],
	h_peak = ["First Ascent", "Please hold still. They're nearly there.", ["shop", 320]],
	s_flask = ["Last Light", "One for tonight. One for the long way home.", ["shop", 340]],
	h_prism = ["High Noon", "The floor gets a rather nice rainbow.", ["shop", 420]],
	b_kite = ["Return of Spring", "The first swallow came back for its string.", ["shop", 300]],
	s_reel = ["A Little Slack", "Let the sky have another yard.", ["shop", 220]],
	b_maps = ["Local Knowledge", "All three agree on the bakery.", ["shop", 280]],
	h_globe = ["The Short Passage", "Home again before the tea goes cold.", ["shop", 460]],
	b_jar = ["Night School", "They've learnt to take turns being the moon.", ["shop", 360]],
	s_caps = ["The Last Bus", "Wait for the little fellow. He's paid.", ["shop", 240]],
	s_door = ["Open House", "Knock on the left. The right one's asleep.", ["shop", 480]],
	h_pot = ["A Quiet Retirement", "After six sieges, it was glad of the rain.", ["shop", 260]],
	h_lantern = ["Waylamp Helm", "It thinks you are a road.", ["lamps", 3]],
	h_antler = ["Rootcrown", "It was growing there anyway.", ["deep", "rootcellar"]],
	h_note = ["The Last Note", "If you hum, it hums back.", ["deep", "icehall"]],
	h_glass = ["Quarter To", "You are always slightly early.", ["deep", "sundial"]],
	h_bloom = ["Under Glass", "Water twice a week. It will remind you.", ["deep", "glasshouse"]],
	h_diver = ["Diver's Bell", "Everybody sounds further away. It is restful.", ["deep", "lampworks"]],
	h_crown = ["Crown of Candles", "Do not nod.", ["lamps", 15]],
	h_moth = ["Moth Mask", "You have been looking at lights differently.", ["gifts", 4]],
	h_witch = ["The Crooked Hat", "The bird was asleep when you bought it.", ["coins", 300]],
	h_mason = ["Mason's Helm", "Nobody has ever hit you on the head twice.", ["deep", "kiln"]],
	h_heron = ["Heron Helm", "Good for looking down on people, kindly.", ["wonders", 12]],
	h_kettle = ["Kettle, Worn Proudly", "It will be ready in a minute.", ["coins", 200]],
	h_halo = ["His Lanterns", "He asked you to keep them moving.", ["keeper", 1]],
	b_wings = ["Glass Wings", "They do not work. They have never needed to.", ["lamps", 25]],
	b_clock = ["Grandfather", "He keeps you on time. He keeps everybody on time.", ["skills", 60]],
	b_post = ["The Whole Round", "Letters for everybody, and one for you at the bottom.", ["letters", 10]],
	b_quiver = ["Six Kites", "For emergencies.", ["marks", 6]],
	b_kiln = ["Little Kiln", "Warm in the small of the back.", ["felled", 100]],
	b_shell = ["Shell With a Door", "Somebody is in. They would rather not say who.", ["gifts", 8]],
	s_leaf = ["Bronze Oak", "It turns in autumn, a little.", ["lamps", 1]],
	s_lamp = ["Streetlamps", "People feel safer walking behind you.", ["lamps", 8]],
	s_stone = ["Capstones", "The moss was included.", ["felled", 30]],
	s_bell = ["Nested Bells", "You will never surprise anybody again.", ["coins", 350]],
	s_drake = ["Sleeping Drakes", "They wake up for soup.", ["friends", 2]],
	s_cloud = ["Small Weather", "It only ever rains gold, and only a bit.", ["marks", 12]],
	b_hut = ["Leave the Lamp On", "Somebody might still come home to it.", ["lord", 12]],
	h_noon = ["The Other Half", "She would like it back one day. Not today.", ["lord", 13]],
	s_garden = ["Garden of Rest", "Please close the gate behind you.", ["lord", 14]],
	h_warden = ["Nobody's Helm", "It has been very lonely on its own.", ["round", 0]],
	s_warden = ["The Empty Shoulders", "Room was left. You will grow into it.", ["round", 1]],
	b_warden = ["What He Stood Behind", "It has never once been carried away from anything.", ["round", 2]],
	h_king = ["The Twentieth Crown", "The other nineteen answered wrongly as well.", ["round", 3]],
	h_pilgrim = ["Road Iron", "It has turned rain, stones, and one arrow.", ["climb", 1]],
	s_pilgrim = ["Beaten Flat Again", "Whoever wore it before you got a good way.", ["climb", 3]],
	c_pilgrim = ["What the Road Left", "The strap is older than the plate, and the plate is old.", ["climb", 6]],
	g_warden = ["The Open Hand", "He put down his sword to do something kind.", ["words", 4]],
	l_warden = ["The Knee He Took", "Once, and to nobody living.", ["words", 10]],
	c_warden = ["The Post He Kept", "There is a dent over the heart, from the inside.", ["words", 18]],
	g_ash = ["Raked From the Fire", "Still warm. It will always be still warm.", ["ash", 8]],
	l_ash = ["Walked Through It", "The ground remembers every step you took.", ["ash", 18]],
	s_ash = ["Scale and Cinder", "Something large was wearing this first.", ["ash", 32]],
	b_ash = ["Both Banners", "Two armies went in. These came out.", ["ash", 48]],
	c_ash = ["The Split Plate", "The chain does not hold it shut. It holds something in.", ["ash", 66]],
	h_ash = ["One Horn", "Ask what happened to the other, and to what broke it.", ["ash", 90]],
	g_rime = ["Cold Hands", "You will stop noticing. That is the trouble with it.", ["rime", 8]],
	l_rime = ["Knee Deep", "Bone does not freeze. It has done all that.", ["rime", 18]],
	s_rime = ["Three Winters", "One blade for each that did not end.", ["rime", 32]],
	b_rime = ["The Horn at the Pass", "Blow it, and see who is left.", ["rime", 48]],
	c_rime = ["Counted Ribs", "Not all of them are from the same animal.", ["rime", 66]],
	h_rime = ["The Winter King", "The antlers are still growing.", ["rime", 90]],
	h_bell = ["Cracked, Rung", "You can hear the sea in it, and it can hear you.", ["lord", 15]]}
const SAY := {climb = "stand at the top of %d great ruins", words = "read what is cut in %d great ruins", ash = "put down %d of the unlit where the ground burns", rime = "put down %d of the unlit where it never thaws", lords = "light the lamps of all %d lords of the wide world", lord = "light the lamp %s", lamps = "light %d of the dead waylamps", deep = "reach the end of %s", gifts = "take %d gifts from behind the doors", coins = "%d coins, from me to you", wonders = "see %d wonders", round = "read all eight stones of %s", keeper = "tell the last lamplighter that it is over", skills = "reach %d levels in all your skills together", letters = "carry %d letters", marks = "stand before %d of the great landmarks", felled = "put out %d of the Unlit", friends = "make friends with %d wild things"}
const DEEP := {lampworks = "the Drowned Lampworks", rootcellar = "the Cellar of the World", kiln = "the Kiln Beneath", icehall = "the Hall That Froze Mid-Song", sundial = "the Court of Buried Hours", glasshouse = "the Greenhouse That Kept Going"}
const HOT := ["Emberfall", "Cinder Barrens", "The Everkiln", "The Vilemarch"]
const COLD := ["Highwinter", "Frostmarch", "Stormcrown", "The Frostspine"]
const KINDS := ["h", "c", "s", "b", "g", "l"]
const BARE := {h = "", b = "", s = "", c = "", g = "", l = ""}
static var fell := {ash = 0, rime = 0} # how many put down in the burning countries, and in the frozen
static func felled_in(place: String) -> void:
	if place in HOT: fell.ash += 1
	elif place in COLD: fell.rime += 1
const SLOT := {h = ["head", Vector3(0, 1.58, 0)], b = ["chest", Vector3(0, 1.40, .17)], s = ["arm_l", Vector3(-.195, 1.435, 0)], c = ["chest", Vector3(0, 1.30, 0)], g = ["fore_l", Vector3(-.235, 1.165, 0)], l = ["shin_l", Vector3(-.105, .52, 0)]}
static var own := {}
static var on := BARE.duplicate()
static var deeps := {} # which have been seen to the end
var main
var box: VBoxContainer
var nodes := []
var swing: MeshInstance3D
var swing_at := Transform3D()
var t := 3.

func setup(m) -> void:
	main = m; box = VBoxContainer.new(); box.add_theme_constant_override("separation", 8); main.ui.panel("wear", "Wardrobe", 800).add_child(box); var c := ConfigFile.new()
	if not Letters.quiet and c.load("user://wear.cfg") == OK: own = c.get_value("w", "own", {}); on.merge(c.get_value("w", "on", {}), true); fell = c.get_value("w", "fell", fell); deeps = c.get_value("w", "deeps", {})
	dress()
func save_() -> void:
	if Letters.quiet: return
	var c := ConfigFile.new(); c.set_value("w", "own", own); c.set_value("w", "on", on); c.set_value("w", "deeps", deeps); c.set_value("w", "fell", fell); c.save("user://wear.cfg")
static func count(k: String) -> int:
	match k:
		"lamps": return Fray.lit.size()
		"felled": return Fray.felled
		"gifts": return Letters.gifts.size()
		"wonders": return Finds.seen.size()
		"marks": var n := 0; for i in Finds.seen: n += int(i < Finds.all.size() and Finds.all[i][0] == "mark"); return n
		"letters": return Letters.done
		"friends": return Letters.friends.size()
		"keeper": return int(Keeper.freed)
		"skills": return Skills.total()
		"climb": return Greats.climbed.size()
		"words": return Greats.told.size()
		"ash", "rime": return fell[k]
		"lords": var n := 0; for i in range(12, 16): n += int(Fray.lit.has(Fray.old(i))); return n
	return 0
static func due(id: String) -> bool:
	var how: Array = ALL[id][2]; return Fray.lit.has(Fray.old(how[1])) if how[0] == "lord" else deeps.has(how[1]) if how[0] == "deep" else Greats.whole(how[1]) if how[0] == "round" else false if how[0] in ["coins", "shop"] else count(how[0]) >= how[1]
func update(d: float) -> void:
	if swing: swing.transform = swing_at * Transform3D(Basis(Vector3.BACK, .175 * cos(Time.get_ticks_msec() * .001 * TAU * .625)))
	t -= d; if t > 0. or main.ui.visible == false or Letters.quiet: return
	t = 2.; for id in ALL: if not own.has(id) and due(id) and has(id): give(id); return
static func has(id: String) -> bool: return ResourceLoader.exists("res://models/wr_%s.glb" % id)
func give(id: String) -> void:
	own[id] = true; var first := own.size() == 1; put(id); t = 9.; main.ui.announce(ALL[id][0], String(ALL[id][1]) + ("   O opens your wardrobe" if first else ""), 56); main.ui.look_t = 7.; Fx.sound(main, "discover", -6., 1.15)
	Fx.burst(main, main.pl.global_position + Vector3.UP * 1.4, {n = 50, col = Color(3.2, 2.3, 1.), size = .07, speed = 3., spread = 180., life = 1.1, glow = true}); save_()
func put(id: String) -> void: var k := id[0]; on[k] = "" if on[k] == id else id; dress(); save_()
func dress() -> void:
	for n in nodes: n.queue_free()
	swing = null; nodes.clear(); var sk: Skeleton3D = main.pl.hero.sk
	for k in on:
		if on[k] == "" or not has(on[k]): continue
		var e: Dictionary = main.world.load_asset("wr_" + on[k]); if not Foe.skinned.has(on[k]): Foe.skinned[on[k]] = true; for q in [e.mesh, e.det]: if q: main.world.skin_mesh(q)
		for side in [1., -1.] if k in ["s", "g", "l"] else [1.]:
			var bone: String = SLOT[k][0]; var at: Vector3 = SLOT[k][1]; if side < 0.: bone = bone.replace("_l", "_r"); at.x = -at.x
			var ba := BoneAttachment3D.new(); ba.bone_name = bone; sk.add_child(ba); nodes.append(ba); var tf := sk.get_bone_global_rest(sk.find_bone(bone)).affine_inverse() * Transform3D(Basis(Vector3.UP, PI) * Basis.from_scale(Vector3(side, 1, 1)), at)
			for q in [e.mesh, e.det]: if q: var mi := MeshInstance3D.new(); mi.mesh = q; mi.transform = tf; ba.add_child(mi)
			if on[k] == "b_clock": # its pendulum
				var m := (load("res://models/wr_b_clock.glb") as PackedScene).instantiate(); var pe := m.find_child("pendulum*", true, false)
				if pe is MeshInstance3D: swing = MeshInstance3D.new(); swing.mesh = pe.mesh; main.world.skin_mesh(swing.mesh); swing.transform = tf * Transform3D(Basis(), Vector3(.065, -.157, -.273)); swing_at = swing.transform; ba.add_child(swing)
				m.free()

func fill() -> void:
	for c in box.get_children(): c.queue_free()
	var tabs := HBoxContainer.new(); tabs.alignment = BoxContainer.ALIGNMENT_CENTER; box.add_child(tabs)
	for i in 4: var b := Button.new(); b.focus_mode = Control.FOCUS_NONE; b.toggle_mode = true; b.button_pressed = page == i; b.text = ["To wear", "Companions", "Mounts", "Arms"][i]; b.custom_minimum_size.x = 180; tabs.add_child(b); b.pressed.connect(func(): page = i; fill.call_deferred())
	if page == 1: _pets(); return
	if page == 2: _mounts(); return
	if page == 3: _arms(); return
	var said: Label = main.ui.lab(Label.new(), 16, Color(.84, .79, .69)); said.text = "%d of %d found" % [own.size(), ALL.size()]
	var pages := HBoxContainer.new(); pages.alignment = BoxContainer.ALIGNMENT_CENTER; box.add_child(pages)
	for i in 3: var b := Button.new(); b.focus_mode = Control.FOCUS_NONE; b.toggle_mode = true; b.button_pressed = part == i; b.text = ["Head", "Body and shoulders", "Back, hands and legs"][i]; b.custom_minimum_size.x = 200; pages.add_child(b); b.pressed.connect(func(): part = i; fill.call_deferred())
	for k: String in [["h"], ["c", "s"], ["b", "g", "l"]][part]:
		var hd: Label = main.ui.lab(Label.new(), 17, Color(1., .88, .62), HORIZONTAL_ALIGNMENT_LEFT); hd.text = {h = "Head", b = "Back", s = "Shoulders", c = "Body", g = "Hands", l = "Legs"}[k]; box.add_child(hd); var g := GridContainer.new(); g.columns = 8; g.add_theme_constant_override("h_separation", 8); g.add_theme_constant_override("v_separation", 8); box.add_child(g)
		for id: String in ALL:
			if id[0] != k: continue
			var b := Button.new(); b.focus_mode = Control.FOCUS_NONE; b.custom_minimum_size = Vector2(88, 88); b.toggle_mode = true; b.button_pressed = on[k] == id; g.add_child(b); var f := "res://textures/skills/wear_%s.png" % id; var mine := own.has(id)
			if ResourceLoader.exists(f): var tr := TextureRect.new(); tr.texture = load(f); tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; tr.set_anchors_preset(Control.PRESET_FULL_RECT); tr.offset_left = 5; tr.offset_top = 5; tr.offset_right = -5; tr.offset_bottom = -5; tr.mouse_filter = Control.MOUSE_FILTER_IGNORE; tr.modulate = Color(1, 1, 1) if mine else Color(.42, .38, .33, .75); b.add_child(tr)
			var how: Array = ALL[id][2]; var hint := "%s.  %s" % [ALL[id][0], ALL[id][1]] if mine else "Sold by %s, one to every town in %s and their like, for %d coins" % [Shop.KEEPER[Shop.maker(id)], Shop.WHERE[Shop.maker(id)], how[1]] if how[0] == "shop" else "To earn it: %s%s" % [SAY[how[0]] % (DEEP[how[1]] if how[0] == "deep" else Fray.FOOT[how[1]] if how[0] == "lord" else Greats.ROUND[how[1]][1] if how[0] == "round" else how[1]) if "%" in SAY[how[0]] else SAY[how[0]], "  (%d so far)" % count(how[0]) if how[0] not in ["lord", "deep", "coins", "keeper", "round"] else "  (merchants)" if how[0] == "coins" else ""]
			b.mouse_entered.connect(func(): said.text = hint); b.pressed.connect(func(): _press(id))
	box.add_child(said)
var page := 0
var part := 0
func _pets() -> void:
	var said: Label = main.ui.lab(Label.new(), 16, Color(.84, .79, .69)); said.text = "%d of %d have found you" % [Pets.own.size(), Pets.ALL.size()]; said.custom_minimum_size.y = 26
	var g := GridContainer.new(); g.columns = 7; g.add_theme_constant_override("h_separation", 10); g.add_theme_constant_override("v_separation", 10); box.add_child(g)
	for id: String in Pets.ALL:
		var P: Array = Pets.ALL[id]; var mine := Pets.own.has(id); var b := Button.new(); b.focus_mode = Control.FOCUS_NONE; b.custom_minimum_size = Vector2(100, 100); b.toggle_mode = true; b.button_pressed = Pets.with == id; g.add_child(b); var f := "res://textures/skills/pet_%s.png" % id
		if ResourceLoader.exists(f): var tr := TextureRect.new(); tr.texture = load(f); tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; tr.set_anchors_preset(Control.PRESET_FULL_RECT); tr.offset_left = 5; tr.offset_top = 5; tr.offset_right = -5; tr.offset_bottom = -5; tr.mouse_filter = Control.MOUSE_FILTER_IGNORE; tr.modulate = Color(1, 1, 1) if mine else Color(.42, .38, .33, .75); b.add_child(tr)
		var how: String = Pets.FROM[id] if P[2] == "" else "It turns up, sooner or later, while you practise %s" % Skills.OF[P[2]][0]; var hint := "%s.  %s" % [P[0], P[3]] if mine else how
		b.mouse_entered.connect(func(): said.text = hint); b.pressed.connect(func(): _call(id))
	box.add_child(said)
func _card(g: GridContainer, art: String, name_: String, hint: String, mine: bool, now: bool, said: Label, go: Callable) -> void:
	var b := Button.new(); b.focus_mode = Control.FOCUS_NONE; b.custom_minimum_size = Vector2(142, 118); b.toggle_mode = true; b.button_pressed = now; g.add_child(b)
	if ResourceLoader.exists(art): var tr := TextureRect.new(); tr.texture = load(art); tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; tr.set_anchors_preset(Control.PRESET_FULL_RECT); tr.offset_left = 4; tr.offset_top = 4; tr.offset_right = -4; tr.offset_bottom = -24; tr.mouse_filter = Control.MOUSE_FILTER_IGNORE; tr.modulate = Color(1, 1, 1) if mine else Color(.34, .36, .46, .95); b.add_child(tr)
	var l: Label = main.ui.lab(Label.new(), 13, Color(1., .90, .68) if mine else Color(.62, .58, .52)); l.text = name_; l.set_anchors_preset(Control.PRESET_BOTTOM_WIDE); l.offset_top = -24; l.offset_bottom = -4; l.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(l)
	b.mouse_entered.connect(func(): said.text = hint); b.pressed.connect(func(): _go(mine, go))
func _go(mine: bool, go: Callable) -> void:
	if mine: go.call(); Fx.sound(main, "pick", -10., .9)
	fill.call_deferred()
func _mounts() -> void:
	var S: Stable = main.pl.stable; var said: Label = main.ui.lab(Label.new(), 16, Color(.84, .79, .69)); said.text = "%d of %d earned.   H calls what runs, G what flies" % [Stable.own.size(), Stable.ALL.size()]; said.custom_minimum_size.y = 26
	for call_ in ["horse", "griffin"]:
		var hd: Label = main.ui.lab(Label.new(), 17, Color(1., .88, .62), HORIZONTAL_ALIGNMENT_LEFT); hd.text = "Runs  (H)" if call_ == "horse" else "Flies  (G)"; box.add_child(hd); var g := GridContainer.new(); g.columns = 6; g.add_theme_constant_override("h_separation", 8); g.add_theme_constant_override("v_separation", 8); box.add_child(g)
		var now: String = Stable.on[call_]; _card(g, "res://textures/skills/mount_%s.png" % call_, call_.capitalize(), "The one you set out with", true, now == "" and (call_ != "horse" or Letters.steed == ""), said, func(): Letters.steed = Letters.steed if call_ != "horse" else ""; Letters.save_(); S.choose("", call_))
		if call_ == "horse": for q in Letters.friends: _card(g, "res://textures/skills/mount_%s.png" % q, Beasts.STEEDS[q][5], "Your friend; it %s" % Beasts.STEEDS[q][4], true, now == "" and Letters.steed == q, said, func(): Letters.steed = q; Letters.save_(); S.choose("", "horse"))
		for id: String in Stable.ALL:
			var M: Array = Stable.ALL[id]; if M[2] != call_: continue
			var mine := Stable.own.has(id); _card(g, "res://textures/skills/mount_%s.png" % id, M[0], "%s.  %s" % [M[0], M[3]] if mine else Stable.how_(id), mine, now == id, said, func(): S.choose(id, call_))
	box.add_child(said)
func _arms() -> void:
	var said: Label = main.ui.lab(Label.new(), 16, Color(.84, .79, .69)); said.text = "%d of %d won.   4 draws, and goes round the three" % [Armoury.own.size(), Armoury.ALL.size()]; said.custom_minimum_size.y = 26
	for k in 3:
		var hd: Label = main.ui.lab(Label.new(), 17, Color(1., .88, .62), HORIZONTAL_ALIGNMENT_LEFT); hd.text = ["Swords", "Long arms", "Hammers"][k]; box.add_child(hd); var g := GridContainer.new(); g.columns = 6; g.add_theme_constant_override("h_separation", 8); g.add_theme_constant_override("v_separation", 8); box.add_child(g); var B: Dictionary = Fray.ARMS[k]
		_card(g, "res://textures/skills/arm_%s.png" % String(B.id).substr(3), B.name, "What you set out with", true, Armoury.pick[k] == "", said, func(): main.armoury.choose("", k))
		for id: String in Armoury.ALL: if Armoury.ALL[id][2] == k: var A: Array = Armoury.ALL[id]; var mine: bool = Armoury.own.has(id); _card(g, "res://textures/skills/arm_%s.png" % id, A[0], "%s.  %s  It %s" % [A[0], A[1], A[6]] if mine else Armoury.how_(id), mine, Armoury.pick[k] == id, said, func(): main.armoury.choose(id, k))
	box.add_child(said)
func _press(id: String) -> void:
	if own.has(id): put(id); Fx.sound(main, "pick", -10., 1.1)
	fill.call_deferred()
func _call(id: String) -> void:
	if Pets.own.has(id): Pets.with = "" if Pets.with == id else id; main.pets.save_(); Fx.sound(main, "pick", -10., 1.2)
	fill.call_deferred()
