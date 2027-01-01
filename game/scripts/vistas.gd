class_name Vistas extends Node3D
## The shape of the land: in every country one colossal thing that grows or stands nowhere else, about every fifteen kilometres, seen against the sky from twelve (models vi_*: tools/carve.py from the layouts in tools/landforms1.py and landforms2.py; places: tools/vistas.py).
## Each has a way up or in. On its ledge one sees what lies about; at its foot somebody has been before.
const KEY := ["golden", "thorn", "bell", "salt", "high", "frost", "storm", "fjord", "silver", "violet", "ochre", "copper", "bone", "lion", "amber", "blossom", "crown", "titan", "iron", "fen", "jade", "halcyon", "dusk", "ember", "cinder", "glimmer", "wraith", "mother", "hollow", "grey", "fold", "last",
	"needles_red", "needles_sand", "needles_pale", "needles_moss", "needles_white", "cleft_red", "cleft_sand", "cleft_grey", "cleft_white", "stump_brown", "stump_bleach", "organ_dark", "organ_burnt", "organ_teal"]
const FAR := 13500.
const NEAR := 850.
const C := 8192.
## its name, and what is written where somebody camped
const OF := {
	golden = ["The Cut Loaf", "Slept in the cleft. The hill is warm on the inside. I would rather not have known that."], thorn = ["The Old Briar", "We counted the thorns to stay awake. In the morning there was one more."], bell = ["The Three Stranded", "They stand as if the tide had only gone out to fetch something."],
	salt = ["The Wave That Stayed", "Father said that it moves a hand's breadth in a lifetime. He measured. He would not say in which direction."], high = ["The Blue Door", "It groans at noon, when the sun reaches it, like anybody."], frost = ["The Horn", "There is something in the ice. We agreed not to agree on what."],
	storm = ["The Fused Crown", "Lightning comes here first. If you can read this, do not finish the sent"], fjord = ["The Hanging Farm", "Somebody up there keeps goats. Nobody down here has ever seen a path."], silver = ["The Paper Teeth", "Walk through at evening and your shadow comes out before you do."],
	violet = ["The Combed Stone", "All of us lean a little, after a year here."], ochre = ["The Narrow Waist", "The doorways are the right size for us. The stairs are not."], copper = ["The Two Bridges", "The lower one was the upper one, once. They take turns."],
	bone = ["The Long Swimmer", "Two hundred paces of ribs, and it is facing away from the sea. It nearly made it."], lion = ["The Balanced House", "Forty hands on the wall. I put mine over one, and it fitted."], amber = ["The Fallen King Tree", "The rings go in further than anybody has lit. We stopped counting at the age of the world."],
	blossom = ["The Five Fingers", "Nobody carved the stair. It is only that everybody has always gone up the same way."], crown = ["The Blade Hill", "Three kings were crowned on it, and one was not."], titan = ["The Dropped Stair", "Whoever put it down meant to come back for it."],
	iron = ["The Fist", "It opened, the year my mother was born. Ask anybody over ninety."], fen = ["The Root Church", "There is a service on Thursdays. Bring a boat, and do not sing louder than the others."], jade = ["The Green Pillar", "We climbed for two days. There is a lake on top, and it has a tide."],
	halcyon = ["The Blue Window", "Everybody who looks through it says the same thing, and then will not tell you what it was."], dusk = ["The Lit Shelves", "They glow for footsteps. They were glowing when we got here."], ember = ["The Split Neck", "The light goes up it once in an hour, slowly, like somebody carrying a lamp upstairs."],
	cinder = ["The Halted Fire", "It stopped at my grandfather's gate. He had asked it to."], glimmer = ["The Cracked Bell", "Hum the low note. Now wait. Now you know why we left."], wraith = ["The Leaning Names", "There is writing on all of them, too worn to read, and it is all in the same place that a name would be."],
	mother = ["The Flute", "In a north wind it plays four notes. We are trying to learn the fifth."], hollow = ["The Lifted Lid", "Do not look under it for long. It is polite to knock, and it is polite to leave."], grey = ["The Standing Drowned", "They were further apart when I was a child."],
	fold = ["The Winding Hill", "Walk up it sunwise. My brother walked up it the other way and is still walking."], last = ["The Morning Stone", "Be on the ledge when the light comes. You will be asked something. Say yes."],
	needles_red = ["The Goat's Errand", "I followed a goat. It took me the whole afternoon, and it never once looked round."],
	needles_sand = ["The Loose Teeth", "There is no path. There is only always one more ledge."],
	needles_pale = ["The Gull Parish", "They let me pass on the third day. I had learned to say excuse me."],
	needles_moss = ["The Old Fingers", "Everything up here is softer than it looks, except the last bit."],
	needles_white = ["The Salt Candles", "It tastes of the sea all the way up. I checked."],
	cleft_red = ["The Narrow Argument", "Two hills that stopped speaking. If you are quiet you can hear which of them is sorry."],
	cleft_sand = ["The Letter Slot", "Somebody small could post themselves through here. I did."],
	cleft_grey = ["The Cold Shoulder", "My father showed me the way in, and told me to find the way out."],
	cleft_white = ["The Held Breath", "The wind goes in at the bottom and does not come out until evening."],
	stump_brown = ["The Long Afternoon", "It was a sapling when the hills were made. We counted rings until it got dark."],
	stump_bleach = ["The Empty Coat", "It is hollow, and it is not empty. Go up on the inside and be polite."],
	organ_dark = ["The Hundred Kettledrums", "Each of them rings when you land on it. There is a tune. I have most of it."],
	organ_burnt = ["The Cooled Choir", "Still warm, if you lie flat. I slept better here than at home."],
	organ_teal = ["The Glass Pipes", "It plays when nobody is on it. You have to come down to hear it."]}
static var at := [] # vistas.json: country, x, z, height, turned, size
static var read_ := {} # countries whose stone has been read
static var stood := {} # and those looked out from
static var grid := {}
var main; var w: World
var up := {} # number -> [node, far shape, near things or null, lamps, marks]
var org := Vector2.INF
var t := 0.
var out := [] # [number, what is in reach]
var bad := {} # models that are not made yet

static func load_() -> Array:
	if at.is_empty() and FileAccess.file_exists("res://world/vistas.json"):
		at = JSON.parse_string(FileAccess.get_file_as_string("res://world/vistas.json"))
		if FileAccess.file_exists("res://world/climbs.json"): at.append_array(JSON.parse_string(FileAccess.get_file_as_string("res://world/climbs.json"))) # the ways up that nobody made: not on the map, not in the book until one has stood there
		for i in at.size(): grid.get_or_add(Vector2i(floori(at[i][1] / C), floori(at[i][2] / C)), []).append(i)
	return at
static func near(x: float, z: float, r: float) -> Array:
	load_(); var out_ := []; var a := Vector2i(floori((x - r) / C), floori((z - r) / C)); var b := Vector2i(floori((x + r) / C), floori((z + r) / C))
	for i in range(a.x, b.x + 1): for j in range(a.y, b.y + 1): for k in grid.get(Vector2i(i, j), []): if Vector2(at[k][1] - x, at[k][2] - z).length() < r: out_.append(k)
	return out_
func setup(m) -> void:
	main = m; w = m.world; load_(); for k in KEY: if not ResourceLoader.exists("res://models/vi_%s.glb" % k): bad[k] = true
	var c := ConfigFile.new(); if not Letters.quiet and c.load("user://vistas.cfg") == OK: read_ = c.get_value("v", "read", {}); stood = c.get_value("v", "stood", {})
func save_() -> void:
	if Letters.quiet: return
	var c := ConfigFile.new(); c.set_value("v", "read", read_); c.set_value("v", "stood", stood); c.save("user://vistas.cfg")
func model(n: String) -> Dictionary:
	var e := w.load_asset(n); if not Foe.skinned.has(n): Foe.skinned[n] = true; for q in [e.mesh, e.det, e.far]: if q: w.skin_mesh(q)
	return e
func update(d: float) -> void:
	visible = w.land != null and main.env.beyond.is_empty(); if not visible or at.is_empty(): return
	if todo.size(): _firm()
	t -= d; var moved: bool = org != w.land.org; if t > 0. and not moved: return
	t = .3; org = w.land.org; var pl: Player = main.pl; var p: Vector3 = pl.cam.global_position if pl.cam_free else pl.global_position; out = []; var made := 0
	var N := {}; for i in near(p.x + org.x, p.z + org.y, FAR): N[i] = true
	for i in up.keys(): if not N.has(i): _dark(i); up[i][0].queue_free(); up.erase(i)
	for i in N:
		if bad.has(KEY[int(at[i][0])]): continue
		if not up.has(i):
			if made > 0: t = .02; continue # one at a time: the first of its kind has to be fetched
			var nm: String = "vi_" + KEY[int(at[i][0])]; var fl := "res://models/%s.glb" % nm
			if not w.lib.has(nm) and not pl.cam_free and Vector2(at[i][1] - org.x - p.x, at[i][2] - org.y - p.z).length() > NEAR * float(at[i][5]): # far off still: it is read while one flies on
				if not coming.has(nm): coming[nm] = true; ResourceLoader.load_threaded_request(fl); continue
				if ResourceLoader.load_threaded_get_status(fl) == ResourceLoader.THREAD_LOAD_IN_PROGRESS: continue
			if coming.has(nm): coming.erase(nm); ResourceLoader.load_threaded_get(fl)
			made += 1; var n := Node3D.new(); add_child(n); var f := MeshInstance3D.new(); f.mesh = model("vi_" + KEY[int(at[i][0])]).far; f.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.add_child(f); up[i] = [n, f, null, [], {}]; _seat(i)
		elif moved: _dark(i); _seat(i)
		var l := Vector2(at[i][1] - org.x - p.x, at[i][2] - org.y - p.z).length(); var s: float = at[i][5]
		if up[i][2] == null and l < NEAR * s: _near(i)
		elif up[i][2] and l > (NEAR + 200.) * s: _dark(i)
		if up[i][2] and l < 160. * s and not pl.cam_free: _look(i, p)
func _seat(i: int) -> void: up[i][0].transform = Transform3D(Basis(Vector3.UP, at[i][4]).scaled(Vector3.ONE * float(at[i][5])), Vector3(at[i][1] - org.x, at[i][3] - .4, at[i][2] - org.y))
func _dark(i: int) -> void:
	if up[i][2] == null: return
	w.land.wilds._lamps(up[i][3], false); up[i][3] = []; up[i][2].queue_free(); up[i][2] = null; up[i][1].visible = true; up[i][4] = {}
func _near(i: int) -> void:
	var e := model("vi_" + KEY[int(at[i][0])]); var n := Node3D.new(); up[i][0].add_child(n); up[i][2] = n; up[i][1].visible = false; var m := MeshInstance3D.new(); m.mesh = e.mesh; n.add_child(m)
	if e.det: var q := MeshInstance3D.new(); q.mesh = e.det; q.visibility_range_end = 90.; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.add_child(q)
	if e.shapes.size():
		var b := StaticBody3D.new(); add_child(b); n.tree_exited.connect(b.queue_free); b.global_transform = Transform3D(up[i][0].global_transform.basis.orthonormalized(), up[i][0].global_position) # what is solid must not be scaled by its parent
		for s in e.shapes: todo.append([b, s, float(at[i][5]), 0])
		if main.pl.cam_free or Vector2(at[i][1] - org.x - main.pl.global_position.x, at[i][2] - org.y - main.pl.global_position.z).length() < 260. * float(at[i][5]): while todo.size(): _firm() # one is there already
	var M := {}; for a in e.anchors: (M.get_or_add(a[0], []) as Array).append(a[1])
	up[i][4] = M; var L := []; for q: Vector3 in M.get("warm", []): L.append([up[i][0].transform * q, "warm"])
	w.land.wilds._lamps(L, true); up[i][3] = L
const BIT := 2400 # corners of triangles made solid in one frame: a whole landmark at once stopped the picture for 40 ms
var todo: Array = []; var coming := {}
func _firm() -> void:
	var q: Array = todo[0]; if not is_instance_valid(q[0]) or not (q[0] as Node).is_inside_tree(): todo.pop_front(); return
	var c := CollisionShape3D.new()
	if q[1] is ConcavePolygonShape3D:
		if q.size() < 5: q.append((q[1] as ConcavePolygonShape3D).get_faces())
		var f: PackedVector3Array = (q[4] as PackedVector3Array).slice(q[3], q[3] + BIT); for j in f.size(): f[j] *= q[2]
		var s := ConcavePolygonShape3D.new(); s.backface_collision = true; s.set_faces(f); c.shape = s; q[3] += BIT; if q[3] >= q[4].size(): todo.pop_front()
	else: c.shape = _sized(q[1], q[2]); todo.pop_front()
	q[0].add_child(c)
static func _sized(s: Shape3D, k: float) -> Shape3D:
	if s is ConcavePolygonShape3D:
		var f: PackedVector3Array = s.get_faces(); for j in f.size(): f[j] *= k
		var c := ConcavePolygonShape3D.new(); c.backface_collision = true; c.set_faces(f); return c
	if s is ConvexPolygonShape3D:
		var g: PackedVector3Array = s.points; for j in g.size(): g[j] *= k
		var c := ConvexPolygonShape3D.new(); c.points = g; return c
	return s
func _look(i: int, p: Vector3) -> void:
	var k: String = KEY[int(at[i][0])]; var M: Dictionary = up[i][4]; var tf: Transform3D = up[i][0].transform
	for q: Vector3 in M.get("sign", []): if (tf * q).distance_to(p) < 3.: out = [i, "sign"]
	if stood.has(k): return
	for q: Vector3 in M.get("ledge", []):
		if (tf * q).distance_to(p) > 6.: continue
		stood[k] = true; save_(); Skills.gain("find", 180.); var n := 0
		for f in Finds.near(p.x + org.x, p.z + org.y, 14000.): if n < 3 and not Finds.seen.has(f) and not Trade.maps.has(f): Trade.maps[f] = true; n += 1
		main.ui.announce(OF[k][0], ["you look about you", "from up here you can make out one thing, and mark it on your map", "from up here you can make out two things, and mark them on your map", "from up here you can make out three things, and mark them on your map"][n], 58); main.ui.look_t = 7.; Fx.sound(self, "discover", -6.)
static func on_map() -> Array: # one of each kind, the one its champion stands at if it has one: [name, what is said of it, x, z, which way in, how far off to arrive, been and done]
	var out_ := []; var had := {}; load_()
	for pass_ in 2: for q: Array in at:
		var k: String = KEY[int(q[0])]; if had.has(k) or (int(q[0]) > 31 and not stood.has(k)) or (pass_ == 0 and q.size() < 8) or not ResourceLoader.exists("res://models/vi_%s.glb" % k): continue
		had[k] = true; var ch: bool = q.size() > 7 and Champs.made(k); var rest: bool = Champs.beaten(k) if ch else stood.has(k)
		out_.append([OF[k][0], (Champs.ALL[k][0] + (" is at rest here" if rest else " waits at the foot of it")) if ch else ("a way up that nobody made" if int(q[0]) > 31 else "a shape that this country has and no other"), q[1], q[2], q[4], 240. * float(q[5]), rest])
	return out_
func seek(_p: Vector3) -> String: return "Read what was left here" if out.size() and out[1] == "sign" else ""
func act() -> void:
	if out.is_empty(): return
	var k: String = KEY[int(at[out[0]][0])]; main.ui.page(OF[k][0], OF[k][1]); if not read_.has(k): read_[k] = true; save_(); Skills.gain("find", 90.)
