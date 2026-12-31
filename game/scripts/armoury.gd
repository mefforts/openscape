class_name Armoury extends Node
## Forty-seven weapons to win (models we_NAME, tools/arms.py, trophies.py, champs1.py, champs2.py). Each belongs to one of the three hands the hero knows (sword, long arm, hammer: Fray.ARMS) and swings like it, but hits otherwise and has a gift of its own.
## Chosen in the wardrobe (O, Arms); 4 goes round the three as ever. Kept in user://arms.cfg.
const ALL := { # name, what is said of it, which hand, harm, force, colour of its light, what it does, how one comes by it: as in Wear.ALL and Stable.ALL, or ["zone", countries: light a lamp in one of them]
	key = ["The Foreman's Key", "It opens one door. He never found which.", 0, 1.15, 1.2, Color(1.2, 3., 2.4), "what falls to it may fill the flask", ["deep", "lampworks"]],
	thorn = ["Old Digger's Thorn", "Water it.", 0, 1.1, 1., Color(3.4, 1.9, .5), "every blow mends you a little", ["deep", "rootcellar"]],
	page = ["The Undelivered", "All of it is addressed to somebody.", 0, .92, .9, Color(3.2, 1.0, .7), "swings a fifth faster", ["letters", 30]],
	icicle = ["Midwinter", "It has never been warm, and does not mind.", 0, 1.05, 1.1, Color(1., 2.2, 3.6), "what it touches goes slowly", ["zone", "Highwinter Frostmarch"]],
	crown = ["Bow, Please", "It was a crown first. It would like to be one again.", 0, 1.45, 1.2, Color(2.6, .7, 3.6), "hits far harder, and bites the hand a little", ["lord", 6]],
	anchor = ["The Riding Light", "The ship is still attached, in a sense.", 1, 1.15, 1.2, Color(3.4, 2., .7), "draws them in", ["zone", "Halcyon Shore,Skerrow Fjords,Bellwether Coast"]],
	kite = ["Second Wind", "Somebody won a festival with this.", 1, .95, .9, Color(3.4, 1.0, 1.4), "carries you twice as far into the fight", ["zone", "Violet Steppe"]],
	oar = ["The Ferryman's Oar", "He rowed it across to you himself.", 1, 1.05, 1.5, Color(1., 2.6, 2.2), "sweeps half as wide again", ["zone", "Greywater,Jadewater"]],
	heron = ["Patience", "It stands very still, and then it does not.", 1, 1.2, 1., Color(3., 2.8, 2.4), "reaches a pace further", ["marks", 10]],
	wick = ["The Long Round", "He would want it used.", 1, 1.2, 1.1, Color(3.6, 2.4, .9), "gathers light twice as fast", ["keeper", 1]],
	kiln = ["Small Hot Work", "Mind the door.", 2, 1.05, 1., Color(4., 1.5, .4), "sets them alight", ["deep", "kiln"]],
	anvil = ["The Last Word", "Everything else was a hammer.", 2, 1.3, 1.4, Color(4., 1.3, .3), "the third blow shakes everyone near", ["lord", 11]],
	clock = ["On the Hour", "It is right more than twice a day.", 2, 1., 1.1, Color(3.4, 2.5, 1.1), "every fourth blow falls twice", ["skills", 70]],
	geode = ["What Was Inside", "Nobody thought much of it until it broke.", 2, 1.1, 1.1, Color(1.8, 1.2, 3.8), "splinters fly on to the next one", ["zone", "Glimmerdeep"]],
	drum = ["The Whole Plateau", "They will hear you coming. That is what it is for.", 2, .95, 2.1, Color(3.6, 1.7, .6), "knocks the balance out of anything", ["zone", "Windmother Plateau"]],
	hearth = ["Somebody's Fire Iron", "The hut is empty. The kettle was still warm.", 0, 1.3, 1.2, Color(3.2, 1.7, .8), "what it touches goes slowly, and it mends you a little", ["lord", 12]],
	noon = ["Half Past", "Its shadow falls the wrong way. Do not look at it for long.", 1, 1.35, 1.2, Color(4., 2.9, 1.2), "gathers light twice as fast", ["lord", 13]],
	root = ["The West Window", "She held on to it for four hundred years. It is yours to hold now.", 2, 1.3, 1.3, Color(2.8, 1.6, 3.8), "every blow mends you a little", ["lord", 14]],
	toll = ["The First Note", "Nobody rang it. So, go on.", 2, 1.25, 1.7, Color(1.4, 2.4, 3.8), "every fourth blow falls twice", ["lord", 15]],
	# what the champions of the countries leave (champs.gd); the last word is the weapon above whose gift it shares
	golden = ["The Long Row", "He would like it hung up dry.", 1, 1.25, 1.1, Color(3.6, 2.6, 1.0), "sweeps half as wide again", ["champ", "golden"], "oar"],
	bramble = ["Church Door", "Please wipe your feet.", 2, 1.3, 1.4, Color(1.8, 3.4, 1.2), "knocks the balance out of anything", ["champ", "thorn"], "drum"],
	ringer = ["Low Water", "Hold it to your ear and you hear yourself, further off.", 2, 1.2, 1.3, Color(1.2, 3., 2.8), "every fourth blow falls twice", ["champ", "bell"], "clock"],
	salt = ["Nearly There", "Worn thin by being carried in front.", 0, 1.1, 1., Color(3.4, 2.8, 2.8), "swings a fifth faster", ["champ", "salt"], "page"],
	high = ["The Second Man's Axe", "The first man had the rope.", 1, 1.25, 1.2, Color(1.4, 2.6, 3.8), "what it touches goes slowly", ["champ", "high"], "icicle"],
	storm = ["Kindly Strike Here", "He held it up on purpose. Every time.", 1, 1.3, 1.1, Color(2., 2.6, 4.), "splinters fly on to the next one", ["champ", "storm"], "geode"],
	fjord = ["Forward", "The ship is gone. The part that wanted to go is not.", 2, 1.35, 1.5, Color(3.6, 2.2, 1.1), "the third blow shakes everyone near", ["champ", "fjord"], "anvil"],
	silver = ["First Line", "Blank. It is the hardest one.", 0, 1.05, .9, Color(3.4, 3.2, 2.6), "swings a fifth faster", ["champ", "silver"], "page"],
	violet = ["What Stopped Him", "It took somebody very brave, and it took them with it.", 1, 1.3, 1.2, Color(2.8, 1.8, 3.8), "carries you twice as far into the fight", ["champ", "violet"], "kite"],
	ochre = ["True", "It has never once hung crooked.", 2, 1.3, 1.5, Color(3.8, 2., .9), "knocks the balance out of anything", ["champ", "ochre"], "drum"],
	copper = ["The Fork", "It pulls. Follow it, or do not, but it pulls.", 1, 1.1, 1.1, Color(1.2, 3.4, 2.4), "draws them in", ["champ", "copper"], "anchor"],
	bone = ["Clean Work", "There was no malice in it. There was no anything in it.", 0, 1.25, 1.1, Color(3.6, 2.8, 1.6), "every blow mends you a little", ["champ", "bone"], "thorn"],
	amber = ["His Grace's Leave", "It bows before you do.", 0, 1.15, .9, Color(3.8, 1.9, .8), "reaches a pace further", ["champ", "amber"], "heron"],
	blossom = ["Undrawn", "The sheath has always been enough.", 0, 1.3, 1.5, Color(3.6, 1.9, 2.6), "knocks the balance out of anything", ["champ", "blossom"], "drum"],
	fourth = ["By Default", "The first three were asked to put it down.", 2, 1.3, 1.3, Color(3.8, 2.8, 1.), "gathers light twice as fast", ["champ", "crown"], "wick"],
	titan = ["A Table Leg", "He said he would be back for the table.", 2, 1.5, 1.7, Color(2.2, 2.8, 3.4), "the third blow shakes everyone near", ["champ", "titan"], "anvil"],
	iron = ["No Colours", "Hold it up. They will know who you mean.", 1, 1.25, 1.2, Color(3.8, 1.5, .9), "splinters fly on to the next one", ["champ", "iron"], "geode"],
	fen = ["Half a Canoe", "The other half is in the bog, where he is.", 2, 1.25, 1.5, Color(2.2, 3.2, 1.2), "draws them in", ["champ", "fen"], "anchor"],
	jade = ["Milk Tooth", "She had grown others.", 0, 1.2, 1., Color(1., 3.6, 2.), "sweeps half as wide again", ["champ", "jade"], "oar"],
	halcyon = ["Spring Tide", "Left to open, right to be sorry.", 2, 1.25, 1.4, Color(1.2, 3., 3.6), "what it touches goes slowly", ["champ", "halcyon"], "icicle"],
	dusk = ["The One Left Burning", "So that the others would know where to stand.", 1, 1.15, 1., Color(3., 2., 3.8), "gathers light twice as fast", ["champ", "dusk"], "wick"],
	ember = ["Unfinished", "Careful, it is still going on.", 0, 1.3, 1.1, Color(4., 1.6, .5), "sets them alight", ["champ", "ember"], "kiln"],
	cinder = ["The Ploughshare", "It turned the whole country over, once.", 2, 1.35, 1.4, Color(4., 1.4, .5), "sets them alight", ["champ", "cinder"], "kiln"],
	glimmer = ["Concert Pitch", "You will never be out of tune again. Others will.", 1, 1.2, 1., Color(1., 3.4, 3.2), "every fourth blow falls twice", ["champ", "glimmer"], "clock"],
	hollow = ["Spare Key", "It was under the stone, all along.", 0, 1.2, 1.1, Color(2.8, 3.2, 1.4), "what falls to it may fill the flask", ["champ", "hollow"], "key"],
	grey = ["Exact Change", "The ferryman does not take this side of the river's money.", 1, 1.2, 1.2, Color(2., 2.6, 3.), "draws them in", ["champ", "grey"], "anchor"],
	fold = ["Every Spring", "It needs doing, and so it is done.", 1, 1.3, 1., Color(2.4, 3., 1.2), "every blow mends you a little", ["champ", "fold"], "thorn"],
	last = ["Before Anybody Is Up", "You can see your face in it, a little younger.", 0, 1.35, 1.1, Color(4., 2.6, 1.8), "gathers light twice as fast", ["champ", "last"], "wick"]}
const TIP := {key = .93, thorn = .95, page = .94, icicle = .99, crown = .93, anchor = 1.38, kite = 1.42, oar = 1.36, heron = 1.42, wick = 1.36, kiln = 1.3, anvil = 1.2, clock = 1.35, geode = 1.3, drum = 1.25, hearth = .95, noon = 1.45, root = 1.28, toll = 1.25}
static var own := {}
static var pick := ["", "", ""]
static var made := [{}, {}, {}]
var main
var t := 4.
var spin: MeshInstance3D
var beats := 0
var lands := {}
var many := -1

func setup(m) -> void:
	main = m; var c := ConfigFile.new(); if not Letters.quiet and c.load("user://arms.cfg") == OK: own = c.get_value("a", "own", {}); pick = c.get_value("a", "pick", pick)
func save_() -> void:
	if Letters.quiet: return
	var c := ConfigFile.new(); c.set_value("a", "own", own); c.set_value("a", "pick", pick); c.save("user://arms.cfg")
static func as_(n: String) -> String: return n if ALL[n].size() < 9 else ALL[n][8] # whose gift it has
static func has(n: String) -> bool: return ResourceLoader.exists("res://models/we_%s.glb" % n)
## what is in this hand: one of Fray.ARMS, or one of these laid over it
static func of(slot: int) -> Dictionary:
	var n: String = pick[slot]; if n == "" or not has(n): return Fray.ARMS[slot]
	if made[slot].get("gift", "") == n: return made[slot]
	var A: Array = ALL[n]; var d: Dictionary = (Fray.ARMS[slot] as Dictionary).duplicate(true); d.id = "we_" + n; d.name = A[0]; d.harm *= A[3]; d.force *= A[4]; d.col = A[5]; d.gift = n; d.tip = TIP.get(n, [.95, 1.42, 1.32][slot])
	n = as_(n); for q in d.moves:
		if n == "page": q[1] *= .82; q[2] *= .82
		elif n == "oar": q[3] = minf(q[3] * 1.5, TAU)
		elif n == "heron": q[4] += 1.1
	made[slot] = d; return d
func due(n: String) -> bool:
	var how: Array = ALL[n][7]
	match how[0]:
		"champ": return Champs.beaten(how[1])
		"lord": return Fray.lit.has(Fray.old(how[1]))
		"deep": return Wear.deeps.has(how[1])
		"zone":
			if many != Fray.lit.size() and main.world.land: # which countries have a lamp burning in them
				many = Fray.lit.size(); lands = {}; var o: Vector2 = main.world.land.org
				for q in Fray.lit.values(): if q is Array: var z: int = main.world.land.zone_at(q[0] - o.x, q[1] - o.y); if z >= 0: lands[main.world.land.zones[z].name] = true
			for z in String(how[1]).split(","): if lands.has(z): return true
			return false
	return Wear.count(how[0]) >= how[1]
static func how_(n: String) -> String:
	var how: Array = ALL[n][7]; if how[0] == "lord": return "To earn it: light the lamp " + String(Fray.FOOT[how[1]])
	if how[0] == "champ": return "To earn it: put out %s, %s" % [Champs.ALL[how[1]][0], Fray.foot(Champs.num(how[1])).get_slice(",", 0)]
	if how[0] == "zone": return "To earn it: light a lamp in " + " or ".join(String(how[1]).split(","))
	return "To earn it: " + (Wear.SAY[how[0]] % (Wear.DEEP[how[1]] if how[0] == "deep" else how[1]) if "%" in Wear.SAY[how[0]] else Wear.SAY[how[0]]) + ("  (%d so far)" % Wear.count(how[0]) if how[0] not in ["deep", "keeper"] else "")
func give(n: String) -> void:
	own[n] = true; var A: Array = ALL[n]; choose(n, A[2]); t = 9.; main.ui.announce(A[0], "%s   It %s" % [A[1], A[6]], 58); main.ui.look_t = 8.; Fx.sound(main, "draw", 0., .7); Fx.sound(main, "discover", -4., .9)
func choose(n: String, slot: int) -> void: pick[slot] = n; save_(); if main.fray.arm == slot: main.fray.draw_arm(slot)
func update(d: float) -> void:
	if is_instance_valid(spin): spin.rotate_object_local(Vector3.RIGHT, d * 1.4)
	t -= d; if t > 0. or not main.ui.visible or Letters.quiet: return
	t = 3.5; for n in ALL: if not own.has(n) and has(n) and due(n): give(n); return

## the weapon is in the hand: its fine work, and what turns
func drawn(held: MeshInstance3D, id: String) -> void:
	var de: Mesh = Foe.model(main.world, id, Vector3.ONE)[1]; if de: var q := MeshInstance3D.new(); q.mesh = de; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; held.add_child(q)
	if id == "we_clock": spin = MeshInstance3D.new(); spin.mesh = Foe.model(main.world, "we_clock_spin", Vector3.ONE)[0]; spin.position = Vector3(-.156, .987, 0); held.add_child(spin)

## a blow has landed on f: what the weapon has to say about it
func bite(k, f, harm: float, last: bool) -> void:
	var R: Fray = main.fray; if R.arm < 0 or f == null: return
	var n: String = of(R.arm).get("gift", ""); if n == "": return
	var foe: bool = f is Foe; var c: Color = ALL[n][5]; n = as_(n)
	match n:
		"key": if foe and f.state == "dead" and randf() < .34 and R.sips < Fray.SIPS: R.sips += 1; Fx.sound(self, "chime", -9., 1.4)
		"thorn", "root": R.hp = minf(R.hp + 1.8, 100.)
		"crown": R.hp = maxf(R.hp - 1.2, 8.)
		"icicle": if foe: f.chill = 2.6
		"hearth": R.hp = minf(R.hp + 1., 100.); if foe: f.chill = 1.8
		"kiln": if foe and f.state != "dead": f.burn = 3.2
		"wick", "noon": R.glow = minf(R.glow + (12. if Keeper.freed else 6.), 100.)
		"anchor": if foe and not f.D.has("boss"): var v: Vector3 = main.pl.global_position - f.at; v.y = 0.; f.at += v.normalized() * clampf(v.length() - 2., 0., 1.6)
		"clock", "toll":
			beats += 1; if beats % 4 == 0 and f.state != "dead": Fx.sound(self, "chime", -4., .5); f.strike(harm, Vector3.ZERO, 8.); R.words.append([f.middle() + Vector3.UP * .8, str(roundi(harm)), .9, Color(1., .8, .4)]); if f.state == "dead": R._out(R.camps[k] if k != null else {}, f, f.middle())
		"anvil": if last: _spread(k, f, harm * .45, 6.5, 9, c)
		"geode": _spread(k, f, harm * .40, 5.5, 1, c)
func _spread(k, f, harm: float, reach: float, most: int, c: Color) -> void:
	var R: Fray = main.fray; var m: Vector3 = f.middle(); if most > 1: Fx.ring(self, m, Color(c.r, c.g, c.b, .8), reach, .45)
	for q in R.all():
		if most <= 0: return
		var g = q[1]; if g == f or not g is Foe or g.global_position.distance_to(f.global_position) > reach: continue
		most -= 1; g.strike(harm, Vector3.ZERO, 8.); R.words.append([g.middle() + Vector3.UP * .5, str(roundi(harm)), .8, Color(.9, .85, 1.)]); Fx.burst(self, g.middle(), {n = 12, col = c, size = .07, speed = 5., spread = 180., life = .4, glow = true}); if g.state == "dead": R._out(R.camps[q[0]], g, g.middle())
