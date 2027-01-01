class_name Skills extends Node
## Fourteen skills that grow by being used, and what each of them is good for. Kept in user://skills.cfg. K shows them (the pictures: tools/icons.py).
const TOP := 60
const OF := { # name, what it does for you, how it is said at this level, and how you get better
	wood = ["Felling", "%d%% chance of a second log", 1., "Fell trees"],
	ore = ["Delving", "%d%% chance of a second stone", 1., "Break ore"],
	fish = ["Angling", "fish bite %d%% sooner", 1., "Catch fish"],
	ride = ["Riding", "horse and friends %.1f%% faster", .5, "Ride anywhere"],
	wander = ["Wayfaring", "%.1f%% faster on foot", .4, "Walk; reach new countries and towns"],
	climb = ["Clambering", "jump %.1f%% higher", .5, "Go uphill on foot; climb what walks"],
	swim = ["Swimming", "%d%% faster in water", 1., "Swim and dive"],
	sky = ["Skyfaring", "the windroad carries you %d%% faster", 1., "Fly"],
	post = ["Carrying", "room for %d letters", -1., "Deliver letters"],
	friend = ["Friendship", "animals come %d%% sooner", 3., "Befriend animals"],
	find = ["Seeing", "you notice wonders from %d m", -2., "Find wonders and places"],
	dream = ["Dreaming", "you blink %.1f m farther", .2, "Go through the lone doors"],
	blade = ["Lightbearing", "you strike %d%% harder", 2., "Put out the Unlit; light the lamps they stand round"],
	mend = ["Mending", "what you cut grows back %d%% sooner", 1., "Wake the ring's notes, and mend it"]}
const RANK := ["Novice", "Apprentice", "Able", "Seasoned", "Master", "Storied", "Legend"]
static var xp := {}
static var known := {} # countries and towns you have been to
static var still := false # checks do not learn anything
static var me: Skills
static var steps: PackedFloat64Array
var main
var last := Vector3.INF
var acc := {}
var save_t := 0.
var card: Control
var ring_t := 0.

static func need(l: int) -> float: # all you must have learned to be at this level
	if steps.is_empty(): var s := 0.; steps = [0., 0.]; for k in range(1, TOP): s += floorf(40. * pow(1.11, k)); steps.append(s)
	return steps[clampi(l, 0, TOP)]
static func lv(k: String) -> int:
	var x: float = xp.get(k, 0.); var l := 1
	while l < TOP and x >= need(l + 1): l += 1
	return l
static func up(k: String) -> int: return lv(k) - 1 if xp.has(k) else 0
static func total() -> int:
	var s := 0; for k in OF: s += lv(k)
	return s
static func line(k: String) -> String:
	var o: Array = OF[k]; var v: float = up(k) * absf(o[2]); if k == "post": v = 3 + lv(k) / 10
	elif k == "find": v = 62. + 4. * up(k)
	return (o[1] as String) % v
static var rested := 0. # seconds left of a good night's sleep (home.gd)
static func gain(k: String, n: float, quietly := false) -> void:
	if still or not Play.game or n <= 0.: return
	n *= Trade.fed("learn") * (1.33 if rested > 0. else 1.)
	var was := lv(k); xp[k] = xp.get(k, 0.) + n; var now := lv(k)
	if me: me.shown(k, n, now > was, quietly)
	Pets.luck(k, n)

func setup(m) -> void:
	main = m; me = self; still = Letters.quiet; var c := ConfigFile.new()
	if not still and c.load("user://skills.cfg") == OK: xp = c.get_value("s", "xp", {}); known = c.get_value("s", "known", {})
func save_() -> void:
	if still or Letters.quiet: return
	var c := ConfigFile.new(); c.set_value("s", "xp", xp); c.set_value("s", "known", known); c.save("user://skills.cfg")

func _more(k: String, n: float) -> void: # learned a little at a time: handed over in whole pieces
	acc[k] = acc.get(k, 0.) + n; if acc[k] >= 5.: gain(k, acc[k], true); acc[k] = 0.
func update(d: float) -> void:
	var pl: Player = main.pl; var p := pl.global_position; var t := p + Vector3(main.world.land.org.x, 0, main.world.land.org.y); save_t += d
	rested = maxf(rested - d, 0.)
	if save_t > 20.: save_t = 0.; save_()
	if card: ring_t -= d; card.modulate.a = clampf(ring_t, 0., 1.); card.visible = not pl.ui_open; if ring_t <= 0.: card.queue_free(); card = null
	if last != Vector3.INF and not pl.cam_free and not main.tour.on:
		var by := t.distance_to(last); var flat := Vector2(t.x - last.x, t.z - last.z).length()
		if by < 60. and flat > .001 and by > d * .4: # and no thanks for being thrown about by a journey
			if pl.mount == "horse": _more("ride", flat / 25.)
			elif pl.mount == "griffin":
				if not pl.on_g: _more("sky", by / 150.)
			elif pl.swim: _more("swim", by / 5.)
			elif pl.perch.is_empty() and pl.deck < 0:
				if pl.on_g:
					_more("wander", flat / 12.)
					if t.y > last.y: _more("climb", (t.y - last.y) / 4.)
	last = t; var r: String = main.env.region
	if r != "" and not known.has(r) and main.env.beyond.is_empty() and not pl.cam_free: known[r] = true; gain("wander", 120.)
	if main.ui.seen_town != "" and not known.has("t " + main.ui.seen_town): known["t " + main.ui.seen_town] = true; gain("wander", 60.)

func shown(k: String, n: float, up_: bool, quietly: bool) -> void:
	var ui = main.ui
	if up_:
		save_(); var p: Vector3 = main.pl.global_position; Fx.sound(main, "discover", -6., 1.35); Fx.ring(main, p + Vector3.UP * .1, Color(1., .8, .4, .9), 3.2, .8)
		Fx.burst(main, p + Vector3.UP * .6, {n = 46, col = Color(3.2, 2.2, .9, .9), size = .09, speed = 3.2, spread = 30., dir = Vector3.UP, grav = Vector3(0, .8, 0), life = 1.6, glow = true, box = Vector3(.7, .2, .7)})
		if ui.look_t <= 0.: ui.announce("%s  %d" % [OF[k][0], lv(k)], line(k), 52); ui.look_t = 4.
	if quietly and not up_: return
	if card: card.queue_free()
	card = _card(k, "+%d" % roundi(n)); card.set_anchors_preset(Control.PRESET_CENTER_RIGHT); card.grow_horizontal = Control.GROW_DIRECTION_BEGIN; card.offset_right = -18; card.offset_top = 120; ui.root.add_child(card); ring_t = 3.2
static func picture(k: String) -> Texture2D: var f := "res://textures/skills/%s.png" % k; return load(f) if ResourceLoader.exists(f) else null
func _card(k: String, extra := "") -> Control: # picture, name, level, how far to the next
	var ui = main.ui; var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 12); h.mouse_filter = Control.MOUSE_FILTER_IGNORE; var pic := picture(k); var l := lv(k); var x: float = xp.get(k, 0.); var a := need(l); var b := need(l + 1)
	if pic: var t := TextureRect.new(); t.texture = pic; t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.custom_minimum_size = Vector2(62, 62); t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; t.mouse_filter = Control.MOUSE_FILTER_IGNORE; h.add_child(t)
	var v := VBoxContainer.new(); v.custom_minimum_size.x = 230; v.add_theme_constant_override("separation", 2); v.mouse_filter = Control.MOUSE_FILTER_IGNORE; h.add_child(v); var top := HBoxContainer.new(); v.add_child(top)
	var n: Label = ui.big(Label.new(), 19, Color(.96, .87, .64)); n.text = OF[k][0]; n.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT; n.size_flags_horizontal = Control.SIZE_EXPAND_FILL; top.add_child(n); var g: Label = ui.big(Label.new(), 19, Color(1, .95, .82)); g.text = ("%s   " % extra if extra != "" else "") + str(l); top.add_child(g)
	var bar := Control.new(); bar.custom_minimum_size = Vector2(230, 5); bar.mouse_filter = Control.MOUSE_FILTER_IGNORE; var u := 1. if l >= TOP else (x - a) / maxf(b - a, 1.); bar.draw.connect(func(): bar.draw_rect(Rect2(0, 1, bar.size.x, 2), Color(.86, .72, .46, .25)); bar.draw_rect(Rect2(0, 0, bar.size.x * u, 4), Color(1., .80, .42, .95))); v.add_child(bar)
	var s: Label = ui.lab(Label.new(), 14, Color(.80, .76, .67), HORIZONTAL_ALIGNMENT_LEFT); s.text = line(k) if l > 1 or k in ["post", "find"] else OF[k][3]; v.add_child(s); return h
func fill(box: VBoxContainer) -> void:
	for c in box.get_children(): c.queue_free()
	var ui = main.ui; var g := GridContainer.new(); g.columns = 3; g.add_theme_constant_override("h_separation", 30); g.add_theme_constant_override("v_separation", 14)
	var t: Label = ui.lab(Label.new(), 17, Color(.84, .79, .69)); var best := ""; for k in OF: if best == "" or xp.get(k, 0.) > xp.get(best, 0.): best = k
	t.text = "%d levels in all.  %s" % [total(), "Everything you do teaches you something." if xp.is_empty() else "%s of %s." % [RANK[lv(best) / 10], OF[best][0]]]; box.add_child(t); box.add_child(g)
	for k in OF: g.add_child(_card(k))
