class_name Trade extends Node
## What wood, stone and fish are good for. Smiths temper your tools, cooks make you a meal that does something, merchants pay in coin and sell dyes, and maps to wonders you have not seen.
## Speak to one of them anywhere. Kept in user://trade.cfg with everything you have gathered.
const ROLE := {smith = "smith", stoker = "smith", founder = "smith", maid = "cook", goodwife = "cook", teakeeper = "cook", netwife = "cook", sporeling = "cook", merchant = "merchant", caravaneer = "merchant", ferryman = "merchant", trapper = "merchant", weaver = "merchant"}
const ORE := ["Sunvein Ore", "Azure Geode", "Ember Geode", "Riftglass", "Kiln Heartstone"]
const FISH := {"Brook Trout": 2, "Lantern Koi": 3, "Canal Glowfin": 4, "Blind Vilefin": 5, "Ice Char": 4, "Lantern Eel": 5, "Hum-minnow": 5, "Fen Gulper": 5, "Pale Gulper": 5, "Petal Koi": 4, "Jade Koi": 5, "Cinderfin": 6, "Sunny Wrasse": 4}
const COMMON := ["Oak", "Old Oak", "Field Oak", "Birch", "Pine", "Tall Pine", "Young Pine", "Old Pine", "Deadwood"]
const TEMPER := ["Plain", "Keen", "Blue-edged", "Rune-cut", "Singing", "Star-quenched"]
const TOOL := {axe = ["Axe", "wood", "ore"], pick = ["Pick", "ore", "wood"], rod = ["Rod", "wood", "fish"]}
## what it is called, what goes in, what it does, and by how much
const MEALS := {
	speed = ["Smoked Trout on a Stick", ["Brook Trout", "Ice Char"], 2, "you run a fifth faster", .20],
	jump = ["Koi Dumplings", ["Lantern Koi", "Petal Koi", "Jade Koi", "Sunny Wrasse"], 2, "you jump a fifth higher", .10],
	ride = ["Cinderfin Skewers", ["Cinderfin", "Blind Vilefin"], 2, "whoever carries you runs a quarter faster", .25],
	work = ["Eel Pie", ["Lantern Eel", "Fen Gulper", "Pale Gulper", "Canal Glowfin", "Hum-minnow"], 2, "you gather a third faster", .33],
	learn = ["Fisherman's Stew", [], 5, "everything teaches you half as much again", .5]}
const LASTS := 600.
const DYES := {"Harbour Teal": "", "Marigold": "f0a020", "Poppy": "c8302c", "Heather": "8a5ac0", "Moss": "4c8038", "Midnight": "24305c", "Rosewater": "e88ca4", "Bone": "d8ccb0", "Soot": "34302e", "Kingfisher": "1878d0", "Verdigris": "30a084", "Emberglow": "e85a20"}
static var bag := {}
static var temper := {axe = 0, pick = 0, rod = 0}
static var coin := 0
static var dye := "Harbour Teal"
static var own := {"Harbour Teal": true}
static var purse := 0
static var maps := {} # wonders marked on the chart, not seen yet
static var meal := ""
static var left := 0.
var main
var box: VBoxContainer
var role := ""
var line := ""
var who := ""
var t := 0.
var plain := [] # the hero's cloth as it was made

static func fed(k: String) -> float: return 1. + (MEALS[k][4] if meal == k and left > 0. else 0.)
static func edge(k: String) -> float: return (1. + .16 * temper[k]) * (fed("work"))
static func sort(n: String) -> String: return "ore" if n in ORE else "fish" if FISH.has(n) else "keep" if n in Letters.KEEP.values() else "wood"
static func have(g: String) -> int:
	var s := 0; for n in bag: s += bag[n] if sort(n) == g else 0
	return s
static func kinds(g: String) -> int:
	var s := 0; for n in bag: s += 1 if sort(n) == g and bag[n] > 0 else 0
	return s
static func price(n: String) -> int:
	match sort(n):
		"ore": return 6
		"fish": return FISH[n]
		"keep": return 12
	return 2 if n in COMMON else 5
static func cost(k: String) -> Array: # what the next edge takes: [how much of its own stuff, of how many kinds, how much of the other]
	var l: int = temper[k] + 1; return [3 + 3 * l, mini(l, 4), 1 + 2 * l]
static func can(k: String) -> bool: var c := cost(k); return temper[k] < 5 and have(TOOL[k][1]) >= c[0] and kinds(TOOL[k][1]) >= c[1] and have(TOOL[k][2]) >= c[2]
static func pay(g: String, n: int) -> void: # from whatever there is most of
	for i in n:
		var best := ""; for q in bag: if sort(q) == g and bag[q] > 0 and (best == "" or bag[q] > bag[best]): best = q
		if best == "": return
		bag[best] -= 1; if bag[best] <= 0: bag.erase(best)
static func fits(m: String) -> Array: # the fish that would do
	return bag.keys().filter(func(n): return FISH.has(n) and (MEALS[m][1].is_empty() or n in MEALS[m][1]))
static func enough(m: String) -> bool:
	var s := 0; for n in fits(m): s += bag[n]
	return s >= MEALS[m][2]

func setup(m) -> void:
	main = m; box = VBoxContainer.new(); box.add_theme_constant_override("separation", 9); var v: VBoxContainer = main.ui.panel("trade", "Trade", 660); v.add_child(box); var c := ConfigFile.new()
	if not Letters.quiet and c.load("user://trade.cfg") == OK:
		bag = c.get_value("t", "bag", {}); temper = c.get_value("t", "temper", temper); coin = c.get_value("t", "coin", 0); dye = c.get_value("t", "dye", dye); own = c.get_value("t", "own", own); maps = c.get_value("t", "maps", {}); meal = c.get_value("t", "meal", ""); left = c.get_value("t", "left", 0.)
	purse = coin; if not Play.game: coin = 99999; meal = "" # nothing costs anything while there is no game
	main.ga.bag = bag; wear()
func save_() -> void:
	if Letters.quiet: return
	var c := ConfigFile.new(); for q in [["bag", bag], ["temper", temper], ["coin", coin if Play.game else purse], ["dye", dye], ["own", own], ["maps", maps], ["meal", meal], ["left", left]]: c.set_value("t", q[0], q[1])
	c.save("user://trade.cfg")
func update(d: float) -> void:
	t += d
	if left > 0.:
		left -= d; if left <= 0.: main.ui.say("The %s has worn off" % MEALS[meal][0].to_lower()); meal = ""
	if t > 15.: t = 0.; save_()

func open(fg: String, l: Array) -> void: # somebody who deals, and what they said first
	role = ROLE[fg]; who = l[0]; line = l[1]; fill(); if not main.ui.panels.trade.visible: main.ui.open("trade")
func _say(s: String, dim := false) -> Label: var l: Label = main.ui.lab(Label.new(), 16, Color(.78, .74, .66) if dim else Color(.93, .88, .78), HORIZONTAL_ALIGNMENT_LEFT); l.text = s; l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.custom_minimum_size.x = 610; box.add_child(l); return l
func _row(name_: String, what: String, ask: String, on: bool, f: Callable, colour := Color.TRANSPARENT) -> void:
	var b := Button.new(); b.focus_mode = Control.FOCUS_NONE; b.disabled = not on; b.custom_minimum_size = Vector2(610, 50); b.pressed.connect(f); box.add_child(b); var ui = main.ui; b.modulate.a = 1. if on else .62
	var x := 14.; if colour.a > 0.: var c := ColorRect.new(); c.color = colour; c.position = Vector2(14, 13); c.size = Vector2(24, 24); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(c); x = 50.
	for q in [[name_, 17, Color(.97, .90, .72), Vector2(x, 4), HORIZONTAL_ALIGNMENT_LEFT], [what, 14, Color(.80, .76, .67), Vector2(x, 26), HORIZONTAL_ALIGNMENT_LEFT], [ask, 15, Color(1., .86, .56) if on else Color(.75, .68, .58), Vector2(0, 14), HORIZONTAL_ALIGNMENT_RIGHT]]:
		var l: Label = ui.lab(Label.new(), q[1], q[2], q[4]); l.text = q[0]; l.position = q[3]; l.mouse_filter = Control.MOUSE_FILTER_IGNORE; if q[4] == HORIZONTAL_ALIGNMENT_RIGHT: l.size = Vector2(596, 22)
		b.add_child(l)
func fill() -> void:
	for c in box.get_children(): c.queue_free()
	(main.ui.panels.trade.get_child(0).get_child(0) as Label).text = {"smith": "The Smith", "cook": "The Kitchen", "merchant": "The Merchant"}[role] if who == "" else who; _say("\"%s\"" % line)
	match role:
		"smith":
			_say("%d logs of %d kinds.  %d stones of %d kinds.  %d fish." % [have("wood"), kinds("wood"), have("ore"), kinds("ore"), have("fish")], true)
			for k in TOOL:
				var l: int = temper[k]; if l >= 5: _row("%s %s" % [TEMPER[5], TOOL[k][0]], "There is nothing more a hammer can do for it", "", false, func(): pass); continue
				var c := cost(k); var of: Dictionary = {wood = "logs", ore = "stones", fish = "fish"}; _row("%s %s  to  %s" % [TEMPER[l], TOOL[k][0], TEMPER[l + 1]], "works %d%% faster than it did new" % roundi(16. * (l + 1)), "%d %s%s,  %d %s" % [c[0], of[TOOL[k][1]], " of %d kinds" % c[1] if c[1] > 1 else "", c[2], of[TOOL[k][2]]], can(k), func(): temper_(k))
		"cook":
			_say("In your satchel: " + (", ".join(bag.keys().filter(func(n): return FISH.has(n)).map(func(n): return "%d %s" % [bag[n], n])) if have("fish") else "no fish. There are fish wherever there is water, and a rod on key 3") + ".", true)
			for m in MEALS: _row(MEALS[m][0], "For ten minutes %s" % MEALS[m][3], "%d %s" % [MEALS[m][2], " or ".join((MEALS[m][1] as Array).slice(0, 2)) if MEALS[m][1].size() else "of any fish"], enough(m), func(): cook(m))
		"merchant":
			var worth := 0; for n in bag: if sort(n) != "keep": worth += price(n) * bag[n]
			_say("You have %d coin%s." % [coin, "" if coin == 1 else "s"], true); _row("Sell what you have gathered", "%d logs, %d stones, %d fish" % [have("wood"), have("ore"), have("fish")], "%d coins" % worth, worth > 0, func(): sell())
			_row("A map with a ring drawn on it", "Marks the nearest wonder you have not seen on the wide chart", "40 coins", coin >= 40, func(): chart())
			for id in Wear.ALL: if Wear.ALL[id][2][0] == "coins" and Wear.has(id) and not Wear.own.has(id): _row(Wear.ALL[id][0], Wear.ALL[id][1], "%d coins" % Wear.ALL[id][2][1], coin >= int(Wear.ALL[id][2][1]), func(): hat(id))
			var some := DYES.keys(); var g := GridContainer.new(); g.columns = 4; g.add_theme_constant_override("h_separation", 8); _say("Cloth dyed while you wait: 60 coins, and yours to change back to for nothing.", true); box.add_child(g)
			for n in some:
				var b := Button.new(); b.focus_mode = Control.FOCUS_NONE; b.custom_minimum_size = Vector2(146, 34); b.text = "    " + n; b.alignment = HORIZONTAL_ALIGNMENT_LEFT; b.add_theme_font_size_override("font_size", 14); b.toggle_mode = true; b.button_pressed = dye == n; b.disabled = not own.has(n) and coin < 60; b.modulate.a = 1. if own.has(n) else .8; g.add_child(b)
				var c := ColorRect.new(); c.color = Color(DYES[n]) if DYES[n] != "" else Color("2a7c8c"); c.position = Vector2(5, 9); c.size = Vector2(13, 16); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(c); b.pressed.connect(func(): dip(n))
func _done(sound: String, pitch := 1.) -> void: Fx.sound(main, sound, -5., pitch); save_(); fill()
func temper_(k: String) -> void:
	if not can(k): return
	var c := cost(k); pay(TOOL[k][1], c[0]); pay(TOOL[k][2], c[2]); temper[k] += 1; line = ["Hold it to the light. There.", "Listen to it. That's a different note.", "Mind your thumbs with that.", "I haven't made one that good since I was married.", "That's the best thing in this room, and I've got a kettle I'm proud of."][temper[k] - 1]; _done("mine", 1.5)
	Fx.burst(main, main.pl.global_position + Vector3.UP * 1.2, {n = 60, col = Color(3.4, 1.9, .6), size = .07, speed = 5., spread = 80., life = .8, glow = true})
func cook(m: String) -> void:
	if not enough(m): return
	var n: int = MEALS[m][2]
	for f in fits(m):
		var u := mini(n, bag[f]); bag[f] -= u; n -= u; if bag[f] <= 0: bag.erase(f)
	meal = m; left = LASTS; line = ["Eat it while it's hot. It's the law here.", "There. Don't tell them I was generous.", "My mother's way. Too much pepper. That's the way.", "Sit. No? Standing, then. Everyone's always standing."].pick_random(); _done("pick", .8)
func sell() -> void:
	for n in bag.keys():
		if sort(n) != "keep": coin += price(n) * int(bag[n]); bag.erase(n)
	line = ["Pleasure. Genuinely. I don't say that to everyone. I do, but I mean it.", "I'll have that sold by supper.", "You've splinters in your hands. Honest splinters."].pick_random(); _done("pick", 1.3)
func chart() -> void:
	var o: Vector2 = main.world.land.org; var p: Vector3 = main.pl.global_position; var best := -1; var bd := INF
	for i in Finds.all.size(): if not Finds.seen.has(i) and not maps.has(i) and Finds.all[i][0] != "harbour": var d := Vector2(Finds.all[i][2] - p.x - o.x, Finds.all[i][3] - p.z - o.y).length(); if d < bd: bd = d; best = i
	if best < 0 or coin < 40: return
	coin -= 40; maps[best] = true; line = "There. %s. %s of here, %d kilometres. I've never been. I only sell the paper." % [Finds.title(best), Talk.bearing(Vector3(p.x + o.x, 0, p.z + o.y), Vector2(Finds.all[best][2], Finds.all[best][3])), roundi(bd * .001)]; if main.ui.chart_o: main.ui.chart_o.queue_redraw()
	_done("page")
func hat(id: String) -> void:
	var c := int(Wear.ALL[id][2][1]); if coin < c or Wear.own.has(id): return
	coin -= c; line = "It suits you. No, I'm not laughing. This is how I look."; main.wear.give(id); _done("pick", 1.2)
func dip(n: String) -> void:
	if not own.has(n):
		if coin < 60: return
		coin -= 60; own[n] = true; line = "That's your colour, that is. I've been saying so since you walked in."
	dye = n; wear(); _done("whoosh", 1.4)

func wear() -> void: # the blue of the hero's cloth, turned into the colour chosen; done once, in the mesh itself
	var all: Array = main.pl.hero.sk.find_children("*", "MeshInstance3D", true, false); if plain.is_empty(): for mi in all: plain.append([mi, mi.mesh])
	for q in plain:
		if not is_instance_valid(q[0]): continue
		if DYES[dye] == "": q[0].mesh = q[1]; continue
		var old: Mesh = q[1]; var m := ArrayMesh.new(); var to := Color(DYES[dye]).srgb_to_linear(); var lum := maxf(to.get_luminance(), .02); var hit := false
		for i in old.get_surface_count():
			var a := old.surface_get_arrays(i); var col: PackedColorArray = a[Mesh.ARRAY_COLOR] if a[Mesh.ARRAY_COLOR] != null else PackedColorArray()
			for k in col.size():
				var c := col[k]; if c.s > .28 and c.h > .43 and c.h < .66: var f := c.get_luminance() / .16; col[k] = Color(minf(to.r * f, 1.), minf(to.g * f, 1.), minf(to.b * f, 1.), c.a); hit = true
			a[Mesh.ARRAY_COLOR] = col; m.add_surface_from_arrays(old.surface_get_primitive_type(i), a, [], {}, old.surface_get_format(i) & ~(Mesh.ARRAY_FORMAT_VERTEX | Mesh.ARRAY_FORMAT_NORMAL | Mesh.ARRAY_FORMAT_COLOR | Mesh.ARRAY_FORMAT_TEX_UV | Mesh.ARRAY_FORMAT_TEX_UV2 | Mesh.ARRAY_FORMAT_BONES | Mesh.ARRAY_FORMAT_WEIGHTS | Mesh.ARRAY_FORMAT_INDEX | Mesh.ARRAY_FORMAT_TANGENT) & ~Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES); m.surface_set_material(i, old.surface_get_material(i))
		if hit: q[0].mesh = m
