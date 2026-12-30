class_name UI extends CanvasLayer
var pl: Player
var env: Env
var world: World
var ga: Gather
var root := Control.new()
var prompt := Label.new()
var toast := Label.new()
var region := Label.new()
var sub := Label.new()
var perf := Label.new()
var bar := HBoxContainer.new()
var panels := {}
var slots := {}
var seen := ""
var frames: PackedFloat32Array = []
var th := Theme.new()
const SUBT := {"Hearthwood": "where the fallen arch lies in the grass", "Hollowcrown Keep": "a throne cut from the sky", "Larkspur": "porch lights, always on", "Vantage City": "it never learned to sleep", "Embermesa": "the ground remembers fire", "The Frostspine": "the wind keeps its own counsel", "The Verdance": "green all the way down", "Mirrormere": "the lake that kept the ring's reflection", "The Shallow Sea": "nothing past here but weather"}
const BOOKS := [["On the Ring, and Its Falling", "It did not fall all at once. My grandmother's grandmother heard it for nine winters: one long note, dropping. When the note stopped, the lake was there, and the lake was warm."], ["A Mason's Complaint", "They ask me to match the pale stone. It cannot be matched. It cannot be cut either, except along lines it has already chosen. I built the king's chair by asking politely and waiting."], ["Letters to the Lit City", "You write that you have no stars. We have plenty. I am sending a jar of them, by which I mean fireflies. Please do not put them on a sign."], ["Field Notes: The Verdance", "Day 12. Found the same tree again. Day 13. Found the same tree again. Day 14. I believe the tree is finding me."], ["Husbandry of Griffins", "Never approach from above; that is an insult. Never approach from below; that is a request. Approach from the side, with fish."], ["The Frostspine Almanac", "Green lights over the northern range on clear nights. The shepherds say it is the ring dreaming. The astronomers say it is the ring dreaming, but with diagrams."], ["Larkspur Residents' Newsletter", "REMINDER: the hedges are not to exceed the fence. The storm on Tuesday was not organised by the committee. Lost: one cat, orange, previously a different colour."], ["A Short Theory of Doors", "Every age that washed ashore here brought its own doors. None of them agree on which way is in. This is why we are such good neighbours."]]

func lab(l: Label, sz: int, c := Color(1, .97, .9), al := HORIZONTAL_ALIGNMENT_CENTER) -> Label: l.add_theme_font_size_override("font_size", sz); l.add_theme_color_override("font_color", c); l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, .75)); l.add_theme_constant_override("shadow_offset_y", 2); l.add_theme_constant_override("shadow_outline_size", 6); l.horizontal_alignment = al; l.mouse_filter = Control.MOUSE_FILTER_IGNORE; return l
func box(c: Color, bc := Color(.85, .70, .42, .55), r := 8) -> StyleBoxFlat: var s := StyleBoxFlat.new(); s.bg_color = c; s.border_color = bc; s.set_border_width_all(1); s.set_corner_radius_all(r); s.set_content_margin_all(12); return s
func _ready() -> void:
	root.set_anchors_preset(Control.PRESET_FULL_RECT); root.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(root); th.set_stylebox("panel", "PanelContainer", box(Color(.045, .055, .085, .93))); for q in [["normal", .12], ["hover", .22], ["pressed", .30], ["focus", .12]]: th.set_stylebox(q[0], "Button", box(Color(.8, .85, 1, q[1]), Color(.85, .70, .42, .35), 6))
	root.theme = th
	for q in [[prompt, 21, .74], [toast, 20, .64], [region, 46, .15], [sub, 18, .235]]: lab(q[0], q[1]); q[0].set_anchors_preset(Control.PRESET_FULL_RECT); q[0].anchor_top = q[2]; q[0].anchor_bottom = q[2]; root.add_child(q[0])
	region.modulate.a = 0; sub.modulate.a = 0; toast.modulate.a = 0; lab(perf, 14, Color(.8, 1, .85), HORIZONTAL_ALIGNMENT_LEFT); perf.position = Vector2(14, 12); perf.visible = false; root.add_child(perf)
	bar.set_anchors_preset(Control.PRESET_CENTER_BOTTOM); bar.grow_horizontal = Control.GROW_DIRECTION_BOTH; bar.offset_bottom = -18; bar.offset_top = -86; bar.add_theme_constant_override("separation", 6); root.add_child(bar)
	for s in [["1", "axe", "Axe"], ["2", "pick", "Pick"], ["3", "rod", "Rod"], ["Z", "Skyhop Boots", "Skyhop\nBoots"], ["X", "Featherfall Mantle", "Feather\nMantle"], ["C", "Blink Stone", "Blink\nStone"], ["H", "horse", "Horse"], ["G", "griffin", "Griffin"]]:
		var b := Button.new(); b.custom_minimum_size = Vector2(76, 66); b.focus_mode = Control.FOCUS_NONE; b.text = s[2]; b.add_theme_font_size_override("font_size", 13); var k := lab(Label.new(), 12, Color(1, .82, .5), HORIZONTAL_ALIGNMENT_LEFT); k.text = s[0]; k.position = Vector2(6, 2); b.add_child(k); bar.add_child(b); slots[s[1]] = b
		b.pressed.connect(_slot.bind(s[1]))
	var hint := lab(Label.new(), 13, Color(1, .97, .9, .7), HORIZONTAL_ALIGNMENT_RIGHT); hint.text = "T tour   M map   Tab weather, time & graphics   I satchel   F1 controls"; hint.set_anchors_preset(Control.PRESET_TOP_RIGHT); hint.grow_horizontal = Control.GROW_DIRECTION_BEGIN; hint.offset_right = -16; hint.offset_top = 12; root.add_child(hint)
	ga.prompt.connect(func(t): prompt.text = t); ga.loot.connect(say); ga.equipped.connect(func(k, n): slots[k].text = n.replace(" ", "\n"); say(n)); pl.msg.connect(say); _map(); _world(); _help(); _bag()

func _slot(k: String) -> void:
	if k in ["axe", "pick", "rod"]: ga.equip(k)
	elif k in ["horse", "griffin"]: pl.set_mount(k if pl.mount != k else "")
	else: pl.toggle(k)
func say(t: String) -> void: toast.text = t; var tw := create_tween(); toast.modulate.a = 1; tw.tween_interval(1.6); tw.tween_property(toast, "modulate:a", 0., .8)
func panel(n: String, title: String, w := 460.) -> VBoxContainer:
	var p := PanelContainer.new(); p.set_anchors_preset(Control.PRESET_CENTER); p.grow_horizontal = Control.GROW_DIRECTION_BOTH; p.grow_vertical = Control.GROW_DIRECTION_BOTH; p.custom_minimum_size.x = w; p.visible = false; root.add_child(p); var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 8); p.add_child(v); var l := lab(Label.new(), 24, Color(1, .85, .55)); l.text = title; v.add_child(l); panels[n] = p; return v
func open(n: String) -> void:
	var on: bool = not panels[n].visible if panels.has(n) else false
	for k in panels: panels[k].visible = false
	if on: panels[n].visible = true; if n == "bag": _fill()
	pl.ui_open = on; pl.lmb = false; pl.rmb = false; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
func _map() -> void:
	var v := panel("map", "Openscape   -   click anywhere to travel", 760); var t := TextureRect.new(); t.texture = load("res://world/map.png"); t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.custom_minimum_size = Vector2(740, 740); v.add_child(t); t.mouse_filter = Control.MOUSE_FILTER_STOP
	for n in world.places: var a: Array = world.places[n]; var l := lab(Label.new(), 15); l.text = "◆ " + n; l.position = (Vector2(a[0], a[1]) / 4096. + Vector2(.5, .5)) * 740. - Vector2(7, 12); t.add_child(l)
	var me := lab(Label.new(), 26, Color(1, .3, .2)); me.text = "▲"; me.name = "me"; t.add_child(me); me.set_meta("t", t); t.set_meta("me", me); t.draw.connect(func(): me.position = (Vector2(pl.global_position.x, pl.global_position.z) / 4096. + Vector2(.5, .5)) * 740. - Vector2(11, 18))
	t.gui_input.connect(func(e): if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT: var p: Vector2 = (e.position / 740. - Vector2(.5, .5)) * 4096.; go(p); open("map"))
func go(p: Vector2) -> void:
	var q := PhysicsRayQueryParameters3D.create(Vector3(p.x, 700, p.y), Vector3(p.x, -50, p.y), 1); var y := maxf(world.height(p.x, p.y), -1.); world.focus = Vector3(p.x, y, p.y); world.stream(true); await get_tree().physics_frame; await get_tree().physics_frame; pl.warp(Vector3(p.x, y + .3, p.y))
func row(v: Control, items: Array, cb: Callable, cur: Callable) -> void:
	var g := HFlowContainer.new(); g.add_theme_constant_override("h_separation", 5); g.add_theme_constant_override("v_separation", 5); v.add_child(g)
	for i in items: var b := Button.new(); b.text = i; b.focus_mode = Control.FOCUS_NONE; b.toggle_mode = true; b.set_pressed_no_signal(cur.call() == i); g.add_child(b); b.pressed.connect(func(): cb.call(i); for c in g.get_children(): c.set_pressed_no_signal(c.text == i))
func head(v: Control, t: String) -> void: var l := lab(Label.new(), 15, Color(.75, .85, 1), HORIZONTAL_ALIGNMENT_LEFT); l.text = t; v.add_child(l)
func _world() -> void:
	var v := panel("world", "World", 560); head(v, "Weather"); row(v, ["Automatic"] + Env.W.keys(), func(i): env.auto_weather = i == "Automatic"; if i != "Automatic": env.weather = i, func(): return "Automatic")
	head(v, "Time of day"); var s := HSlider.new(); s.max_value = 24; s.step = .05; s.value = env.hour; v.add_child(s); s.value_changed.connect(func(x): env.hour = x); s.set_meta("live", true); panels.world.set_meta("s", s); row(v, ["Paused", "Slow", "Fast"], func(i): env.speed = {"Paused": 0., "Slow": .02, "Fast": .35}[i], func(): return "Slow")
	head(v, "Graphics"); var Q := ["Performance", "Balanced", "High", "Ultra (global illumination)"]; row(v, Q, func(i): env.set_quality(Q.find(i)); _save(), func(): return Q[env.quality])
	var h := HBoxContainer.new(); v.add_child(h); var b := Button.new(); b.text = "Play the tour"; b.focus_mode = Control.FOCUS_NONE; h.add_child(b); b.pressed.connect(func(): get_parent().tour.play()); var bb := Button.new(); bb.text = "Benchmark (2 min)"; bb.focus_mode = Control.FOCUS_NONE; h.add_child(bb); bb.pressed.connect(func(): get_parent().tour.bench()); var x := Button.new(); x.text = "Fullscreen"; x.focus_mode = Control.FOCUS_NONE; h.add_child(x); x.pressed.connect(func(): DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN else DisplayServer.WINDOW_MODE_FULLSCREEN)); var z := Button.new(); z.text = "Quit"; z.focus_mode = Control.FOCUS_NONE; h.add_child(z); z.pressed.connect(func(): get_tree().quit())
func _save() -> void: var c := ConfigFile.new(); c.set_value("g", "q", env.quality); c.save("user://settings.cfg")
func _help() -> void:
	var v := panel("help", "Controls", 880); var g := HBoxContainer.new(); g.add_theme_constant_override("separation", 44); v.add_child(g)
	var cols := [[["MOUSE", ""], ["Hold right", "turn camera and character"], ["Hold left", "look around freely"], ["Both", "run forward"], ["Wheel", "zoom"], ["ON FOOT", ""], ["W  S", "forward, back"], ["A  D", "turn, or strafe with right mouse"], ["Shift", "sprint"], ["Space", "jump, twice for double jump"], ["F", "blink forward"], ["Ctrl", "dive in water, Space to rise"]],
		[["TOOLS", ""], ["1  2  3", "axe, pick, rod; again to swap type"], ["4", "put tool away"], ["E", "gather, hook a fish, read a book"], ["Z  X  C", "Skyhop, Featherfall, Blink charms"], ["MOUNTS", ""], ["H", "horse"], ["G", "griffin"], ["Space  Ctrl", "climb, descend"], ["Hold right", "fly where you look"], ["MENUS", ""], ["T", "watch the guided tour"], ["M", "map and travel"], ["Tab", "weather, time, graphics"], ["I", "satchel"], ["F3   F10", "performance, hide interface"]]]
	for c in cols:
		var gr := GridContainer.new(); gr.columns = 2; gr.add_theme_constant_override("h_separation", 18); gr.add_theme_constant_override("v_separation", 3); g.add_child(gr)
		for r in c: var hd: bool = r[1] == ""; for i in 2: var l := lab(Label.new(), 14 if hd else 16, Color(1, .80, .48) if hd or i == 0 else Color(.90, .92, .96), HORIZONTAL_ALIGNMENT_LEFT); l.text = r[i]; l.custom_minimum_size.x = [96, 270][i]; gr.add_child(l)
	var e := lab(Label.new(), 15, Color(.70, .76, .86)); e.text = "Press F1 or Esc to close"; v.add_child(e)
var bagl := VBoxContainer.new()
func _bag() -> void: var v := panel("bag", "Satchel", 460); v.add_child(bagl)
func _fill() -> void:
	for c in bagl.get_children(): c.queue_free()
	head(bagl, "Charms: click to enable or disable")
	for n in pl.charms: var b := CheckButton.new(); b.text = "%s   -   %s" % [n, {"Skyhop Boots": "a second jump in mid-air", "Featherfall Mantle": "fall slowly", "Blink Stone": "step fifteen metres through the world"}[n]]; b.button_pressed = pl.charms[n]; b.focus_mode = Control.FOCUS_NONE; bagl.add_child(b); b.pressed.connect(func(): pl.toggle(n))
	head(bagl, "Gathered"); var l := lab(Label.new(), 16, Color.WHITE, HORIZONTAL_ALIGNMENT_LEFT); l.text = "Nothing yet." if ga.bag.is_empty() else "\n".join(ga.bag.keys().map(func(k): return "%d   %s" % [ga.bag[k], k])); bagl.add_child(l)
func read() -> void:
	var b: Array = BOOKS.pick_random()
	if panels.has("book"): panels.book.queue_free(); panels.erase("book")
	var v := panel("book", b[0], 540); var l := lab(Label.new(), 19, Color(.96, .92, .84)); l.text = b[1]; l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.custom_minimum_size.x = 500; v.add_child(l); head(v, "E or Esc to close"); open("book")
func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo:
		match e.physical_keycode:
			KEY_M: open("map")
			KEY_TAB: open("world")
			KEY_I, KEY_B: open("bag")
			KEY_F1: open("help")
			KEY_F10: root.visible = not root.visible
			KEY_ESCAPE: open("")
			KEY_E: if panels.has("book") and panels.book.visible: open("book"); get_viewport().set_input_as_handled()
func update(d: float) -> void:
	if env.region != seen:
		seen = env.region; region.text = seen; sub.text = SUBT.get(seen, ""); var tw := create_tween().set_parallel(); for q in [region, sub]: tw.tween_property(q, "modulate:a", 1., 1.2)
		tw.chain().tween_interval(2.6); tw.chain().tween_property(region, "modulate:a", 0., 1.6); tw.tween_property(sub, "modulate:a", 0., 1.6)
	for k in slots: var on: bool = pl.charms.get(k, false) or pl.mount == k or ga.kind == k; slots[k].modulate = Color(1.25, 1.12, .85) if on else Color(.62, .66, .74)
	if panels.world.visible: (panels.world.get_meta("s") as HSlider).set_value_no_signal(env.hour)
	if panels.map.visible: panels.map.get_child(0).get_child(1).queue_redraw()
	frames.append(d * 1000.); if frames.size() > 240: frames.remove_at(0)
	if perf.visible and Engine.get_process_frames() % 15 == 0:
		var s := frames.duplicate(); s.sort(); var av := 0.; for x in s: av += x
		av /= s.size(); perf.text = "%d fps   avg %.2f ms   99%% %.2f ms\ndraws %d   tris %.2f M   VRAM %d MB\ngpu %.2f ms   render cpu %.2f ms\n%s, %s   (%d, %d, %d)" % [roundi(1000. / av), av, s[int(s.size() * .99)], Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576., RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid()), RenderingServer.viewport_get_measured_render_time_cpu(get_viewport().get_viewport_rid()), env.region, env.weather, pl.global_position.x, pl.global_position.y, pl.global_position.z]
