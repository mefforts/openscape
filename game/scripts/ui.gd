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
var talk := RichTextLabel.new() # what someone just said to you
var hush := 0. # seconds of it left
func speak(name_: String, t: String, pitch := 1.) -> void:
	talk.text = "[center][color=#e2b765][font_size=19]%s[/font_size][/color]\n%s[/center]" % [name_.to_upper(), t]; hush = 2.6 + t.length() * .055; Fx.sound(self, "mumble" + "ABC"[randi() % 3], -9, pitch)
var seen := ""
var seen_town := ""
var wait_ := 0.
var frames: PackedFloat32Array = []
var th := Theme.new()
var caps: FontVariation
var rule_r: Ornament
var hint: Label
var paces := {}
var title_tw: Tween
static var LAND := [ # places that announce themselves once, and are inked on the map from then on: name, line, x, z, reach
	["The Way Under", "they say the stars went in one winter to get warm", -86, -826, -1], ["The Long Throat", "the rock remembers being water", 1092, -749, -1], ["The Green Well", "the forest fell in, and carried on", -1236, 852, -1], ["The Cold Chimney", "the fire came down this way, and may again", -7060, -26, -1], ["The Gullet", "something went through here, and left the inside of itself behind", -6060, -606, -1], # the caves: named from inside (caves.gd), so no reach of their own
	["The Kneeling King", "he put the crown down himself", -420, -148, 46], ["Chapel of the Last Lantern", "someone still trims the wick", -42, 232, 30], ["The Lantern Oak", "older than the ring, and in better health", 330, -190, 42],
	["The Sleeper of Mirrormere", "the water rose to his lip, and thought better of it", -95, -385, 95], ["The Drowned Arcade", "the lake took the other half", -84, -232, 28], ["The Planted Sword", "nobody has asked for it back", -506, 262, 24], ["Fountain of the Drowned Kings", "four of them pour, and it never fills", -480, -752, 15],
	["Tomb of the Last King", "he would not lie down", 1040, -878, 44], ["Temple of Four Faces", "it sleeps with its eyes closed in every direction", -1140, 380, 48], ["Veilfall", "you hear it before you believe it", -1180, 556, 52],
	["The Frozen Vigil", "a watch with nobody left to relieve it", -728, -1202, 44], ["Larkspur Green", "they built the houses round the piece that fell", 503, 596, 26], ["The Round Ferry", "never once on time, and never once missed", 458, 402, 26], ["The Counting Gate", "it opens for everyone, and it remembers", 660, 530, 30],
	["The Turning", "where the light was talked out of itself", -2588, -800, 112], ["The Gate That Smiles", "it has been expecting company", -4614, -800, 34], ["The Unmade Throne", "whoever sat here has not finished arriving", -5844, 150, 84], ["The Warforge", "it has never once gone out", -5134, -1010, 62],
	["The Five Doors", "one of them is looking back", -5384, 960, 62], ["The Hanging Cells", "nobody remembers what they were for", -4874, 240, 52], ["The First Thing They Killed", "it took nine days, and it was singing", -5244, 560, 70], ["The Hungry Crystal", "six wardens, and none of them facing out", -5524, -1330, 48],
	["The Basalt Door", "the green stops here. So does mercy", -6689, 335, 36], ["Hall of the Everkiln", "the mouth that fed the sun", -7004, 700, 76], ["The Banked Smith", "asleep, the way coals are asleep", -7151, 641, 62], ["The Last Anvil", "one blow left in the hammer", -7384, 1010, 46],
	["The Quarrel of Four", "stone, sea, storm and flame, still not speaking", -7434, 190, 52], ["The Kept Flame", "small, and older than the mountain", -6564, -1180, 46], ["The Ember Orchard", "the fruit is warm, and it is not fruit", -6704, 1090, 170]] + Corners.isles().filter(func(q): return q.name != "").map(func(q): return [q.name, q.sub, q.x, q.z, float(q.r) + 5.])
var found := {}
const SUBT := {"Hearthwood": "where the fallen arch lies in the grass", "Hollowcrown Keep": "a throne cut from the sky", "Larkspur": "porch lights, always on", "Vantage City": "it never learned to sleep", "Embermesa": "the ground remembers fire", "The Frostspine": "the wind keeps its own counsel", "The Verdance": "green all the way down", "Mirrormere": "the lake that kept the ring's reflection", "The Shallow Sea": "nothing past here but weather", "The Forsworn Span": "it was a promise at one end", "The Vilemarch": "something was invited here", "The Everkiln": "the fire that lit all the others"}
const TALES := {
	"gate": ["Cut Neatly, by the First Gate", "WE BUILT THE BRIDGE FROM OUR SIDE. We asked for nothing but someone to meet us in the middle. Someone did."],
	"watch": ["Scratched at Knee Height", "Forty of us walked this road singing. The road learned the song. If you hear it, do not take the harmony."],
	"throne": ["The Order of Arrival", "First the chair. Then the light. Then the hands, the sword, the crown. The face was to come last, and we ran before it did. He is patient. He only holds together while someone is looking."],
	"forge": ["Tally of the Warforge", "Nine hundred blades. Nine hundred and one. Nobody has come for them. Nine hundred and two."],
	"cells": ["From Inside a Cage", "They never asked me anything. I think that is the part I would complain about, if there were a desk."],
	"beast": ["For the First Thing They Killed", "It had come to see what the noise was. It was older than our word for old. On the ninth day it stopped singing, and that night we found out how quiet the world is."],
	"doors": ["Instructions, Partly Burned", "Of the five doors, four lead out. We marked the other one. We marked it very clearly, in chalk, the week before the rain."],
	"border": ["The Last Green Stone", "Here the invited stop. They will not say why. They stand at the edge with their hounds and look at the smoke, and they lower their voices."],
	"hall": ["Over the Hall Road, in Bronze", "The ring was poured here, in one pour, out of a single day's sunlight. We have been short a day ever since."],
	"smith": ["Left Beside the Smith", "Do not wake him to thank him. Do not wake him to ask. If the ring is ever to be mended he will smell the metal, and wake himself."],
	"circle": ["What the Four Agreed On", "Stone said: it will fall. Storm said: let it. Sea said: on me, then. Flame said nothing, and went home, and has kept the kiln hot since."],
	"anvil": ["To Whoever Holds the Hammer Next", "There is one blow left in it. The lord of the lake knows this, and practises. He misses on purpose. Be kind to him."]}
const BOOKS := [["On the Ring, and Its Falling", "It did not fall all at once. My grandmother's grandmother heard it for nine winters: one long note, dropping. When the note stopped, the lake was there, and the lake was warm."], ["A Mason's Complaint", "They ask me to match the pale stone. It cannot be matched. It cannot be cut either, except along lines it has already chosen. I built the king's chair by asking politely and waiting."], ["Letters to the Lit City", "You write that you have no stars. We have plenty. I am sending a jar of them, by which I mean fireflies. Please do not put them on a sign."], ["Field Notes: The Verdance", "Day 12. Found the same tree again. Day 13. Found the same tree again. Day 14. I believe the tree is finding me."], ["Husbandry of Griffins", "Never approach from above; that is an insult. Never approach from below; that is a request. Approach from the side, with fish."], ["The Frostspine Almanac", "Green lights over the northern range on clear nights. The shepherds say it is the ring dreaming. The astronomers say it is the ring dreaming, but with diagrams."], ["Larkspur Residents' Newsletter", "REMINDER: the hedges are not to exceed the fence. The storm on Tuesday was not organised by the committee. Lost: one cat, orange, previously a different colour."], ["A Short Theory of Doors", "Every age that washed ashore here brought its own doors. None of them agree on which way is in. This is why we are such good neighbours."]]

func lab(l: Label, sz: int, c := Color(1, .97, .9), al := HORIZONTAL_ALIGNMENT_CENTER) -> Label: l.add_theme_font_size_override("font_size", sz); l.add_theme_color_override("font_color", c); l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, .75)); l.add_theme_constant_override("shadow_offset_y", 2); l.add_theme_constant_override("shadow_outline_size", 6); l.horizontal_alignment = al; l.mouse_filter = Control.MOUSE_FILTER_IGNORE; return l
func big(l: Label, sz: int, c := Color(.95, .88, .72), gap := 0) -> Label: # engraved capitals
	lab(l, sz, c); var f := caps; if gap: f = FontVariation.new(); f.base_font = caps.base_font; f.fallbacks = caps.fallbacks; f.spacing_glyph = gap
	l.add_theme_font_override("font", f); return l
func box(c: Color, bc := Color(.86, .72, .46, .0), mx := 14, my := 8) -> StyleBoxFlat: var s := StyleBoxFlat.new(); s.bg_color = c; s.border_color = bc; s.border_width_bottom = 1; s.content_margin_left = mx; s.content_margin_right = mx; s.content_margin_top = my; s.content_margin_bottom = my; return s
func _ready() -> void:
	root.set_anchors_preset(Control.PRESET_FULL_RECT); root.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(root); var fb: Array[Font] = [ThemeDB.fallback_font]; var tx := FontVariation.new(); tx.base_font = load("res://fonts/hollow_text.ttf"); tx.fallbacks = fb; caps = FontVariation.new(); caps.base_font = load("res://fonts/hollow_caps.ttf"); caps.fallbacks = fb; caps.spacing_glyph = 1; th.default_font = tx; th.default_font_size = 18
	var pb := box(Color(.030, .027, .023, .91), Color.TRANSPARENT, 30, 24); pb.border_width_bottom = 0; pb.shadow_color = Color(0, 0, 0, .45); pb.shadow_size = 26; th.set_stylebox("panel", "PanelContainer", pb)
	for q in [["normal", Color(1, .92, .75, .035), .28], ["hover", Color(1, .84, .55, .13), .8], ["pressed", Color(1, .78, .42, .24), 1.], ["hover_pressed", Color(1, .78, .42, .30), 1.], ["focus", Color(0, 0, 0, 0), 0.]]: for k in ["Button", "CheckButton"]: th.set_stylebox(q[0], k, box(q[1], Color(.86, .72, .46, q[2]), 13, 7))
	for q in [["font_color", Color(.80, .76, .67)], ["font_hover_color", Color(1, .95, .84)], ["font_pressed_color", Color(1, .88, .60)], ["font_hover_pressed_color", Color(1, .92, .70)]]: for k in ["Button", "CheckButton"]: th.set_color(q[0], k, q[1])
	var gr := box(Color(.86, .72, .46, .85), Color.TRANSPARENT, 0, 1); var sl := box(Color(.86, .72, .46, .22), Color.TRANSPARENT, 0, 1); th.set_stylebox("slider", "HSlider", sl); th.set_stylebox("grabber_area", "HSlider", gr); th.set_stylebox("grabber_area_highlight", "HSlider", gr)
	root.theme = th
	talk.bbcode_enabled = true; talk.fit_content = true; talk.scroll_active = false; talk.mouse_filter = Control.MOUSE_FILTER_IGNORE; talk.set_anchors_preset(Control.PRESET_CENTER_BOTTOM); talk.anchor_top = .775; talk.anchor_bottom = .775; talk.offset_left = -430; talk.offset_right = 430; talk.add_theme_font_size_override("normal_font_size", 25); talk.add_theme_color_override("default_color", Color(.97, .94, .86)); talk.add_theme_color_override("font_shadow_color", Color(0, 0, 0, .85)); talk.add_theme_constant_override("shadow_offset_x", 1); talk.add_theme_constant_override("shadow_offset_y", 2); talk.add_theme_constant_override("shadow_outline_size", 7); talk.visible = false; root.add_child(talk)
	for q in [[prompt, 22, .74], [toast, 22, .64], [region, 72, .285], [sub, 23, .425]]:
		if q[0] == region: big(region, 72, Color(.97, .90, .74), 8)
		else: lab(q[0], q[1], Color(.95, .90, .79))
		q[0].set_anchors_preset(Control.PRESET_FULL_RECT); q[0].anchor_top = q[2]; q[0].anchor_bottom = q[2]; root.add_child(q[0])
	rule_r = Ornament.rule(620); rule_r.set_anchors_preset(Control.PRESET_CENTER_TOP); rule_r.anchor_top = .40; rule_r.anchor_bottom = .40; rule_r.offset_left = -310; rule_r.offset_right = 310; rule_r.offset_top = -7; rule_r.offset_bottom = 7; root.add_child(rule_r); rule_r.modulate.a = 0; region.modulate.a = 0; sub.modulate.a = 0; toast.modulate.a = 0; lab(perf, 14, Color(.8, 1, .85), HORIZONTAL_ALIGNMENT_LEFT); perf.position = Vector2(14, 12); perf.visible = false; root.add_child(perf)
	bar.set_anchors_preset(Control.PRESET_CENTER_BOTTOM); bar.grow_horizontal = Control.GROW_DIRECTION_BOTH; bar.offset_bottom = -18; bar.offset_top = -80; bar.add_theme_constant_override("separation", 6); root.add_child(bar)
	for s in [["1", "axe", "Axe"], ["2", "pick", "Pick"], ["3", "rod", "Rod"], ["4", "blade", "Blade"], ["Z", "Skyhop Boots", "Skyhop\nBoots"], ["X", "Featherfall Mantle", "Feather\nMantle"], ["C", "Blink Stone", "Blink\nStone"], ["H", "horse", "Horse"], ["G", "griffin", "Griffin"]]:
		if not Play.game and s[1] in ["axe", "pick", "rod", "blade"]: continue
		var b := Button.new(); b.custom_minimum_size = Vector2(62, 62); b.focus_mode = Control.FOCUS_NONE; b.tooltip_text = s[2].replace("\n", " "); for q in [["normal", .42, .30], ["hover", .60, .9], ["pressed", .7, 1.]]: var sb := box(Color(.03, .027, .023, q[1]), Color(.86, .72, .46, q[2])); sb.set_border_width_all(1); b.add_theme_stylebox_override(q[0], sb)
		var ic := Ornament.icon(s[1]); ic.set_anchors_preset(Control.PRESET_FULL_RECT); ic.offset_left = 13; ic.offset_top = 13; ic.offset_right = -13; ic.offset_bottom = -13; b.add_child(ic); var k := big(Label.new(), 13, Color(.95, .82, .56)); k.text = s[0]; k.position = Vector2(6, 1); b.add_child(k); bar.add_child(b); slots[s[1]] = b
		if s[1] in ["horse", "griffin"]: var pc := lab(Label.new(), 12, Color(.95, .86, .62)); pc.set_anchors_preset(Control.PRESET_BOTTOM_WIDE); pc.offset_top = -17; pc.offset_bottom = -1; b.add_child(pc); paces[s[1]] = pc
		b.pressed.connect(_slot.bind(s[1]))
	post = lab(Label.new(), 17, Color(.96, .90, .76, .92), HORIZONTAL_ALIGNMENT_RIGHT); post.set_anchors_preset(Control.PRESET_TOP_RIGHT); post.grow_horizontal = Control.GROW_DIRECTION_BEGIN; post.offset_top = 40; post.offset_right = -18; root.add_child(post); Letters.quiet = "--selftest" in OS.get_cmdline_user_args() or "--shots" in OS.get_cmdline_user_args(); Letters.load_()
	hint = lab(Label.new(), 15, Color(.95, .90, .79, .8), HORIZONTAL_ALIGNMENT_RIGHT); hint.text = "T tour   M map   Tab weather, time & graphics   I satchel   K skills   F1 controls" if Play.game else "M map   J places found   T tour   Tab weather, time & graphics   F1 controls"; hint.set_anchors_preset(Control.PRESET_TOP_RIGHT); hint.grow_horizontal = Control.GROW_DIRECTION_BEGIN; hint.offset_right = -16; hint.offset_top = 12; root.add_child(hint)
	ga.prompt.connect(func(t): prompt.text = t); ga.loot.connect(say); ga.equipped.connect(func(k, n): slots[k].tooltip_text = n; say(n)); pl.msg.connect(say); var cf := ConfigFile.new()
	if not "--selftest" in OS.get_cmdline_user_args() and cf.load("user://settings.cfg") == OK: for n in cf.get_value("g", "found", []): found[n] = true
	for n in cf.get_value("g", "wonders", []): Finds.seen[int(n)] = true
	if cf.has_section_key("g", "stage"): var st: Dictionary = cf.get_value("g", "stage"); for k in pl.stage: pl.stage[k] = clampi(int(st.get(k, 0)), 0, 3)
	pl.staged.connect(func(): _paces(); _save()); _paces()
	_map(); _world(); _help(); _bag(); var sk := VBoxContainer.new(); sk.add_theme_constant_override("separation", 14); var sv := panel("skills", "Skills", 1040); sv.add_child(sk); panels.skills.set_meta("v", sk)

func _paces() -> void: for k in paces: paces[k].text = "+%d%%" % roundi(pl.STAGES[k][pl.stage[k]] * 100.)
func _slot(k: String) -> void:
	if k in ["axe", "pick", "rod"]: ga.equip(k)
	elif k == "blade": var fr: Fray = get_parent().fray; fr.draw_arm(fr.last_arm if fr.arm < 0 else (fr.arm + 1) % 3)
	elif k in ["horse", "griffin"]: pl.set_mount(k if pl.mount != k else "")
	else: pl.toggle(k)
func say(t: String) -> void: toast.text = t; var tw := create_tween(); toast.modulate.a = 1; tw.tween_interval(1.6); tw.tween_property(toast, "modulate:a", 0., .8)
func panel(n: String, title: String, w := 460.) -> VBoxContainer:
	var p := PanelContainer.new(); p.set_anchors_preset(Control.PRESET_CENTER); p.grow_horizontal = Control.GROW_DIRECTION_BOTH; p.grow_vertical = Control.GROW_DIRECTION_BOTH; p.custom_minimum_size.x = w; p.visible = false; root.add_child(p); var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 9); p.add_child(v); var fr := Ornament.frame(); p.add_child(fr); fr.top_level = false; p.sort_children.connect(func(): fr.position = Vector2.ZERO; fr.size = p.size); var l := big(Label.new(), 33, Color(.95, .84, .60), 3); l.text = title; v.add_child(l); v.add_child(Ornament.rule(w * .72)); panels[n] = p; return v
func open(n: String) -> void:
	if Atlas.LEAVES.has(n): atlas.toggle(n); return # the map is a window of its own, and nothing stops for it
	var on: bool = not panels[n].visible if panels.has(n) else false
	for k in panels: panels[k].visible = false
	if on: panels[n].visible = true; if n == "bag": _fill()
	if on and n == "wear": get_parent().wear.fill()
	if on and n == "book_": get_parent().book.fill()
	if on and n == "skills": get_parent().skills.fill(panels.skills.get_meta("v"))
	pl.ui_open = on; pl.lmb = false; pl.rmb = false; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
func _map() -> void:
	atlas = Atlas.new(self); var Z := atlas.leafs("map"); var am := func(x: float, z: float) -> Vector2: return _chart(x, z) * Z.z / Z.s # where a mark goes that keeps its size
	var t := TextureRect.new(); t.texture = load("res://world/map.png"); t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.custom_minimum_size = Vector2(1200, 480); var cm := ShaderMaterial.new(); cm.shader = load("res://shaders/chart.gdshader"); cm.set_shader_parameter("stain", load("res://textures/noise.png")); t.material = cm; t.set_meta("map", true); var fo := lab(Label.new(), 17, Color(.74, .69, .58)); t.set_meta("foot", fo);
	for n in world.places: var a: Array = world.places[n]; var l := big(Label.new(), 20, Color(.09, .05, .03)); l.add_theme_constant_override("shadow_outline_size", 0); l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0)); l.add_theme_constant_override("outline_size", 7); l.add_theme_color_override("font_outline_color", Color(.84, .74, .55, .85)); l.text = "◆ " + n; l.position = _chart(a[0], a[1]); atlas.fit(l, Vector2.ZERO); l.set_meta("off", Vector2(7, 30 if n == "Frostspine" else 14)); t.add_child(l)
	var ov := Control.new(); ov.mouse_filter = Control.MOUSE_FILTER_IGNORE; t.add_child(ov); t.move_child(ov, 0) # the trails, in dashes
	ov.draw.connect(func():
		for q in Corners.isles():
			var T: Array = q.track; for k in range(0, T.size() - 1, 4): ov.draw_line(am.call(T[k][0], T[k][1]), am.call(T[mini(k + 2, T.size() - 1)][0], T[mini(k + 2, T.size() - 1)][1]), Color(.96, .86, .62, .8), 2.6, true); ov.draw_line(am.call(T[k][0], T[k][1]), am.call(T[mini(k + 2, T.size() - 1)][0], T[mini(k + 2, T.size() - 1)][1]), Color(.30, .12, .05, .95), 1.3, true)
			if q.name != "" and not found.has(q.name): ov.draw_arc(am.call(q.x, q.z), 3.4, 0., TAU, 16, Color(.30, .12, .05), 1.5, true))
	map_t = t; _wide(); _patch()
	for n in found: _ink(n)
	t.gui_input.connect(func(e): if atlas.travelled(e): var p: Vector2 = e.position / 480. * 4096. + Vector2(World.X0, -2048.); go(p))
	fo.text = _tally(); atlas.add_leaf("map", t, ov, _chart, 9., fo); root.add_child(atlas)
const Atlas := preload("res://scripts/atlas.gd")
var atlas: Atlas
var map_t: TextureRect
const MS := 650.
func _wide() -> void: # the chart of everything
	var Z := atlas.leafs("wide"); var t := TextureRect.new(); t.texture = load("res://world/land_map.png"); t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.custom_minimum_size = Vector2(MS, MS); var cm := ShaderMaterial.new(); cm.shader = load("res://shaders/chart.gdshader"); cm.set_shader_parameter("stain", load("res://textures/noise.png")); cm.set_shader_parameter("wide", true); t.material = cm; 
	var at := func(x: float, z: float) -> Vector2: return Vector2(x + Land.HALF, z + Land.HALF) / (2. * Land.HALF) * MS
	var am := func(x: float, z: float) -> Vector2: return (at.call(x, z) as Vector2) * Z.z / Z.s
	for z in world.land.zones + [{name = "The Islands", at = [-3072., 0.], sub = "home"}]:
		var l := big(Label.new(), 15, Color(.09, .05, .03)); l.add_theme_constant_override("shadow_outline_size", 0); l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0)); l.add_theme_constant_override("outline_size", 6); l.add_theme_color_override("font_outline_color", Color(.88, .79, .60, .9)); l.text = z.name.replace(" ", "\n"); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.add_theme_constant_override("line_spacing", -5); l.size = Vector2(120, 40); l.position = at.call(z.at[0], z.at[1]); atlas.fit(l, Vector2.ZERO); l.set_meta("off", Vector2(60, 20)); t.add_child(l)
	var fo := lab(Label.new(), 17, Color(.74, .69, .58)); fo.text = wide_line()
	var W: Ways = world.land.ways; var web := PackedVector2Array()
	for p in W.piece.size() / 2: # the roads
		var a := W.piece[p * 2]; var n := W.piece[p * 2 + 1] - 1; var q0: Vector2 = at.call(W.pts[a * 4], W.pts[a * 4 + 2])
		var far_ := Vector2(W.pts[a * 4] - W.pts[(a + n) * 4], W.pts[a * 4 + 2] - W.pts[(a + n) * 4 + 2]).length(); var cuts := clampi(roundi(far_ / 650.), 1, mini(n, 6)) # a drawing of more than some 200,000 points is not drawn at all
		for k in range(1, cuts + 1): var j := a + n * k / cuts; var q1: Vector2 = at.call(W.pts[j * 4], W.pts[j * 4 + 2]); web.append(q0); web.append(q1); q0 = q1
	var ov := Control.new(); chart_o = ov; ov.mouse_filter = Control.MOUSE_FILTER_IGNORE; t.add_child(ov); t.move_child(ov, 0) # its own sheet: the parchment's shader would paint over it
	ov.draw.connect(func():
		for q in Fray.lit.values(): if q is Array: for k in 7: ov.draw_circle(am.call(q[0], q[1]), 27. - k * 3.7, Color(1., .80, .34, .105)) # every lamp you have lit warms the paper
		var big_: float = Z.z / Z.s; if web.size(): ov.draw_set_transform(Vector2.ZERO, 0., Vector2.ONE * big_); ov.draw_multiline(web, Color(.33, .10, .04, .72), 1.1 / big_, true); ov.draw_set_transform(Vector2.ZERO)
		for q in Fray.lit.values(): if q is Array: var c: Vector2 = am.call(q[0], q[1]); ov.draw_colored_polygon([c + Vector2(0, -12.5), c + Vector2(4.9, -2), c + Vector2(3.2, 4.6), c + Vector2(-3.2, 4.6), c + Vector2(-4.9, -2)], Color(.80, .28, .03)); ov.draw_circle(c + Vector2(0, .4), 2.7, Color(1., .90, .55))
		for i: int in Errand.got: if Errand.got[i][0] == Errand.END: var s_: Array = get_parent().errand.seat(i); var c: Vector2 = am.call(s_[0], s_[1]) + Vector2(0, 15); ov.draw_colored_polygon([c + Vector2(-6, -7), c + Vector2(6, -7), c + Vector2(4.2, 7), c + Vector2(-4.2, 7)], Color(1., .66, .20)); ov.draw_line(c + Vector2(0, -7), c + Vector2(0, 7), Color(.62, .22, .05), 1.2, true); ov.draw_line(c + Vector2(-6.8, -7), c + Vector2(6.8, -7), Color(.30, .10, .04), 2.4, true); ov.draw_line(c + Vector2(-5, 7), c + Vector2(5, 7), Color(.30, .10, .04), 2.4, true)
		for q in W.towns: var c: Vector2 = am.call(q.x, q.q); var r := 3.2 if q.main else 1.9; ov.draw_circle(c, r + 1.2, Color(.95, .88, .70)); ov.draw_circle(c, r, Color(.55, .08, .04) if q.main else Color(.16, .09, .05))
		for i: int in Letters.stamps: var c: Vector2 = am.call(W.towns[i].x, W.towns[i].q); ov.draw_circle(c, 2.1, Color(.98, .74, .22))
		for l in Letters.held: var c: Vector2 = am.call(W.towns[int(l.to)].x, W.towns[int(l.to)].q); ov.draw_arc(c, 8., 0., TAU, 24, Color(.10, .22, .55), 2.4, true)
		for i: int in Errand.got: if Errand.got[i][0] != Errand.END: var g: Vector2 = get_parent().errand.goal(i); var c: Vector2 = am.call(g.x, g.y); ov.draw_arc(c, 11., 0., TAU, 24, Color(.72, .26, .06), 2.6, true); ov.draw_circle(c, 2.4, Color(.72, .26, .06))
		for q in Quarters.on_map(): # the great fortress, and the six places: a little keep in ink, red once one has been there
			var c: Vector2 = am.call(q[2], q[3]); var k := Color(.93, .85, .66); for s in [1.35, 1.]: ov.draw_colored_polygon([Vector2(-8, 7), Vector2(-8, -5), Vector2(-4.6, -5), Vector2(-4.6, -1.6), Vector2(-2.4, -1.6), Vector2(-2.4, -10), Vector2(0, -13), Vector2(2.4, -10), Vector2(2.4, -1.6), Vector2(4.6, -1.6), Vector2(4.6, -5), Vector2(8, -5), Vector2(8, 7)].map(func(v): return c + v * s), k); k = Color(.62, .06, .04) if q[6] else Color(.16, .09, .05)
		for q in Vistas.on_map(): # the shapes of the land: a leaning peak, red once whoever stood there is at rest
			var c: Vector2 = am.call(q[2], q[3]); var k := Color(.93, .85, .66); for s in [1.4, 1.]: ov.draw_colored_polygon([Vector2(-6.4, 5), Vector2(-1.2, -8.5), Vector2(1.4, -3.4), Vector2(2.8, -5.2), Vector2(6.4, 5)].map(func(v): return c + v * s), k); k = Color(.62, .06, .04) if q[6] else Color(.16, .09, .05)
		for i: int in Trade.maps: if not Finds.seen.has(i): var c: Vector2 = am.call(Finds.all[i][2], Finds.all[i][3]); ov.draw_arc(c, 6.5, .3, TAU - .5, 20, Color(.62, .06, .04), 2.2, true); ov.draw_line(c + Vector2(-2.4, -2.4), c + Vector2(2.4, 2.4), Color(.62, .06, .04), 1.8, true); ov.draw_line(c + Vector2(-2.4, 2.4), c + Vector2(2.4, -2.4), Color(.62, .06, .04), 1.8, true)
		if not Play.game: for i in Finds.all.size(): if not Finds.seen.has(i) and Finds.all[i][0] != "harbour": var c: Vector2 = am.call(Finds.all[i][2], Finds.all[i][3]); ov.draw_polyline([c + Vector2(0, -4.2), c + Vector2(3., 0), c + Vector2(0, 4.2), c + Vector2(-3., 0), c + Vector2(0, -4.2)], Color(.05, .30, .36, .62), 1.2, true) # said to be there: an empty mark until you have stood in front of it
		for i: int in Finds.seen: if i < Finds.all.size(): var c: Vector2 = am.call(Finds.all[i][2], Finds.all[i][3]); ov.draw_colored_polygon([c + Vector2(0, -6), c + Vector2(4.4, 0), c + Vector2(0, 6), c + Vector2(-4.4, 0)], Color(.95, .88, .70)); ov.draw_colored_polygon([c + Vector2(0, -4.4), c + Vector2(3.1, 0), c + Vector2(0, 4.4), c + Vector2(-3.1, 0)], Color(.05, .38, .42)))
	t.gui_input.connect(func(e):
		if not e is InputEventMouse: return
		var r_: float = atlas.near("wide"); var best = null; var bd := 8. * r_
		for q in W.towns: var l: float = (at.call(q.x, q.q) as Vector2).distance_to(e.position); if l < bd: bd = l; best = q
		var won := -1
		for i: int in Finds.seen: if i < Finds.all.size(): var l: float = (at.call(Finds.all[i][2], Finds.all[i][3]) as Vector2).distance_to(e.position); if l < bd: bd = l; won = i
		var said := -1
		if won < 0 and not Play.game: for i in Finds.all.size(): if not Finds.seen.has(i) and Finds.all[i][0] != "harbour": var l: float = (at.call(Finds.all[i][2], Finds.all[i][3]) as Vector2).distance_to(e.position); if l < minf(bd, 6. * r_): bd = l; won = i; said = i
		var pl_ := []; for q in Vistas.on_map() + Quarters.on_map(): var l: float = (at.call(q[2], q[3]) as Vector2).distance_to(e.position) - 4. * r_; if l < bd: bd = l; pl_ = q
		fo.text = "%s,  %s" % [pl_[0], pl_[1]] if pl_.size() else "Not seen yet:  " + Finds.hint(said) if said >= 0 else Finds.title(won) if won >= 0 else wide_line() if best == null else "%s,  %s" % [best.n, Talk.greeting(best, world.land.zones[int(best.z)])]
		if not atlas.travelled(e): return
		if pl_.size(): get_parent().journey(pl_[2] + sin(pl_[4]) * pl_[5], pl_[3] + cos(pl_[4]) * pl_[5], pl_[4]); return
		if won >= 0: var w: Array = Finds.all[won]; var off := (26. + Finds.room(won) if w[0] in ["mark", "realm"] or Finds.great(won) else 48.) if w[0] != "harbour" else -34.; get_parent().journey(w[2] + sin(w[4]) * off, w[3] + cos(w[4]) * off, w[4])
		elif best != null: var s: float = (best.r + 26.) * (1. if int(best.ends) & 1 else -1.); get_parent().journey(best.x + sin(best.a) * s, best.q + cos(best.a) * s, best.a + (0. if s > 0. else PI))
		else: var p: Vector2 = e.position / MS * 2. * Land.HALF - Vector2.ONE * Land.HALF; get_parent().journey(p.x, p.y))
	atlas.add_leaf("wide", t, ov, at, 16., fo)
func _patch() -> void: # the third island: thirty-two squares, one road, and the doors
	var D: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://world/patchwork.json")); var Z := atlas.leafs("patch"); var E: Array = D.chart
	var t := TextureRect.new(); t.texture = load("res://world/patch_map.png"); t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.custom_minimum_size = Vector2(MS, MS); var cm := ShaderMaterial.new(); cm.shader = load("res://shaders/chart.gdshader"); cm.set_shader_parameter("stain", load("res://textures/noise.png")); cm.set_shader_parameter("wide", true); t.material = cm;
	var at := func(x: float, z: float) -> Vector2: return Vector2(x - E[0], z - E[1]) / float(E[2]) * MS
	var am := func(x: float, z: float) -> Vector2: return (at.call(x, z) as Vector2) * Z.z / Z.s
	for r in 6: for c in 6: if D.names[r][c]: var l := big(Label.new(), 13, Color(.09, .05, .03)); l.add_theme_constant_override("shadow_outline_size", 0); l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0)); l.add_theme_constant_override("outline_size", 5); l.add_theme_color_override("font_outline_color", Color(.88, .79, .60, .9)); l.text = String(D.names[r][c]).replace(" ", "\n"); l.add_theme_constant_override("line_spacing", -5); l.size = Vector2(100, 30); l.position = at.call(-1024. + c * 1024. + 512., 5120. + r * 1024. + 430.); atlas.fit(l, Vector2.ZERO); l.set_meta("off", Vector2(50, 15)); t.add_child(l)
	var fo := lab(Label.new(), 17, Color(.74, .69, .58)); var line := "One square kilometre of every country, sewn together.  Double-click to travel"; fo.text = line; var W: Ways = world.land.ways; var web := PackedVector2Array()
	for p in W.piece.size() / 2:
		var a := W.piece[p * 2]; var n := W.piece[p * 2 + 1] - 1; if W.pts[a * 4] < E[0] - 600. or W.pts[a * 4] > E[0] + E[2] + 600. or W.pts[a * 4 + 2] < E[1] or W.pts[a * 4 + 2] > E[1] + E[2] + 600.: continue
		for k in range(0, n, 3): var j := a + k; var j1 := a + mini(k + 3, n); web.append(at.call(W.pts[j * 4], W.pts[j * 4 + 2])); web.append(at.call(W.pts[j1 * 4], W.pts[j1 * 4 + 2]))
	var near := []; for q in W.towns: if q.x > E[0] and q.x < E[0] + E[2] and q.q > E[1] and q.q < E[1] + E[2]: near.append([q.x, q.q, 0, q.n + ",  a town", q.a])
	for q in D.here: near.append([q[1], q[2], 1, "A door to %s" % world.land.zones[int(q[0])].name, q[4]])
	for q in Corners.on_map(): near.append([q[2], q[3], 3, q[0], q[4], q[5], q[1]])
	for i in Finds.all.size(): var q: Array = Finds.all[i]; if q[2] > E[0] and q[2] < E[0] + E[2] and q[3] > E[1] and q[3] < E[1] + E[2]: near.append([q[2], q[3], 2, i, q[4]])
	var ov := Control.new(); ov.mouse_filter = Control.MOUSE_FILTER_IGNORE; t.add_child(ov); t.move_child(ov, 0)
	ov.draw.connect(func():
		var big_: float = Z.z / Z.s; if web.size(): ov.draw_set_transform(Vector2.ZERO, 0., Vector2.ONE * big_); ov.draw_multiline(web, Color(.95, .86, .62, .9), 3.4 / big_, true); ov.draw_multiline(web, Color(.48, .08, .04, .95), 1.6 / big_, true); ov.draw_set_transform(Vector2.ZERO)
		for q in near:
			var c: Vector2 = am.call(q[0], q[1])
			if q[2] == 0: ov.draw_circle(c, 4.8, Color(.95, .88, .70)); ov.draw_circle(c, 3.4, Color(.55, .08, .04))
			elif q[2] == 1: ov.draw_rect(Rect2(c - Vector2(3.6, 5.4), Vector2(7.2, 10.4)), Color(.95, .88, .70)); ov.draw_rect(Rect2(c - Vector2(2.3, 4.1), Vector2(4.6, 9.1)), Color(.06, .40, .52))
			elif q[2] == 3:
				ov.draw_circle(c, 4.4, Color(.95, .88, .70)); ov.draw_arc(c, 4.4, 0., TAU, 18, Color(.34, .17, .05), 1.3, true)
				if Corners.named(q[3]): ov.draw_circle(c, 2.6, Color(.80, .42, .06))
			else: var R := [c + Vector2(0, -5.4), c + Vector2(4., 0), c + Vector2(0, 5.4), c + Vector2(-4., 0), c + Vector2(0, -5.4)]; ov.draw_colored_polygon(PackedVector2Array(R.slice(0, 4)), Color(.05, .38, .42) if Finds.seen.has(q[3]) else Color(.95, .88, .70, .55)); ov.draw_polyline(PackedVector2Array(R), Color(.05, .24, .28), 1.2, true))
	t.gui_input.connect(func(e):
		if not e is InputEventMouse: return
		var best := []; var bd := 9. * atlas.near("patch"); for q in near: var l: float = (at.call(q[0], q[1]) as Vector2).distance_to(e.position); if l < bd: bd = l; best = q
		fo.text = line if best.is_empty() else best[3] if best[2] < 2 else ("%s,  %s" % [best[3], best[6]] if Corners.named(best[3]) else "Not seen yet:  something somebody set down here") if best[2] == 3 else Finds.title(best[3]) if Finds.seen.has(best[3]) else "Not seen yet:  " + Finds.hint(best[3])
		if not atlas.travelled(e): return
		if best.is_empty(): var p: Vector2 = e.position / MS * float(E[2]) + Vector2(E[0], E[1]); get_parent().journey(p.x, p.y); return
		var s: float = best[5] if best[2] == 3 else [60., 12., 46.][best[2]]; get_parent().journey(best[0] + sin(best[4]) * s, best[1] + cos(best[4]) * s, best[4]))
	atlas.add_leaf("patch", t, ov, at, 9., fo)
var chart_o: Control
func _chart(x: float, z: float) -> Vector2: return Vector2(x - World.X0, z + 2048.) / 4096. * 480.
func _ink(n: String) -> void: # a found place, drawn on the chart in the mapmaker's red
	for q in LAND:
		if q[0] != n: continue
		var l := big(Label.new(), 26, Color(.66, .07, .04)); l.add_theme_constant_override("shadow_outline_size", 0); l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0)); l.add_theme_constant_override("outline_size", 7); l.add_theme_color_override("font_outline_color", Color(.93, .85, .66)); l.text = "◆"; l.size = Vector2(26, 30); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.position = _chart(q[2], q[3]); atlas.fit(l, Vector2.ZERO); l.set_meta("off", Vector2(13, 15)); map_t.add_child(l); atlas._write_on(l, atlas.near("map"))
		l.mouse_filter = Control.MOUSE_FILTER_PASS; var fo: Label = map_t.get_meta("foot"); l.mouse_entered.connect(func(): fo.text = "%s,  %s" % [q[0], q[1]]); l.mouse_exited.connect(func(): fo.text = _tally())
	(map_t.get_meta("foot") as Label).text = _tally()
func wide_line() -> String: return "512 km from edge to edge.  %sDouble-click to travel" % ("%d of %d wonders seen.  " % [Finds.seen.size(), Finds.all.size()] if Finds.seen.size() else "")
func _tally() -> String: return "%d of %d places found%s.  Double-click to travel" % [found.size(), LAND.size(), ",  %d of 5 notes woken" % (5 - Talk.notes.size()) if Play.game and Talk.notes.size() < 5 and not Talk.whole else ""]
func announce(t: String, line: String, size := 72) -> void:
	region.text = t; region.add_theme_font_size_override("font_size", size); sub.text = line; if title_tw: title_tw.kill()
	title_tw = create_tween().set_parallel(); var w := 0.
	for q in [region, rule_r, sub]: title_tw.tween_property(q, "modulate:a", 1., 1.5).set_delay(w); title_tw.tween_property(q, "modulate:a", 0., 1.8).set_delay(5.2); w += .35
var look_t := 0.
func go(p: Vector2) -> void:
	world.land.shift(Vector2.ZERO); world.land.update(0., Vector3(p.x, 0, p.y), true)
	var q := PhysicsRayQueryParameters3D.create(Vector3(p.x, 700, p.y), Vector3(p.x, -50, p.y), 1); var y := maxf(world.height(p.x, p.y), -1.); world.focus = Vector3(p.x, y, p.y); world.stream(true); await get_tree().physics_frame; await get_tree().physics_frame; pl.warp(Vector3(p.x, y + .3, p.y))
func row(v: Control, items: Array, cb: Callable, cur: Callable) -> void:
	var g := HFlowContainer.new(); g.add_theme_constant_override("h_separation", 5); g.add_theme_constant_override("v_separation", 5); v.add_child(g)
	for i in items: var b := Button.new(); b.text = i; b.focus_mode = Control.FOCUS_NONE; b.toggle_mode = true; b.set_pressed_no_signal(cur.call() == i); g.add_child(b); b.pressed.connect(func(): cb.call(i); for c in g.get_children(): c.set_pressed_no_signal(c.text == i))
func head(v: Control, t: String) -> void: var l := big(Label.new(), 19, Color(.84, .72, .48)); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT; l.text = t; v.add_child(l)
func _world() -> void:
	var v := panel("world", "World", 560); head(v, "Weather"); row(v, ["Automatic"] + Env.W.keys(), func(i): env.auto_weather = i == "Automatic"; if i != "Automatic": env.weather = i, func(): return "Automatic")
	head(v, "Time of day"); var s := HSlider.new(); s.max_value = 24; s.step = .05; s.value = env.hour; v.add_child(s); s.value_changed.connect(func(x): env.hour = x); s.set_meta("live", true); panels.world.set_meta("s", s); row(v, ["Paused", "Slow", "Fast"], func(i): env.speed = {"Paused": 0., "Slow": .02, "Fast": .35}[i], func(): return "Slow")
	head(v, "Graphics"); var Q := ["Performance", "Balanced", "High", "Ultra (global illumination)"]; row(v, Q, func(i): env.set_quality(Q.find(i)); _save(), func(): return Q[env.quality])
	var h := HBoxContainer.new(); v.add_child(h); var b := Button.new(); b.text = "Play the tour"; b.focus_mode = Control.FOCUS_NONE; h.add_child(b); b.pressed.connect(func(): get_parent().tour.play()); var bb := Button.new(); bb.text = "Benchmark"; (func(): bb.text = "Benchmark (about %d min)" % get_parent().tour.bench_mins()).call_deferred(); bb.focus_mode = Control.FOCUS_NONE; h.add_child(bb); bb.pressed.connect(func(): get_parent().tour.bench()); var x := Button.new(); x.text = "Full screen or window (F11)"; x.focus_mode = Control.FOCUS_NONE; h.add_child(x); x.pressed.connect(func(): get_parent().fill_screen(DisplayServer.window_get_mode() < 3)); var z := Button.new(); z.text = "Quit"; z.focus_mode = Control.FOCUS_NONE; h.add_child(z); z.pressed.connect(func(): get_tree().quit())
func _save() -> void:
	if "--selftest" in OS.get_cmdline_user_args(): return # checks neither read a player's settings nor leave their own behind
	var c := ConfigFile.new(); c.set_value("g", "q", env.quality); c.set_value("g", "found", found.keys()); c.set_value("g", "wonders", Finds.seen.keys()); c.set_value("g", "stage", pl.stage); c.set_value("g", "window", DisplayServer.window_get_mode() < 3); c.save("user://settings.cfg")
func result(out: String) -> void: ## what the benchmark found: the gist, the whole of it to scroll through, and a way to get at the file. Never larger than the screen
	var at := ProjectSettings.globalize_path("user://benchmark.txt"); var n := "result"; if panels.has(n): panels[n].queue_free(); panels.erase(n)
	var v := panel(n, "Benchmark", 900); var all := ""; for l in out.split("\n"): if l.begins_with("Overall"): all = l.substr(8).strip_edges()
	var g := lab(Label.new(), 22, Color.WHITE); g.text = all.get_slice("fps", 0).strip_edges() + " frames a second overall" if all else "Stopped early"; v.add_child(g)
	var s := ScrollContainer.new(); s.custom_minimum_size = Vector2(860, minf(620., root.get_viewport_rect().size.y - 330.)); s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; v.add_child(s)
	var l := lab(Label.new(), 14, Color.WHITE, HORIZONTAL_ALIGNMENT_LEFT); var fo := SystemFont.new(); fo.font_names = PackedStringArray(["Consolas", "DejaVu Sans Mono", "monospace"]); l.add_theme_font_override("font", fo); l.text = out; s.add_child(l)
	var w := lab(Label.new(), 15, Color(.85, .78, .62)); w.text = "Saved as " + at; w.autowrap_mode = TextServer.AUTOWRAP_ARBITRARY; w.custom_minimum_size.x = 860; v.add_child(w)
	var h := HBoxContainer.new(); h.alignment = BoxContainer.ALIGNMENT_CENTER; h.add_theme_constant_override("separation", 14); v.add_child(h)
	for q in [["Show the file", func(): OS.shell_show_in_file_manager(at)], ["Copy the results", func(): DisplayServer.clipboard_set(out)], ["Close", func(): open("")]]:
		var b := Button.new(); b.text = q[0]; b.focus_mode = Control.FOCUS_NONE; h.add_child(b); b.pressed.connect(q[1]); if q[0].begins_with("Copy"): b.pressed.connect(func(): b.text = "Copied")
	open(n)
func _help() -> void:
	var v := panel("help", "Controls", 880); var g := HBoxContainer.new(); g.add_theme_constant_override("separation", 44); v.add_child(g)
	var cols := [[["Mouse", ""], ["Hold right", "turn camera and character"], ["Hold left", "look around freely"], ["Both", "run forward"], ["Middle click", "auto-run, on or off"], ["Wheel", "zoom"], ["On foot", ""], ["W  S", "forward, back"], ["A  D", "turn, or strafe with right mouse"], ["Shift", "sprint"], ["Space", "jump, twice for double jump"], ["F", "blink forward"], ["Ctrl", "dive in water, Space to rise"]],
		[["Tools", ""], ["1  2  3", "axe, pick, rod; again to swap type"], ["4", "draw a blade; again for the next"], ["Click  Ctrl  Q", "with a blade: strike, roll, Daybreak"], ["V", "with a blade: keep your eye on one"], ["R", "with a blade: drink from the flask"], ["5", "put it away"], ["E", "gather, hook a fish, read, talk, play"], ["Z  X  C", "Skyhop, Featherfall, Blink charms"], ["Mounts", ""], ["H", "horse"], ["G", "griffin"], ["R", "speed stage, Shift R back"], ["Space  Ctrl", "climb, descend"], ["Hold right", "fly where you look"], ["Shift", "high up: ride the windroad"], ["Menus", ""], ["T", "watch the guided tour"], ["F11", "full screen or window"], ["M", "map: stays open as you go"], ["N", "small map, large map"], ["Tab", "weather, time, graphics"], ["J", "what there is to do"], ["I  K  O", "satchel, skills, wardrobe"], ["F3   F10", "performance, hide interface"]]]
	if not Play.game: cols[1] = [["Looking", ""], ["E", "open, read, look closer, ride, say hello"], ["Z  X  C", "Skyhop, Featherfall, Blink charms"], ["Mounts", ""], ["H", "horse"], ["G", "griffin"], ["R", "speed stage, Shift R back"], ["Space  Ctrl", "climb, descend"], ["Hold right", "fly where you look"], ["Shift", "high up: ride the windroad"], ["Menus", ""], ["M", "map: stays open as you go"], ["N", "small map, large map"], ["J", "places found, and what is near"], ["T", "watch the guided tour"], ["Tab", "weather, time, graphics"], ["I   O", "satchel, wardrobe"], ["F11", "full screen or window"], ["F3   F10", "performance, hide interface"]]
	for c in cols:
		var gr := GridContainer.new(); gr.columns = 2; gr.add_theme_constant_override("h_separation", 18); gr.add_theme_constant_override("v_separation", 3); g.add_child(gr)
		for r in c: var hd: bool = r[1] == ""; for i in 2: var l := big(Label.new(), 19, Color(.84, .72, .48)) if hd else lab(Label.new(), 18, Color(.95, .84, .60) if i == 0 else Color(.86, .82, .74)); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT; l.text = r[i]; l.custom_minimum_size.x = [96, 270][i]; gr.add_child(l)
	var e := lab(Label.new(), 17, Color(.74, .69, .58)); e.text = "Press F1 or Esc to close"; v.add_child(e)
var bagl := VBoxContainer.new()
func _bag() -> void: var v := panel("bag", "Satchel", 640); v.add_child(bagl)
var post: Label
var post_t := 0.
func posted(line: String) -> void: # a letter handed over, or taken
	post_t = 0.; if line != "": announce("Delivered", line, 58); look_t = 7.
	if chart_o: chart_o.queue_redraw()
func _post(d: float) -> void: # the line under the hints: where the nearest letter wants to go
	post_t -= d; if post_t > 0. or not Play.game: return
	post_t = .5; var p := pl.global_position; var o := world.land.org; var n := Letters.nearest(world.land, p.x + o.x, p.z + o.y); var ate := "%s: %s, %d min" % [Trade.MEALS[Trade.meal][0], Trade.MEALS[Trade.meal][3], ceili(Trade.left / 60.)] if Trade.meal != "" else ""; var er: String = get_parent().errand.line() if get_parent().errand else ""; if er != "": ate = er + ("\n" + ate if ate != "" else "")
	post.text = ate; post.visible = not n.is_empty() or ate != ""; if n.is_empty(): return
	var t: Dictionary = n[1]; var here: bool = n[2] < t.r + 20.
	post.text = "Letter for %s: you are here, ask anyone" % n[0].who if here else "Letter for %s, %s:  %s %s" % [n[0].who, t.n, "%.1f km" % (n[2] * .001) if n[2] > 950. else "%d m" % (roundi(n[2] / 10.) * 10), Talk.bearing(Vector3(p.x + o.x, 0, p.z + o.y), Vector2(t.x, t.q)).to_lower()]
	if ate != "": post.text += "\n" + ate
	if Letters.held.size() > 1: post.text += "\nand %d more" % (Letters.held.size() - 1)
func _fill() -> void:
	for c in bagl.get_children(): c.queue_free()
	head(bagl, "Charms: click to enable or disable")
	for n in pl.charms: var b := CheckButton.new(); b.text = "%s   -   %s" % [n, {"Skyhop Boots": "a second jump in mid-air", "Featherfall Mantle": "fall slowly", "Blink Stone": "step fifteen metres through the world"}[n]]; b.button_pressed = pl.charms[n]; b.focus_mode = Control.FOCUS_NONE; bagl.add_child(b); b.pressed.connect(func(): pl.toggle(n))
	head(bagl, "From behind the doors: %d of 8" % Letters.gifts.size()); var gr := HBoxContainer.new(); gr.alignment = BoxContainer.ALIGNMENT_CENTER; bagl.add_child(gr); var said := lab(Label.new(), 16, Color(.84, .79, .69)); bagl.add_child(said)
	for g in Elsewhere.PLACES:
		var t := TextureRect.new(); t.texture = Skills.picture("gift_" + g[0]); t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.custom_minimum_size = Vector2(74, 74); t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; var own: bool = Letters.gifts.has(g[0]); if not own: t.modulate = Color(.05, .05, .06, .9)
		gr.add_child(t); t.mouse_entered.connect(func(): said.text = "%s.  %s." % [g[3], g[5]] if own else "Somewhere there is a door with no house, and a light on behind it.")
	said.text = "Point at one to see what it does." if Letters.gifts.size() else "Some doors stand in fields, with no house, and a light on behind them."
	if Letters.friends.size():
		head(bagl, "Friends: who comes when you press H"); var row := HFlowContainer.new(); bagl.add_child(row)
		for k in [""] + Letters.friends.keys(): var b := Button.new(); b.toggle_mode = true; b.button_pressed = Letters.steed == k; b.text = "Horse" if k == "" else Beasts.STEEDS[k][5]; b.focus_mode = Control.FOCUS_NONE; b.pressed.connect(func(): Letters.steed = k; Letters.save_(); (pl.set_mount("") if pl.mount == "horse" else null); _fill()); row.add_child(b)
	if not Play.game: return
	if Letters.done or Letters.held.size():
		head(bagl, "Letters"); var pl_ := lab(Label.new(), 16, Color.WHITE, HORIZONTAL_ALIGNMENT_LEFT); pl_.text = "\n".join(Letters.held.map(func(q): return "for %s, in %s" % [q.who, world.land.ways.towns[int(q.to)].n])) + ("\n" if Letters.held.size() else "") + "%d carried, to %d of %d towns. They call you %s." % [Letters.done, Letters.stamps.size(), world.land.ways.towns.size(), Letters.rank()]; bagl.add_child(pl_)
	head(bagl, "Gathered   (smiths, cooks and merchants want it)     %d coins" % Trade.coin); var l := lab(Label.new(), 16, Color.WHITE, HORIZONTAL_ALIGNMENT_LEFT); l.text = "Nothing yet." if ga.bag.is_empty() else "\n".join(ga.bag.keys().map(func(k): return "%d   %s" % [ga.bag[k], k])); bagl.add_child(l)
func read(tale := "") -> void:
	var b: Array = TALES[tale] if tale != "" else BOOKS.pick_random(); page(b[0], b[1])
func page(title: String, text: String) -> void:
	if panels.has("book"): panels.book.queue_free(); panels.erase("book")
	var v := panel("book", title, 540); var l := lab(Label.new(), 24, Color(.93, .88, .78)); l.text = text; l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.custom_minimum_size.x = 500; v.add_child(l); head(v, "E or Esc to close"); open("book")
func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo:
		match e.physical_keycode:
			KEY_M: atlas.toggle()
			KEY_N: atlas.resize_()
			KEY_TAB: open("world")
			KEY_I, KEY_B: open("bag")
			KEY_K: if Play.game: open("skills")
			KEY_O: open("wear")
			KEY_J: open("book_")
			KEY_F1: open("help")
			KEY_F10: root.visible = not root.visible
			KEY_ESCAPE:
				if atlas.visible and not pl.ui_open: atlas.hide()
				else: open("")
			KEY_E: if panels.has("book") and panels.book.visible: open("book"); get_viewport().set_input_as_handled()
var told_ := 0.
func _far(d: float) -> void: # somebody who has never left the islands is told, once in a while, that there is more
	if Play.game or Letters.quiet or Finds.seen.size() or pl.ui_open or pl.cam_free or world.land.away(pl.global_position.x, pl.global_position.z): return
	told_ += d; if told_ < 45. or look_t > 0.: return
	told_ = -600.; announce("There Is a Wide World", "thirty-two countries past the sea. Press M, or walk through the door on the green", 58); look_t = 8.
func update(d: float) -> void:
	_post(d); _far(d)
	hush = maxf(hush - d, 0.); talk.visible = hush > 0.; talk.modulate.a = minf(hush * 2., 1.)
	wait_ = wait_ + d if env.region != seen else 0.
	if wait_ > .35 and look_t > 4.: seen = env.region # something has just said its own name here, and the country keeps quiet about it
	elif wait_ > .35: # not for a border grazed, nor while the world is being moved
		seen = env.region; var lo: Vector2 = world.land.org if world.land else Vector2.ZERO; var sq: bool = world.land != null and world.land.away(get_parent().pl.global_position.x, get_parent().pl.global_position.z) and world.land.zone_i >= 0 and Land.sewn(get_parent().pl.global_position.x + lo.x, get_parent().pl.global_position.z + lo.y) < .2
		if sq: announce("A Square of " + seen, "a kilometre of it, sewn in with the rest", 58)
		else: announce(seen, SUBT.get(seen, _sub(seen))); look_t = 4.
	var tn: Dictionary = world.land.town; var here: bool = not tn.is_empty() and world.land.away(pl.global_position.x, pl.global_position.z) and Vector2(tn.x - world.land.org.x - pl.global_position.x, tn.q - world.land.org.y - pl.global_position.z).length() < tn.r + 25. and pl.global_position.y < tn.y + 60.
	if here and seen_town != tn.n: seen_town = tn.n; announce(tn.n, Talk.greeting(tn, world.land.zones[int(tn.z)]), 66); look_t = 5.
	elif not here and env.beyond.is_empty(): seen_town = ""
	look_t -= d
	if look_t <= 0. and not pl.cam_free:
		look_t = .5; var p := pl.global_position
		if world.land.away(p.x, p.z): for i: int in Finds.near(p.x + world.land.org.x, p.z + world.land.org.y, 460.):
			if Finds.seen.has(i) or Finds.all[i][0] in ["cave", "realm"] or Vector2(Finds.all[i][2] - p.x - world.land.org.x, Finds.all[i][3] - p.z - world.land.org.y).length() > 40. + Finds.room(i) + 4. * Skills.up("find") or p.y > world.height(p.x, p.z) + 60.: continue
			Finds.seen[i] = true; _save(); announce(Finds.title(i), Finds.lore(i), 60); Skills.gain("find", 120. if Finds.all[i][0] != "harbour" else 40.); look_t = 8.; Fx.sound(self, "discover", -4.); if chart_o: chart_o.queue_redraw()
		for q in LAND:
			if not found.has(q[0]) and Vector2(p.x - q[2], p.z - q[3]).length() < q[4] and (p.y < world.height(p.x, p.z) + 45. or env.region == "The Forsworn Span"): found[q[0]] = true; _ink(q[0]); _save(); announce(q[0], q[1], 60); Skills.gain("find", 60.); look_t = 7.; break
	hint.modulate.a = lerpf(hint.modulate.a, 1. if Time.get_ticks_msec() < 90000 or pl.ui_open else 0., 1. - exp(-d * .8)) # gone once you have settled in
	for k in slots: var on: bool = pl.charms.get(k, false) or pl.mount == k or ga.kind == k or k == "blade" and pl.blade; slots[k].modulate = Color(1.2, 1.12, .95) if on else Color(.66, .66, .66, .72)
	if panels.world.visible: (panels.world.get_meta("s") as HSlider).set_value_no_signal(env.hour)
	atlas.update(d)
	frames.append(d * 1000.); if frames.size() > 240: frames.remove_at(0)
	if perf.visible and Engine.get_process_frames() % 15 == 0:
		var s := frames.duplicate(); s.sort(); var av := 0.; for x in s: av += x
		av /= s.size(); perf.text = "%d fps   avg %.2f ms   99%% %.2f ms\ndraws %d   tris %.2f M   VRAM %d MB\ngpu %.2f ms   render cpu %.2f ms\n%s, %s   (%d, %d, %d)" % [roundi(1000. / av), av, s[int(s.size() * .99)], Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576., RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid()), RenderingServer.viewport_get_measured_render_time_cpu(get_viewport().get_viewport_rid()), env.region, env.weather, pl.global_position.x, pl.global_position.y, pl.global_position.z]
func _sub(n: String) -> String:
	for z: Dictionary in world.land.zones: if z.name == n: return z.get("sub", "")
	return "nothing but weather between here and there"
