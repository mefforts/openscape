class_name Book extends Node3D
## The lamplight book: what there is to do, in one place (key J), and what the world shows for it: a pillar of light over every lamp that has been lit, seen from the next country and the one after.
const HINTS := 3
const LORDS := [[6, "The Tyrant of the Vilemarch", "keeps the lamp at the foot of the Unmade Throne"], [11, "The Lord of the Everkiln", "keeps the lamp before his own hall"],
	[12, "The Winter That Walked", "keeps a lamp in Frostmarch, and carries a lit house to it"], [13, "The Buried Noon", "keeps a lamp in Suncradle, though she needs none"], [14, "Grandmother Root", "keeps a lamp in Wraithwood, under the trees she planted"], [15, "The Bell Nobody Rang", "keeps a lamp on the Windmother Plateau"]] # which of Fray.OLD
var main
var pil: MultiMeshInstance3D
var mat := ShaderMaterial.new()
var box: VBoxContainer
var made := Vector3(-1, 0, 0) # for how many lamps and which middle of the world the pillars stand
var show_ := [] # only these, for pictures
static var over := false # the long evening has ended
var t := 0.

func setup(m) -> void:
	main = m; var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; var q := QuadMesh.new(); q.size = Vector2(2, 1); q.center_offset = Vector3(0, .5, 0); mm.mesh = q
	mat.shader = load("res://shaders/pillar.gdshader"); pil = MultiMeshInstance3D.new(); pil.multimesh = mm; pil.material_override = mat; pil.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; pil.custom_aabb = AABB(Vector3(-1e5, -1e3, -1e5), Vector3(2e5, 1e4, 2e5)); add_child(pil)
	box = VBoxContainer.new(); box.add_theme_constant_override("separation", 5); var sc := ScrollContainer.new(); sc.custom_minimum_size = Vector2(880, 690); sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; box.size_flags_horizontal = Control.SIZE_EXPAND_FILL; sc.add_child(box); main.ui.panel("book_", "The Lamplight Book" if Play.game else "Places Found", 900).add_child(sc); var c := ConfigFile.new(); if not Letters.quiet and c.load("user://book.cfg") == OK: over = c.get_value("b", "over", false); FirstLamp.risen = over and not c.get_value("b", "due", false); due = c.get_value("b", "due", false)
func update(d: float) -> void:
	var o: Vector2 = main.world.land.org if main.world.land else Vector2.ZERO; var n: int = Fray.lit.size() + show_.size(); var want := Vector3(n, o.x, o.y); pil.visible = main.env.beyond.is_empty()
	if want != made or over != (pil.get_meta("over", false) as bool): made = want; pil.set_meta("over", over); _stand(o)
	mat.set_shader_parameter("night", main.world.night)
	t -= d
	if t < 0.:
		t = 3.; _watch()
func _watch() -> void:
	if due and not main.tour.on and _near(): _rise()
	elif Play.game and not over and not Letters.quiet and main.ui.root.visible and _all(): _end()
func _stand(o: Vector2) -> void:
	var L: Array = show_ if show_.size() else Fray.lit.values().filter(func(q): return q is Array); var mm := pil.multimesh; mm.instance_count = L.size()
	for i in L.size(): mm.set_instance_transform(i, Transform3D(Basis(), Vector3(L[i][0] - o.x, L[i][2] + 6., L[i][1] - o.y))); mm.set_instance_custom_data(i, Color(fposmod(float(L[i][0]) * .0137, 1.), 1.9 if over else 1., 0, 0))

func _all() -> bool: return main.mending.whole and Wear.deeps.size() >= Deep.PLACES.size() and LORDS.all(func(q): return Fray.lit.has(Fray.old(q[0]))) and Keeper.freed and Fray.lit.size() >= 25
var due := false # the sea between the islands is waiting for somebody to come and look
func _save() -> void:
	if Letters.quiet: return
	var c := ConfigFile.new(); c.set_value("b", "over", over); c.set_value("b", "due", due); c.save("user://book.cfg")
func _near() -> bool: # on foot or on the wing, somewhere the sea between can be seen from
	var o: Vector2 = main.world.land.org; var p: Vector3 = main.pl.global_position; return o == Vector2.ZERO and Vector2(p.x, p.z).distance_to(FirstLamp.AT) < 2600. and main.env.beyond.is_empty() and main.fray.calm > 6. and not main.pl.busy and main.deep.at < 0
func _rise() -> void:
	due = false; FirstLamp.risen = true; _save(); await main.tour.play(PackedStringArray(["z_stir", "z_rise", "z_open", "z_far", "z_home"]), false); main.lamp.stand(); main.env.hour = 6.8 # the long evening is over
func _end() -> void: # everything that was asked has been done
	over = true; due = true; _save()
	Fx.sound(main, "relit", 2., .7); main.env.auto_weather = false; main.env.weather = "Clear"; main.ui.announce("Every Lamp Can See Another", "and something has moved, in the sea between the islands. Go and stand on the long bridge", 66); main.ui.look_t = 14.; Skills.gain("blade", 3000.); Trade.coin += 2000
	var p: Vector3 = main.pl.global_position; for i in 6: get_tree().create_timer(i * .5).timeout.connect(func(): Fx.ring(main, p + Vector3.UP * (.4 + i * 2.), Color(3., 2., .9, .9), 14. + i * 12., 2.))

# ---- the book itself
func _deep_at(k: int) -> String: # the nearest way down to it
	var o: Vector2 = main.world.land.org; var me := Vector2(main.pl.global_position.x + o.x, main.pl.global_position.z + o.y); var bd := INF; var out := "somewhere"
	for q in Finds.all:
		if q[0] != "deep" or int(q[1]) != k: continue
		var l := Vector2(q[2], q[3]).distance_to(me); if l < bd: bd = l; var z: int = main.world.land.zone_at(q[2] - o.x, q[3] - o.y); var v := Vector2(q[2], q[3]) - me; out = "a stair in %s, %d km to the %s" % [main.world.land.zones[z].name if z >= 0 else "the wild", roundi(l / 1000.), ["east", "south-east", "south", "south-west", "west", "north-west", "north", "north-east"][posmod(roundi(v.angle() / (TAU / 8.)), 8)]]
	return out
func _line(name_: String, say: String, done: bool, now := false) -> void:
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 12); box.add_child(h)
	var d := Label.new(); main.ui.lab(d, 18, Color(1., .80, .40) if done else Color(.52, .47, .40)); d.text = "◆" if done else "◇"; d.custom_minimum_size.x = 22; h.add_child(d)
	var a := Label.new(); main.ui.lab(a, 18, Color(1., .90, .68) if done or now else Color(.84, .79, .69), HORIZONTAL_ALIGNMENT_LEFT); a.text = name_; a.custom_minimum_size.x = 290; h.add_child(a)
	var b := Label.new(); main.ui.lab(b, 16, Color(.70, .66, .58), HORIZONTAL_ALIGNMENT_LEFT); b.text = say; b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; b.size_flags_horizontal = Control.SIZE_EXPAND_FILL; b.custom_minimum_size.x = 480; h.add_child(b)
func fill() -> void:
	for c in box.get_children(): c.queue_free()
	if not Play.game: _places(); return
	var M: Mending = main.mending; var n: int = Fray.lit.size()
	main.ui.head(box, "The ring")
	if M.whole: _line("The ring is whole", "five notes, and one blow", true)
	else:
		for i in 5: _line(Mending.NOTES[i][0], Mending.NOTES[i][1] if M.woken[i] else "it hums " + String(Mending.NOTES[i][2]).split(".")[0], M.woken[i])
		_line("The Last Blow", "in the anvil beyond the bridge, when all five are awake", false, M.count() == 5)
	main.ui.head(box, "The lamps")
	_line("%d lit" % n, "strike down whatever stands round a dead lamp and it will burn again; what you light can be seen from the next country" if n < 5 else "%d more and nobody could call it dark" % (25 - n) if n < 25 else "nobody could call it dark", n >= 25, n > 0)
	for q in LORDS: _line(q[1], "the lamp burns" if Fray.lit.has(Fray.old(q[0])) else q[2], Fray.lit.has(Fray.old(q[0])))
	var ck: Array = Champs.ALL.keys().filter(Champs.made); if ck.size(): # the three nearest who still stand, and how many are at rest
		var here := Vector2(main.pl.global_position.x + main.world.land.org.x, main.pl.global_position.z + main.world.land.org.y); var cl := []; for v: Array in Vistas.load_(): if v.size() > 7 and Champs.made(Vistas.KEY[int(v[0])]) and not Champs.beaten(Vistas.KEY[int(v[0])]): cl.append([Vector2(v[6], v[7]).distance_to(here), int(v[0])])
		main.ui.head(box, "Who stands alone"); cl.sort(); var cn := Champs.count(); _line("%d of %d are at rest" % [cn, ck.size()], "most countries have somebody waiting at the foot of a great shape, for anybody worth the trouble", cl.is_empty(), cn > 0)
		for q in cl.slice(0, 3): _line(Champs.ALL[Vistas.KEY[q[1]]][0], "by %s in %s, %d km from here" % [Vistas.OF[Vistas.KEY[q[1]]][0], main.world.land.zones[q[1]].name, int(q[0] / 1000.)], false)
	main.ui.head(box, "In the countries"); var en := Errand.done(); var on_: Array = Errand.got.keys().filter(func(i): return Errand.got[i][0] != Errand.END); var last_: Array = Errand.got.keys().filter(func(i): return Errand.got[i][0] == Errand.END).slice(-3)
	_line("Errands", "somebody stands at the foot of every country's great landmark, and would like a small thing seen to" if en == 0 else "%d of %d, and lanterns let go for every one" % [en, Errand.ALL.size()], en == Errand.ALL.size(), en > 0)
	for i: int in on_.slice(0, 5): _line(Finds.MARK[i][0], main.errand.asks(i), false, true)
	for i: int in last_: _line(Errand.ALL[i].keep, Errand.ALL[i].about, true)
	var gp := Quarters.on_map(); if gp.size():
		main.ui.head(box, "Places people speak of"); for q in gp: _line(q[0], q[1] if q[6] else "drawn on the map as a little keep. You have not been", q[6])
		if Hold.S.been: var kn := int(Hold.S.gate) + int(Hold.S.lift) + int(Hold.S.gaunt) + int(Hold.S.castellan) + int(Hold.S.fire); _line("The watch at the Stillwatch", ["they still keep it", "one way in is open from the inside", "two ways are open", "the great doors stand open", "its master has stood down. The crown is dark", "it is over, and anybody for thirty kilometres can see that"][kn], kn == 5, true)
	main.ui.head(box, "What is cut in the stones"); var hint_ := Greats.told.is_empty()
	for r in 4:
		var L_ := range(Greats.at.size()).filter(func(i): return int(Greats.at[i][1]) == r and Greats.told.has(i)); if L_.is_empty() or hint_: continue
		var ends: Array = L_.filter(func(i): return not Greats.told.has(Greats.next[i])); _line(Greats.ROUND[r][1], "all eight, and it closes where you began" if L_.size() == 8 else "%d of 8.  %s" % [L_.size(), main.greats.clue(ends[-1])], L_.size() == 8, true)
	if hint_: _line("Four rounds of eight", "every country has one ruin that can be seen for half a day before you reach it. Go round the back", false)
	if Vistas.stood.size() + Vistas.read_.size(): _line("The shape of the land", "every country has one that grows nowhere else. You have looked out from %d of the thirty-two, and read what was left at %d" % [Vistas.stood.keys().filter(func(k): return Vistas.KEY.find(k) < 32).size(), Vistas.read_.keys().filter(func(k): return Vistas.KEY.find(k) < 32).size()], Vistas.stood.size() == 32)
	if Tales.seen.size(): _line("By the roadside", "you have looked closely at %d of the sixteen places where something happened" % Tales.seen.size(), Tales.seen.size() == 16)
	main.ui.head(box, "Under the ground")
	for i in Deep.PLACES.size(): var P: Dictionary = Deep.PLACES[i]; var done := Wear.deeps.has(P.id); _line(P.name, P.line if done else _deep_at(i), done)
	main.ui.head(box, "On the road, after dark")
	_line("The Last Lamplighter", "he knows now" if Keeper.freed else "fifteen metres tall, still on his rounds. Somebody ought to tell him it is over; he will not take it well", Keeper.freed)
	main.ui.head(box, "And besides"); var tot := Finds.all.size()
	_line("Places found", "%d of %d" % [Finds.seen.size(), tot], Finds.seen.size() >= tot); _line("Letters carried", str(Letters.done), Letters.done > 0); _line("Things to wear", "%d of %d   (O)" % [Wear.own.size(), Wear.ALL.size()], Wear.own.size() == Wear.ALL.size()); _line("Companions", "%d of %d   (O)" % [Pets.own.size(), Pets.ALL.size()], Pets.own.size() == Pets.ALL.size()); _line("All your skills together", "%d   (K)" % Skills.total(), false)
	if over: _line("The sea between the islands", "Something has moved there. The long bridge would be the place to stand" if due else "The First Lamp is lit, and can be seen from everywhere", not due, due)
func _bear(x: float, z: float) -> String: # how far off, and which way
	var o: Vector2 = main.world.land.org; var v := Vector2(x - main.pl.global_position.x - o.x, z - main.pl.global_position.z - o.y)
	return "%s to the %s" % ["%d m" % (roundi(v.length() / 10.) * 10) if v.length() < 950. else "%.1f km" % (v.length() * .001) if v.length() < 9950. else "%d km" % roundi(v.length() * .001), ["east", "south-east", "south", "south-west", "west", "north-west", "north", "north-east"][posmod(roundi(v.angle() / (TAU / 8.)), 8)]]
func _places() -> void: # while there is no game: only where you have been, and what is near that you have not seen
	var ui = main.ui; var o: Vector2 = main.world.land.org; var me := Vector2(main.pl.global_position.x + o.x, main.pl.global_position.z + o.y)
	ui.head(box, "Near you, and not seen yet"); var L := []
	for i: int in Finds.near(me.x, me.y, 60000.): if not Finds.seen.has(i) and Finds.all[i][0] != "harbour": L.append([Vector2(Finds.all[i][2], Finds.all[i][3]).distance_to(me), Finds.hint(i), Finds.all[i][2], Finds.all[i][3]])
	for q in ui.LAND: if not ui.found.has(q[0]): L.append([Vector2(q[2], q[3]).distance_to(me), q[1], q[2], q[3]])
	L.sort_custom(func(a, b): return a[0] < b[0]); for q in L.slice(0, 5): _line(_bear(q[2], q[3]), q[1], false)
	ui.head(box, "Where you have been"); var all_ := range(Finds.all.size()).filter(func(i): return Finds.all[i][0] != "harbour")
	_line("The islands", "%d of %d places" % [ui.found.size(), ui.LAND.size()], ui.found.size() == ui.LAND.size(), ui.found.size() > 0)
	_line("The wide world", "%d of %d wonders, in %d countries" % [all_.filter(func(i): return Finds.seen.has(i)).size(), all_.size(), main.world.land.zones.size()], false, Finds.seen.size() > 0)
	var vs := Vistas.stood.keys().filter(func(k): return Vistas.KEY.find(k) < 32).size(); _line("The shapes of the land", "you have looked out from the top of %d of 32. Every country has one that grows nowhere else" % vs, vs == 32, vs > 0)
	_line("Words cut in stone", "read in %d of the %d great ruins. Go round the back" % [Greats.told.size(), Greats.at.size()], Greats.told.size() == Greats.at.size(), Greats.told.size() > 0)
	_line("By the roadside", "%d of the 16 places where something happened" % Tales.seen.size(), Tales.seen.size() == 16, Tales.seen.size() > 0)
	_line("Corners of the Patchwork", "%d of %d. There is one in every square, and nobody will admit to having put it there" % [Corners.seen.size(), Corners.load_().size()], Corners.seen.size() == Corners.load_().size(), Corners.seen.size() > 0)
	_line("Doors with no house", "%d of %d gone through, and something brought home" % [Letters.gifts.size(), Elsewhere.PLACES.size()], Letters.gifts.size() == Elsewhere.PLACES.size(), Letters.gifts.size() > 0)
	ui.head(box, "The great interiors, and under the ground")
	for q in Quarters.on_map(): _line(q[0], "%s.  %s" % [q[1], _bear(q[2], q[3])], q[6])
	for i in Deep.PLACES.size(): var P: Dictionary = Deep.PLACES[i]; var d_ := Wear.deeps.has(P.id); _line(P.name, P.line if d_ else _deep_at(i), d_)
	ui.head(box, "Wonders seen"); var S := Finds.seen.keys().filter(func(i): return i < Finds.all.size() and Finds.all[i][0] != "harbour"); S.reverse()
	for i: int in S.slice(0, 40): _line(Finds.title(i), Finds.lore(i), true)
	if S.is_empty(): _line("None yet", "press M, and go somewhere", false)
