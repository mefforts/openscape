extends Panel
## The map: a window of its own that stays open while one walks, rides or flies. Moved by its top bar, sized from any edge, zoomed with the wheel at the cursor, drawn about with the
## left button; a double click travels. Three leaves (the two islands, the Patchwork, the wide world); it turns to the one the hero is on. Two sizes, N goes between them, and both are remembered
const LEAVES := {map = ["The Two Islands", "Islands"], patch = ["The Patchwork", "Patchwork"], wide = ["The Wide World", "Wide World"]}
const EDGE := 9.
const TOP := 34.
var ui: CanvasLayer
var leaf := "map"
var L := {} # leaf -> {t, ov, at, base, z, s, off, top: the most it can be magnified, foot}
var clip := Control.new()
var name_l := Label.new()
var tabs := {}
var eye: Button ## keep the hero in the middle
var thin: Button ## let the world show through while under way
var follow := true
var small := false
var rects := {big = Rect2(), small = Rect2()}
var grip := Vector2i.ZERO
var moving := false
var panning := false
var gone := 0. # how far the hand has moved since it took hold
var key_was := ""
var save_t := -1.

func _init(u: CanvasLayer) -> void: ui = u
func _ready() -> void:
	visible = false; mouse_filter = Control.MOUSE_FILTER_STOP; clip_contents = false
	var s := StyleBoxFlat.new(); s.bg_color = Color(.030, .027, .023, .94); s.border_color = Color(.86, .72, .46, .55); s.set_border_width_all(1); s.shadow_color = Color(0, 0, 0, .45); s.shadow_size = 14; add_theme_stylebox_override("panel", s)
	clip.clip_contents = true; clip.mouse_filter = Control.MOUSE_FILTER_STOP; add_child(clip); clip.gui_input.connect(_hand.bind("")) # the table round a map that is smaller than its window
	ui.big(name_l, 19, Color(1., .90, .64)); name_l.mouse_filter = Control.MOUSE_FILTER_IGNORE; name_l.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT; name_l.clip_text = true; add_child(name_l)
	for k in LEAVES: tabs[k] = _button(LEAVES[k][1], LEAVES[k][0], func(): show_leaf(k); follow = k == home(); _centre())
	eye = _button("Follow", "Keep yourself in the middle", func(): follow = not follow; if follow: show_leaf(home()); _centre())
	thin = _button("Fade", "Let the world show through while you move", func(): thin.set_meta("on", not thin.get_meta("on", true)); _save())
	tabs.size = _button("Small", "Change between the large map and the small one (N)", resize_)
	tabs.x = _button("✕", "Close (M)", hide)
	var o := Ornament.frame(); o.set_anchors_preset(Control.PRESET_FULL_RECT); add_child(o)
	var c := ConfigFile.new(); var v := get_viewport_rect().size; rects.big = Rect2(v.x * .5 - 620., v.y * .5 - 330., 1240., 620.); rects.small = Rect2(v.x - 470., 70., 450., 330.)
	if not Letters.quiet and c.load("user://map.cfg") == OK:
		for k in rects: rects[k] = c.get_value("map", k, rects[k])
		small = c.get_value("map", "small", false); thin.set_meta("on", c.get_value("map", "thin", true))
		for k in L: L[k].z = clampf(float(c.get_value("zoom", k, L[k].z)), .05, L[k].top)
	resized.connect(_lay); _take(); show_leaf(leaf)
func _button(t: String, tip: String, f: Callable) -> Button:
	var b := Button.new(); b.text = t; b.tooltip_text = tip; b.focus_mode = Control.FOCUS_NONE; b.add_theme_font_size_override("font_size", 15); add_child(b); b.pressed.connect(f); return b
func _save() -> void: save_t = 1.
func _write() -> void:
	save_t = -1.; if Letters.quiet: return
	var c := ConfigFile.new(); for k in rects: c.set_value("map", k, rects[k])
	c.set_value("map", "small", small); c.set_value("map", "thin", thin.get_meta("on", true)); for k in L: c.set_value("zoom", k, L[k].z)
	c.save("user://map.cfg")

## t: the sheet, its children in its own measure; at: a true place -> a spot on it; top: how far it can be magnified
func add_leaf(k: String, t: TextureRect, ov: Control, at: Callable, top: float, foot: Label) -> void:
	t.size = t.custom_minimum_size; clip.add_child(t); t.mouse_filter = Control.MOUSE_FILTER_STOP; t.visible = false; t.gui_input.connect(_hand.bind(k)); add_child(foot); foot.visible = false; foot.clip_text = true; foot.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS; foot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ov.size = t.size * 20. # a Control is left out of the picture when its own rectangle is out of the window, whatever it has drawn
	var me := Control.new(); me.mouse_filter = Control.MOUSE_FILTER_IGNORE; t.add_child(me); me.draw.connect(func():
		var P := PackedVector2Array([Vector2(0, -13), Vector2(8.5, 10), Vector2(0, 5.5), Vector2(-8.5, 10)]); var Q := PackedVector2Array(); for p in P: Q.append(p * 1.42 + Vector2(0, .6))
		me.draw_colored_polygon(Q, Color(.98, .93, .78)); me.draw_colored_polygon(P, Color(.74, .07, .04)))
	L[k].merge({t = t, ov = ov, at = at, base = t.size, off = Vector2.ZERO, top = top, foot = foot, me = me})
func leafs(k: String) -> Dictionary: # asked for before the leaf is drawn: what is drawn on it has to know how far it is magnified
	L[k] = {z = 1., s = 1.}; return L[k]
func fit(l: Control, off: Vector2) -> void: l.set_meta("off", off); l.set_meta("spot", l.position + off) # something written on a leaf, which keeps its size while the leaf grows
func home() -> String: # the leaf the hero is on
	var pl: Player = ui.pl; var W: World = ui.world; var p := pl.global_position
	return "map" if not W.land.away(p.x, p.z) else "patch" if Land.sewn(p.x + W.land.org.x, p.z + W.land.org.y) < .2 else "wide"
func toggle(k := "") -> void:
	if visible and (k == "" or k == leaf): hide(); return
	visible = true; follow = k == "" or k == home(); key_was = ""; show_leaf(home() if k == "" else k); _centre()
func resize_() -> void:
	_keep(); small = not small; visible = true; _take(); _centre(); _save()
func _keep() -> void: rects["small" if small else "big"] = Rect2(position, size)
func _take() -> void:
	var r: Rect2 = rects["small" if small else "big"]; var v := get_viewport_rect().size
	size = r.size.clamp(Vector2(260, 200), v); position = r.position.clamp(Vector2(80. - size.x, 0.), v - Vector2(80., TOP)); tabs.size.text = "Large" if small else "Small"; _lay()
func show_leaf(k: String) -> void:
	leaf = k; for q in L: L[q].t.visible = q == k; L[q].foot.visible = q == k
	for q in LEAVES: tabs[q].modulate = Color(1.25, 1.1, .8) if q == k else Color(.8, .8, .8)
	name_l.text = LEAVES[k][0]; _lay()
func _lay() -> void:
	if not tabs.has("x") or L.is_empty(): return
	var x := size.x - EDGE; var wide_ := size.x > 620.; var two := size.x > 400.
	for b: Button in [tabs.x, tabs.size, thin, eye, tabs.wide, tabs.patch, tabs.map]:
		b.visible = b == tabs.x or b == tabs.size or b == eye and size.x > 330. or b == thin and two or wide_; if not b.visible: continue
		var w := b.get_combined_minimum_size().x; x -= w; b.position = Vector2(x, 5.); b.size = Vector2(w, TOP - 8.); x -= 4.
	name_l.position = Vector2(EDGE + 6., 4.); name_l.size = Vector2(maxf(x - EDGE - 10., 0.), TOP - 6.); var foot_h := 26. if size.y > 260. and wide_ else 0.
	clip.position = Vector2(EDGE, TOP); clip.size = Vector2(size.x - 2. * EDGE, size.y - TOP - EDGE - foot_h); var q: Dictionary = L[leaf]; q.foot.visible = foot_h > 0.; q.foot.position = Vector2(EDGE, size.y - EDGE - foot_h + 2.); q.foot.size = Vector2(size.x - 2. * EDGE, foot_h)
	_zoom(q.z, clip.size * .5)
func _zoom(z: float, about: Vector2) -> void: # about stays under the hand
	var q: Dictionary = L[leaf]; var was: float = q.z; var least := minf(clip.size.x / q.base.x, clip.size.y / q.base.y); z = clampf(z, least, maxf(q.top, least)); q.off = about - (about - q.off) * (z / was); q.z = z; var s := clampf(pow(z, .34), .62, 1.9)
	q.t.scale = Vector2.ONE * z; var key := "%s %.4f" % [leaf, z]
	if key != key_was:
		key_was = key; q.s = s; q.ov.scale = Vector2.ONE * s / z; q.ov.queue_redraw(); q.me.scale = Vector2.ONE * maxf(s, .8) / z
		for l in q.t.get_children(): if l.has_meta("spot"): _write_on(l, s / z)
	_hold()
func _write_on(l: Control, k: float) -> void: l.scale = Vector2.ONE * k; l.position = l.get_meta("spot") - l.get_meta("off") * k
func _hold() -> void: # no further than its own edge; in the middle where it is the smaller
	var q: Dictionary = L[leaf]; var b: Vector2 = q.base * q.z
	for i in 2: q.off[i] = (clip.size[i] - b[i]) * .5 if b[i] <= clip.size[i] else clampf(q.off[i], clip.size[i] - b[i], 0.)
	q.t.position = q.off
func _hero() -> Vector2: var p: Vector3 = ui.pl.global_position; var o: Vector2 = ui.world.land.org; return L[leaf].at.call(p.x + o.x, p.z + o.y)
func _centre() -> void:
	var q: Dictionary = L[leaf]; if not follow or leaf != home(): _hold(); return
	q.off = clip.size * .5 - _hero() * q.z; _hold()
func travelled(e: InputEvent) -> bool: return e is InputEventMouseButton and e.double_click and e.button_index == MOUSE_BUTTON_LEFT
func near(k: String) -> float: return L[k].s / L[k].z # how far from a mark still counts as on it, against an unmagnified sheet

func _hand(e: InputEvent, k: String) -> void: # on the sheet
	if e is InputEventMouseButton:
		if e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			var at_: Vector2 = clip.get_local_mouse_position() if not follow or leaf != home() else clip.size * .5; _zoom(L[leaf].z * (1.22 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 1. / 1.22), at_); _centre(); _save(); clip.accept_event()
		elif e.button_index == MOUSE_BUTTON_LEFT: panning = e.pressed; gone = 0.
	elif e is InputEventMouseMotion and panning:
		var d: Vector2 = e.relative * (L[k].z if k != "" else 1.); gone += d.length() # a sheet hears of the hand in its own measure
		if gone > 5.: follow = false; L[leaf].off += d; _hold()
func _edge(p: Vector2) -> Vector2i: return Vector2i(-1 if p.x < EDGE else 1 if p.x > size.x - EDGE - (8. if p.y > size.y - 20. else 0.) else 0, -1 if p.y < 5. else 1 if p.y > size.y - EDGE - (8. if p.x > size.x - 20. else 0.) else 0)
func _gui_input(e: InputEvent) -> void: # on its frame: the edges size it, the bar at the top moves it
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		if e.pressed:
			grip = _edge(e.position); moving = grip == Vector2i.ZERO and e.position.y < TOP
			if e.double_click and moving: moving = false; resize_()
		else:
			_keep(); _save(); grip = Vector2i.ZERO; moving = false
	elif e is InputEventMouseMotion:
		var v := get_viewport_rect().size
		if moving: position = (position + e.relative).clamp(Vector2(80. - size.x, 0.), v - Vector2(80., TOP))
		elif grip != Vector2i.ZERO:
			var r := Rect2(position, size)
			for i in 2:
				if grip[i] < 0: var far := r.end[i]; r.position[i] = clampf(e.global_position[i], 0., far - [260., 200.][i]); r.size[i] = far - r.position[i]
				elif grip[i] > 0: r.size[i] = clampf(e.global_position[i] - r.position[i], [260., 200.][i], v[i] - r.position[i])
			position = r.position; size = r.size; _centre()
		else: var g := _edge(e.position); mouse_default_cursor_shape = Control.CURSOR_FDIAGSIZE if g.x * g.y > 0 else Control.CURSOR_BDIAGSIZE if g.x * g.y < 0 else Control.CURSOR_HSIZE if g.x else Control.CURSOR_VSIZE if g.y else Control.CURSOR_MOVE if e.position.y < TOP else Control.CURSOR_ARROW
func _draw() -> void: for i in 3: draw_line(size - Vector2(4. + i * 4.5, 3.), size - Vector2(3., 4. + i * 4.5), Color(.86, .72, .46, .7), 1.2, true)
func update(d: float) -> void:
	if save_t > 0.: save_t -= d; if save_t <= 0.: _write()
	if not visible: return
	if (panning or moving or grip != Vector2i.ZERO) and not Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT): _keep(); _save(); panning = false; moving = false; grip = Vector2i.ZERO # let go of somewhere else
	var h := home(); if follow and leaf != h: show_leaf(h)
	var q: Dictionary = L[leaf]; q.me.visible = leaf == h or leaf == "wide"; q.me.position = _hero(); q.me.rotation = -ui.pl.yaw; if follow and not panning: _centre()
	eye.modulate = Color(1.25, 1.1, .8) if follow else Color(.8, .8, .8); thin.modulate = Color(1.25, 1.1, .8) if thin.get_meta("on", true) else Color(.8, .8, .8)
	var clear: bool = thin.get_meta("on", true) and ui.pl.velocity.length() > 2. and not Rect2(Vector2.ZERO, size).has_point(get_local_mouse_position()); modulate.a = lerpf(modulate.a, .58 if clear else 1., 1. - exp(-d * 5.))
func _grip_test(g: Vector2i, to: Vector2) -> void: # the checks' own hand
	grip = g; var e := InputEventMouseMotion.new(); e.global_position = to; _gui_input(e); grip = Vector2i.ZERO
