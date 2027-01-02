class_name Greats extends Node3D
## The thirty-two great ruins, one to a country, seen for ten kilometres and more (places: tools/greats.py; models gw_*: tools/great3.py), and the four rounds they make.
## By a road near each stands a lookout, from which it is to be seen first. On each there is a height to climb to, from where you can mark what lies about it; and somewhere behind it, off the way, words cut in the stone.
## The words say a little of what happened, and where the next of its round stands. Every round is eight, one of each kind, and closes on itself: it can be begun anywhere. Kept in user://greats.cfg.
const FAR := 1500. # from here on the plain shape
const SEEN := 30000.
## [what the four are called, what you would say you saw, what is said of it, how the stones speak of it]
const OF := {
	gate = [["The Door Nobody Hung", "Seven Metres Ajar", "The Shut Side", "What the Warden Kept"], "a bronze door as high as a mountain, with no wall to either side", ["It opens inward. Nobody has found out which side that is.", "One leaf stands open by the width of a cart. No cart has ever come out."], "a door with no wall, open by the width of a cart"],
	oath = [["The Broken Oath", "Both Hands", "The Last Link", "What Was Sworn"], "two stone hands as big as hills, and a chain they could not hold", ["They did not let go. The chain did.", "In the curve of one fallen link somebody has built a chapel, and somebody has left it."], "two hands that did not let go"],
	trunk = [["The Tree That Was a City", "Ninety Thousand Rings", "The Black Bough", "Rootstone"], "the stump of a tree turned to stone, and a church cut into it", ["It took a hundred years to fall. There were people born in it who never knew.", "The belfries on its boughs have no bells. They were melted for something."], "a tree they lit so that it could be seen from everywhere"],
	stair = [["The Missing Flight", "Twenty Kings, No Heads", "The Way She Left", "The Stair to Nothing"], "a stair on arches, climbing to nothing at all", ["It did go somewhere. The somewhere was taken away.", "Every king along the rail has lost his head at the same height, as if by one stroke."], "a stair that has outlived what it led to"],
	choir = [["The Sunken Choir", "The Drowned Nave", "The Ninth Hour", "Where They Went On Singing"], "a cathedral going down into the ground at a slant, like a ship", ["The ground here was asleep. They were told to keep it so.", "It went down in one evening, during the second psalm."], "a church that the ground took, mid-verse"],
	warden = [["The Empty Warden", "The Headless Watch", "He Who Stood", "Nobody's Armour"], "a suit of armour taller than any tower, and nobody inside", ["He is said to have walked here. Look at how the shield is planted. He meant to stay.", "There is a door in the helmet. It bolts from within."], "one who stood until there was nobody left in him"],
	obelisk = [["The Tethered Dark", "Seven Chains", "The Thing That Fell Up", "The Black Needle"], "a black stone held down to the ground by seven chains", ["It weighs nothing. That is what the chains are for.", "Four of the seven towers have moved. A little. Inward."], "a stone that must be held down"],
	breach = [["The Bitten Wall", "Where the Siege Ended", "The Inner Gap", "The Last Muster"], "a fortress wall with a bite out of it", ["The stones lie inside the wall. All but the ones that matter.", "The siege camp is still pitched. They left their boots."], "a wall that was broken once, and not by those before it"]}
## where no tree may stand: circles, x and z from its middle and how wide
const FOOT := {gate = [[0, 30, 110], [-106, 80, 60]], oath = [[-120, 20, 130], [120, 0, 130], [0, 60, 120]], trunk = [[0, 0, 235], [-54, 190, 60]], stair = [[-330, 10, 90], [-220, 0, 85], [-110, 0, 85], [0, 0, 85], [110, 0, 85], [220, 0, 85], [330, 0, 90], [460, 0, 95]], choir = [[0, -160, 130], [0, -20, 150], [-20, 130, 140], [-106, 240, 50]], warden = [[0, 0, 175], [110, 120, 130], [163, 210, 60]], obelisk = [[0, 0, 285], [78, 292, 60]], breach = [[-270, 0, 110], [-130, 20, 130], [0, 20, 140], [130, 20, 130], [270, 0, 110]]}
const KIND := ["gate", "oath", "trunk", "stair", "choir", "warden", "obelisk", "breach"]
## who speaks along each round, what it is called when it is whole, and what you have from it (scripts/wear.gd)
const ROUND := [["The Mason", "The Mason's Round", "h_warden"], ["The Soldier", "The Soldier's Round", "s_warden"], ["The Singer", "The Singer's Round", "b_warden"], ["The One Outside", "The Stranger's Round", "h_king"]]
const SAID := {
	gate = ["We were paid to hang a door. We asked them, where is the wall? They said: you are standing on the right side of it. Hang the door.", "Orders were to hold the door until it closed. It has not closed.", "We sang it shut. All but the last note. She would not let us sing the last note, for she had someone still to come home.", "You left it open. You left it open for me, all this time, and I took it for a mistake."],
	oath = ["The hands were my father's work. He carved them open. I have never told anyone that before.", "Every one of us put a hand on the chain and swore. It took a morning. It was a good chain. There were just more of us on the other end.", "They swore in our nave, eight hundred at a time, and the echo swore with them. We should have listened to the echo. It was a little early.", "I pulled only once. I wanted to know if anyone was there."],
	trunk = ["We cut the church into the heart of it, for there was no stone so hard. It was alive then. It closed round the first door in a year, and we took that for a blessing.", "They burned the tree to call us back. We saw it from nine countries off. We came as fast as we could. We are still coming.", "The bells came down from the boughs to be poured into the door. We taught the children to ring with their mouths.", "I saw your light. How could I not? It was the first thing that anyone had ever shown me."],
	stair = ["Four hundred steps, and at the top a landing, and on the landing a chair. I set the last stone myself. Then they told me who it was for, and I set it again, better.", "She went up in the evening. We were to let nobody follow. In the morning there was no top to it, and nobody had passed us.", "Twenty kings came to beg her to come down. She asked them each one question. You can see how they answered.", "She came to meet me half way. I had not known that there was such a thing as half way."],
	choir = ["They wanted a floor that carried sound. I gave them one. I did not ask how far down it was to carry.", "The church sank with the singers in it. We dug for a month. We could hear them the whole of it, in tune, going down.", "It is not a sorrow. It is warm here, and we know all the verses now, and what we sing to has begun to hum along.", "Somebody sang under the ground, so that I should sleep. I was not tired. I lay still, so as not to hurt their feelings."],
	warden = ["We made it to be worn by one man. He was not a large man. He said, leave room.", "He told us to go home. He said that one was enough to hold a door, if it was the right one. I looked back from the hill, and the armour was standing up by itself.", "He had no ear at all. He asked us for the tune, and stood outside practising it through the slot of his helmet, very low, for years.", "He and I have talked through the gap, all the winters. He thinks I am the wind. I have never liked to say."],
	obelisk = ["Not ours. We only made the chains. It was here, a hand above the grass, and it was here before the grass was.", "Seven towers, seven chains, seven watches. On the eighth night nobody had the watch. We each thought it was the other fellow.", "The marks on it are music. We sang it once, by daylight, with the doors open. Everything that hung in the church hung the other way.", "That is my handwriting. It says, I am here. It says it seven hundred times. I was very young."],
	breach = ["The wall was sound. I will say it to anyone. You do not blame the wall when the blow comes from the inside.", "All that year we looked out from the wall. Not one of us was ever told to look in.", "They asked us to sing for the dead, and we asked, whose? And they counted, and all of them were there.", "I went out as gently as I could."]}
## how each country is spoken of by those who will not name it
const LAND := ["where the grass is the colour of bread and the mill keeps no hours", "where every thorn grows towards whoever is speaking", "where bells hang along the sea, one for each day", "where the ground is a mirror and tastes of tears", "where the snow has never once been trodden flat", "where a winter came to stay, and brought its house", "where the lightning knows the way down", "where the sea reaches into the hills with long blue fingers",
	"where the trees are white, and written on", "where the grass is violet, and leans as if after somebody", "where the earth is the red of old brick, and the horizon is a long way off", "where the water falls through copper stone", "where a great many large things lay down together, and only their bones got up", "where noon is buried up to her neck", "where it has been October for as long as anyone recalls", "where the petals come down and nobody sweeps",
	"where there were three crowns and one head", "where the hills go up like stairs, for someone with longer legs", "where the rain is the brown of nails", "where the lights in the fen are kind, and wrong", "where the water is green as a held breath", "where the waves are so mild that they apologise", "where the dusk came one evening and was asked to stay", "where the embers fall upward",
	"where the ground is still deciding whether to go out", "where the caves have a sky of their own", "where the trees are bone and the candles are for them", "where the wind lives, high up, and is somebody's mother", "where the hills ring if you knock", "where all the water is grey, and older than the rain", "where the hedges are clipped and the king is overdue", "where the day goes last, and turns round to look"]
static var at: Array = [] # rows of greats.json
static var next: Array = []
static var first := -1 # the number of the first of them among Finds.all
static var told := {} # whose words you have read
static var climbed := {}
var main; var w: World; var pl
var nodes := [] # [node, plain shape, near things or null, lamps]
var asked := false; var tick := 0.; var org := Vector2.INF
var here := -1 # whose words are at your feet

static func load_() -> Array: # called by Finds, which keeps them with all the rest
	if at.is_empty() and FileAccess.file_exists("res://world/greats.json"): var q: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://world/greats.json")); at = q.at; next = q.next.map(func(i): return int(i))
	return at.map(func(q): return q.slice(0, 7))
func setup(m) -> void:
	main = m; w = m.world; pl = m.pl; var c := ConfigFile.new()
	if not Letters.quiet and c.load("user://greats.cfg") == OK: told = c.get_value("g", "told", {}); climbed = c.get_value("g", "climbed", {})
func save_() -> void:
	if Letters.quiet: return
	var c := ConfigFile.new(); c.set_value("g", "told", told); c.set_value("g", "climbed", climbed); c.save("user://greats.cfg")
static func country(land: Land, i: int) -> int: return land.own[clampi(int((at[i][3] + Land.HALF) / 1024.), 0, 511) * 512 + clampi(int((at[i][2] + Land.HALF) / 1024.), 0, 511)]
static func whole(r: int) -> bool:
	for i in at.size(): if int(at[i][1]) == r and not told.has(i): return false
	return at.size() > 0
static func rounds() -> int:
	var n := 0; for r in 4: n += int(whole(r))
	return n
static func model(w_: World, n: String) -> Dictionary: # dressed the first time
	var e := w_.load_asset(n); if not Foe.skinned.has(n): Foe.skinned[n] = true; for q in [e.mesh, e.det, e.far]: if q: w_.skin_mesh(q)
	return e
func _ready_() -> bool: # all eight have been read in the background
	if not asked: asked = true; for k in KIND + ["lookout"]: ResourceLoader.load_threaded_request("res://models/gw_%s.glb" % k)
	for k in KIND + ["lookout"]: if ResourceLoader.load_threaded_get_status("res://models/gw_%s.glb" % k) == ResourceLoader.THREAD_LOAD_IN_PROGRESS: return false
	return true
func _place(o: Vector2) -> void:
	org = o
	for i in at.size():
		var q: Array = at[i]
		if nodes.size() <= i:
			var n := Node3D.new(); add_child(n); var f := MeshInstance3D.new(); f.mesh = model(w, "gw_" + String(q[0])).far; f.visibility_range_end = SEEN; f.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.add_child(f); nodes.append([n, f, null, []])
		_dark(i); nodes[i][0].transform = Transform3D(Basis(Vector3.UP, q[4]), Vector3(q[2] - o.x, q[5], q[3] - o.y))
func _dark(i: int) -> void: # what was put up near by goes
	if nodes[i][2] == null: return
	w.land.wilds._lamps(nodes[i][3], false); nodes[i][3] = []; nodes[i][2].queue_free(); nodes[i][2] = null; nodes[i][1].visible = true
func _near(i: int) -> void:
	var e := model(w, "gw_" + String(at[i][0])); var n := Node3D.new(); nodes[i][0].add_child(n); nodes[i][2] = n; nodes[i][1].visible = false
	var m := MeshInstance3D.new(); m.mesh = e.mesh; n.add_child(m)
	if e.det: var t := MeshInstance3D.new(); t.mesh = e.det; t.visibility_range_end = 420.; n.add_child(t)
	var b := StaticBody3D.new(); n.add_child(b); for s in e.shapes: var c := CollisionShape3D.new(); c.shape = s; b.add_child(c)
	var L := []; var tf: Transform3D = nodes[i][0].transform
	for a in e.anchors:
		if a[0] == "secret": L.append([tf * (a[1] + Vector3.UP * 1.2), "cool"])
		elif World.LK.has(a[0]): L.append([tf * a[1], a[0]])
	if w.land.wilds: w.land.wilds._lamps(L, true)
	nodes[i][3] = L
func _seat(i: int) -> void: # the lookout, once the ground there is known: its floor a step above the highest grass, or as near as its own depth allows
	var q: Array = at[i]; var k := model(w, "gw_lookout"); var v := Node3D.new(); nodes[i][2].add_child(v); v.name = "look"; var hi := -1e9; var lo := 1e9
	for a in 9: var r := 4.2 if a else 0.; var y := w.height(q[7] - org.x + sin(a * .785) * r, q[8] - org.y + cos(a * .785) * r); hi = maxf(hi, y); lo = minf(lo, y)
	v.global_transform = Transform3D(Basis(Vector3.UP, q[10]), Vector3(q[7] - org.x, minf(hi - .10, lo + .75), q[8] - org.y))
	var km := MeshInstance3D.new(); km.mesh = k.mesh; v.add_child(km); var kb := StaticBody3D.new(); v.add_child(kb); for s in k.shapes: var c := CollisionShape3D.new(); c.shape = s; kb.add_child(c)
func mark(i: int, n: String) -> Vector3: # where one of its places is, locally
	for a in model(w, "gw_" + String(at[i][0])).anchors: if a[0] == n: return nodes[i][0].transform * a[1]
	return Vector3.INF
func update(d: float) -> void:
	tick -= d; if tick > 0. and not (w.land and w.land.org != org and nodes.size()): return
	tick = .25 if nodes.size() else .02; here = -1; visible = w.land != null and main.env.beyond.is_empty()
	if not visible or at.is_empty() or not _ready_(): return
	if org != w.land.org: _place(w.land.org)
	var p: Vector3 = pl.cam.global_position if pl.cam_free else pl.global_position
	for i in at.size():
		var q: Array = at[i]; var l := Vector2(q[2] - org.x - p.x, q[3] - org.y - p.z).length(); var lk := Vector2(q[7] - org.x - p.x, q[8] - org.y - p.z).length()
		if nodes[i][2] == null and minf(l, lk + 1100.) < FAR: _near(i)
		elif nodes[i][2] and minf(l, lk + 1100.) > FAR + 300.: _dark(i)
		if nodes[i][2]: nodes[i][2].get_child(0).visible = l < FAR + 200.; nodes[i][1].visible = l >= FAR + 200.
		if nodes[i][2] and lk < 420. and not nodes[i][2].has_node("look") and (w.land.reads(q[7], q[8], 30.) or w.away_not(q[7], q[8])): _seat(i)
		if pl.cam_free or nodes[i][2] == null: continue
		if lk < 7. and not Trade.maps.has(first + i) and not Finds.seen.has(first + i): Trade.maps[first + i] = true; Fx.sound(self, "page", -6.); main.ui.say("You mark it on your map: " + String(OF[q[0]][1]))
		if l > 700.: continue
		if p.distance_to(mark(i, "secret")) < 3.6: here = i
		if not climbed.has(i) and p.distance_to(mark(i, "vantage")) < 5.5: _climb(i)
func _climb(i: int) -> void: # from up here one sees where everything is
	climbed[i] = true; save_(); var n := 0
	for k in Finds.near(at[i][2], at[i][3], 24000.): if not Finds.seen.has(k) and not Trade.maps.has(k): Trade.maps[k] = true; n += 1
	Skills.gain("find", 150.); Fx.sound(self, "discover", -5., .84); main.ui.announce("The High Place", "you can see for a day's ride. You mark %d places on your map" % n if n else "you can see for a day's ride, and you know every place in it", 60); main.ui.look_t = 7.; if main.ui.chart_o: main.ui.chart_o.queue_redraw()
func seek(_p: Vector3) -> String: return "" if here < 0 else "Read what is cut here"
static func whither(v: Vector2) -> String: return ["east", "south and east", "south", "south and west", "west", "north and west", "north", "north and east"][posmod(roundi(v.angle() / (TAU / 8.)), 8)]
func clue(i: int) -> String: # to the next one
	var j: int = next[i]; var z := country(w.land, j); var v := Vector2(at[j][2] - at[i][2], at[j][3] - at[i][3]); return "Go %s. Look for %s, %s." % [whither(v), OF[at[j][0]][3], LAND[z] if z >= 0 else "where nobody has given the land a name"]
func act() -> void:
	if here < 0: return
	var i := here; var r := int(at[i][1]); var new_ := not told.has(i); var had := whole(r); told[i] = true; save_()
	var n := 0; for k in at.size(): n += int(int(at[k][1]) == r and told.has(k))
	main.ui.page(ROUND[r][0], "%s\n\n%s" % [SAID[at[i][0]][r], clue(i) if n < 8 else "Under it, in the same hand:  That is all of it. Thank you for coming round."]); Fx.sound(self, "page", -3.)
	if new_: Skills.gain("find", 200.); Fx.burst(self, mark(i, "secret") + Vector3.UP * .4, {n = 40, col = Color(.9, 2., 3.), size = .07, speed = 1.2, spread = 60., grav = Vector3(0, 1.4, 0), life = 2.2, glow = true, box = Vector3(.8, .1, .8), grow = .3})
	if whole(r) and not had: _whole(r)
func _whole(r: int) -> void:
	await get_tree().create_timer(2.5).timeout; Trade.coin += 400; Skills.gain("find", 1500.); Fx.sound(self, "relit", 0., .8); pl.shake = .5
	main.ui.announce(ROUND[r][1], "eight of eight. It closes where you began" if rounds() < 4 else "and that is all four. Somewhere a door that has stood ajar for a very long time is pushed, gently, from the other side", 62); main.ui.look_t = 9.
	var p: Vector3 = pl.global_position; for i in 5: get_tree().create_timer(i * .4).timeout.connect(func(): Fx.ring(main, p + Vector3.UP * (.3 + i * 1.6), Color(1., 1.9, 2.8, .8), 10. + i * 9., 1.6))
