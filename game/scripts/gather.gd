class_name Gather extends Node3D
## Woodcutting, mining and fishing: two tool variants each, all with their own motion, effects and world response.
var world: World
var pl: Player
const TOOLS := {
	"axe": [{id = "axe_iron", name = "Woodsman's Axe", rate = 1.05, hits = 5, col = Color(1, .75, .45)}, {id = "axe_star", name = "Starlit Labrys", rate = 1.55, hits = 3, col = Color(.4, 1.5, 2.4)}],
	"pick": [{id = "pick_iron", name = "Iron Pickaxe", rate = 1.0, hits = 5, col = Color(1.6, 1.1, .5)}, {id = "pick_sonic", name = "Sonic Drill", rate = 1., hits = 1, col = Color(.4, 1.7, 2.2)}],
	"rod": [{id = "rod_willow", name = "Willow Rod", rate = 1.1, hits = 1, col = Color(1, .9, .7)}, {id = "rod_neon", name = "Neon Lure Rod", rate = 1.4, hits = 1, col = Color(2.6, .5, 1.8)}]}
var kind := ""
var variant := {"axe": 0, "pick": 0, "rod": 0}
var held: Node3D
var hand: BoneAttachment3D
var target := -1
var spot := -1
var state := ""
var t := 0.0
var hits := 0
var struck := false
var spots: Array = []
var line := MeshInstance3D.new()
var bob := MeshInstance3D.new()
var bobp := Vector3.ZERO
var wait := 0.0
var beam: GPUParticles3D
var bag := {}
signal prompt(t: String)
signal loot(t: String)
signal equipped(k: String, n: String)

func _ready() -> void:
	hand = BoneAttachment3D.new(); hand.bone_name = "hand_r"; pl.hero.sk.add_child(hand); add_child(line); line.mesh = ImmediateMesh.new(); line.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; var s := SphereMesh.new(); s.radius = .09; s.height = .18; s.radial_segments = 8; s.rings = 4; bob.mesh = s; var m := StandardMaterial3D.new(); m.albedo_color = Color(.95, .2, .12); m.emission_enabled = true; bob.material_override = m; bob.visible = false; add_child(bob); _spots()

func _spots() -> void:
	var r := RandomNumberGenerator.new(); r.seed = 4; var c: Array = []
	for i in 7: c.append([Vector2(-90, -390), TAU * i / 7. + .5, 230.])
	for i in 5: c.append([Vector2(-1180, 640), TAU * i / 5. + 1.1, 170.])
	for p in [Vector2(110, -60), Vector2(130, 40), Vector2(140, 170), Vector2(90, 300), Vector2(-30, 480), Vector2(-60, 700), Vector2(40, 920), Vector2(1230, 300), Vector2(1230, 480), Vector2(1230, 660), Vector2(1230, 840)]: for s in [0., PI]: c.append([p, s, 80.])
	for q in [[-4736, -1017, 7.34], [-4264, -729, 3.34], [-4504, 552, 3.84], [-4672, 637, 4.24], [-5301, 1439, 4.54], [-4961, -1092, 3.54], [-7709, 568, 5.34], [-6519, 1453, 4.24]]: c.append([Vector2(q[0], q[1]), q[2], 110.]) # the second island: from out at sea, looking for its shore
	for q in c:
		# find a bank you can stand on with water deep enough within a cast of it; swing round the shore until there is one
		var o := Vector2.INF
		for j in 9:
			var an: float = q[1] + (.07 if q[2] > 100. else .12) * ceilf(j / 2.) * (1. if j % 2 else -1.); var d := Vector2(cos(an), sin(an)); var k := 2.
			while k < q[2] and world.height(q[0].x + d.x * k, q[0].y + d.y * k) < .35: k += 1.
			if k >= q[2] or world.height(q[0].x + d.x * (k + 3.), q[0].y + d.y * (k + 3.)) > 4.: continue
			for back in [7., 9., 11.]: if k > back and world.height(q[0].x + d.x * (k - back), q[0].y + d.y * (k - back)) < -.9: o = q[0] + d * (k - back); break
			if o != Vector2.INF: break
		if o == Vector2.INF: continue
		var n := Node3D.new(); n.position = Vector3(o.x, 0, o.y); add_child(n); n.visible = false; var fish: Array = []; var nm: String = ["fish_trout", "fish_koi", "fish_trout"][r.randi() % 3] if q[0].x < 900 else "fish_glow"; if q[0].x < -2048.: nm = "fish_vile"
		for i in 6: var f := MeshInstance3D.new(); f.mesh = world.load_asset(nm).mesh; f.scale = Vector3.ONE * r.randf_range(1.2, 2.); n.add_child(f); fish.append([f, r.randf() * TAU, r.randf_range(.6, 1.7), r.randf_range(.7, 1.4) * (1 if r.randf() < .5 else -1), r.randf_range(-.75, -.3)])
		spots.append({pos = n.position, node = n, fish = fish, name = nm, next = r.randf() * 5., cool = 0.})

func equip(k: String) -> void:
	if state != "": return
	if kind == k: variant[k] = 1 - variant[k]
	kind = k; _show_tool(); equipped.emit(k, TOOLS[k][variant[k]].name); Fx.sound(self, "whoosh", -16, 1.4)
func holster() -> void: kind = ""; if held: held.queue_free(); held = null
func _show_tool() -> void:
	if held: held.queue_free()
	held = MeshInstance3D.new(); held.mesh = world.load_asset(TOOLS[kind][variant[kind]].id).mesh; hand.add_child(held); held.position = Vector3(0, -.07, -.01); held.basis = Basis(Vector3.RIGHT, -PI / 2) * Basis(Vector3.UP, PI / 2 if kind == "axe" else 0.)

func def() -> Dictionary: return TOOLS[kind][variant[kind]]
func _unhandled_input(e: InputEvent) -> void:
	if Play.game and e is InputEventKey and e.pressed and not e.echo and not pl.ui_open:
		match e.physical_keycode:
			KEY_1: equip("axe")
			KEY_2: equip("pick")
			KEY_3: equip("rod")
			KEY_5: if state == "": holster()
			KEY_E: use()

func find() -> void:
	target = -1; spot = -1; if not Play.game: return
	var p := pl.global_position; var f := Vector3(-sin(pl.yaw), 0, -cos(pl.yaw)); target = world.nearest_gather(p, f)
	if target < 0 or kind == "rod":
		var bd := 15.
		for i in spots.size(): var d := Vector2(spots[i].pos.x - p.x, spots[i].pos.z - p.z).length(); if d < bd and spots[i].cool <= 0 and absf(p.y) < 7: bd = d; spot = i
		if spot >= 0: target = -1 # rod in hand: the water comes first

func use() -> void:
	if state == "wait": _reel(wait < 0.); return
	if state != "" or pl.swim: return
	if pl.mount != "": pl.set_mount("")
	find()
	if target >= 0:
		var need: String = "axe" if world.assets[world.inst_asset[target]].g == "wood" else "pick"
		if kind != need: kind = need; _show_tool(); equipped.emit(need, def().name)
		state = "approach"; pl.busy = true; hits = 0; t = 0.
	elif spot >= 0:
		if kind != "rod": kind = "rod"; _show_tool(); equipped.emit("rod", def().name)
		state = "cast"; pl.busy = true; t = 0.; struck = false

func tpos() -> Vector3: var o := target * 8; return Vector3(world.inst[o], world.inst[o + 1], world.inst[o + 2])
func cancel() -> void:
	state = ""; pl.busy = false; pl.tool_state = "hold" if kind != "" else ""; bob.visible = false; (line.mesh as ImmediateMesh).clear_surfaces()
	if beam: beam.emitting = false; var b := beam; beam = null; get_tree().create_timer(1.5).timeout.connect(b.queue_free)

func update(d: float) -> void:
	_fish(d); var moving := false
	for k in [KEY_W, KEY_S, KEY_SPACE]: if Input.is_physical_key_pressed(k): moving = true
	if state != "" and moving and not pl.ui_open: cancel()
	match state:
		"":
			pl.tool_state = "hold" if kind != "" and pl.mount == "" else ""
			if held: held.visible = pl.mount == ""
			find(); var s := ""
			if pl.mount == "" and not pl.swim:
				if target >= 0: var a: Dictionary = world.assets[world.inst_asset[target]]; s = "E   %s  %s" % (["Fell", _nice(a.name)] if a.g == "wood" else ["Mine", _nice(a.name)])
				elif spot >= 0: s = "E   Cast into the shoal"
			prompt.emit(s)
		"approach":
			prompt.emit(""); var o := tpos(); var a: Dictionary = world.assets[world.inst_asset[target]]; var v := Vector3(o.x - pl.global_position.x, 0, o.z - pl.global_position.z); var st: float = (a.r + 1.0 if a.r > 0 else 1.75) * world.inst[target * 8 + 7] ** .5; pl.yaw = lerp_angle(pl.yaw, atan2(-v.x, -v.z), 1. - exp(-d * 10.)); t += d
			if v.length() > st and t < 1.6: pl.busy = false; pl.auto_in = Vector2(0, .75 * clampf((v.length() - st) * 2., .3, 1))
			else: pl.auto_in = Vector2.ZERO; pl.busy = true; state = "work"; t = 0.; struck = false
		"work":
			prompt.emit("Move to stop"); var df := def(); var wood := kind == "axe"
			if df.id == "pick_sonic": _drill(d); return
			t += d * df.rate * Trade.edge(kind); pl.tool_state = "chop" if wood else "mine"; pl.tool_phase = t
			if t > .53 and not struck: struck = true; _impact(df, wood)
			if t >= 1.: t = 0.; struck = false; if hits >= df.hits: _finish(wood)
		"cast":
			t += d * def().rate * Trade.edge("rod"); pl.tool_state = "cast"; pl.tool_phase = t; var sp: Vector3 = spots[spot].pos; var v := sp - pl.global_position; pl.yaw = lerp_angle(pl.yaw, atan2(-v.x, -v.z), 1. - exp(-d * 9.)); prompt.emit("")
			if t > .52 and not struck: struck = true; Fx.sound(self, "cast", -4); bob.visible = true; bob.material_override.emission = Color(1, .2, .7) if variant.rod == 1 else Color.BLACK; bob.material_override.emission_energy_multiplier = 5.
			if struck: var u := clampf((t - .52) / .48, 0, 1); bobp = _tip().lerp(sp, u) + Vector3.UP * sin(u * PI) * 2.6; bob.position = bobp; _line()
			if t >= 1.: state = "wait"; wait = randf_range(1.8, 4.5) / def().rate / Trade.edge("rod") / (1. + .01 * Skills.up("fish")); t = 0.; bobp = sp; _splash(sp, .6)
		"wait":
			wait -= d; t += d; pl.tool_state = "fish"; var bite := wait < 0.; var y := sin(t * 2.2) * .03 - (.13 + .07 * sin(t * 30.) if bite else 0.); bob.position = bobp + Vector3(sin(t * .8) * .1, y, 0); _line(); prompt.emit("E   Hook it!" if bite else "Waiting for a bite...")
			if bite and fmod(t, .3) < d: _splash(bobp, .35)
			if wait < -2.6: _reel(false)
		"reel":
			t += d; pl.tool_state = "reel" if t < 1.2 else "hold"; prompt.emit(""); if t < .6: bob.position = bobp + Vector3(sin(t * 25.) * .3, -.05, cos(t * 19.) * .3); _line()
			else: bob.visible = false; (line.mesh as ImmediateMesh).clear_surfaces()
			if t > 1.9: cancel()

const KIND := {"oak": "Oak", "maple": "Ember Maple", "birch": "Birch", "pine": "Pine", "fig": "Strangler Fig", "kapok": "Kapok", "gnarltree": "Gnarlwood"}
const OWN := {violet = "Windswept Lilac", ochre = "Stacktree", salt = "Salt Tree", frost = "Icicle Willow", dusk = "Lantern Mangrove", wraith = "Ribwood", ember = "Emberwood", cinder = "Chimney Cactus", glimmer = "Prismtree", halcyon = "Parasol Pine", titan = "Grandfather Tree", hollow = "Bell Tree", fen = "Moss Cypress", mother = "Kite Tree", golden = "Split Elm", thorn = "Claw Fir", bell = "Lee Ash", high = "Bristlecone", storm = "Scarred Pine", fjord = "Beard Spruce", silver = "Paper Birch", copper = "Wrung Juniper", bone = "Bone Acacia", lion = "Baobab", amber = "Elder Maple", blossom = "Propped Cherry", crown = "Crown Oak", iron = "Rag Thorn", jade = "Strangler", grey = "Drowned Alder", fold = "Hollow Yew", last = "Shelf Cedar"}
func _nice(s: String) -> String: return OWN[s.get_slice("_", 1)] if s.begins_with("fl_") else {"oak_d": "Field Oak", "pine_f": "Old Pine", "pine_g": "Young Pine", "oak_a": "Oak", "oak_b": "Old Oak", "maple": "Ember Maple", "birch": "Birch", "blossom": "Blossom Tree", "pine_a": "Pine", "pine_b": "Tall Pine", "pine_c": "Young Pine", "palm_a": "Palm", "palm_b": "Tall Palm", "deadtree": "Deadwood", "ore_gold": "Sunvein Ore", "ore_azure": "Azure Geode", "ore_ember": "Ember Geode", "fish_trout": "Brook Trout", "fish_koi": "Lantern Koi", "fish_glow": "Canal Glowfin", "fish_vile": "Blind Vilefin", "ore_fel": "Riftglass", "ore_heart": "Kiln Heartstone"}.get(s, KIND.get(s.get_slice("_", 0), s))
func _mk(id: int, only := "") -> Node3D:
	var n := MeshInstance3D.new(); n.mesh = world.lib[world.assets[world.inst_asset[id]].name].mesh; add_child(n); n.global_transform = world.xform(id); return n

func _impact(df: Dictionary, wood: bool) -> void:
	hits += 1; var o := tpos(); var v := (pl.global_position - o) * Vector3(1, 0, 1); var a: Dictionary = world.assets[world.inst_asset[target]]; var s := world.inst[target * 8 + 7]; var at: Vector3 = o + v.normalized() * (a.r if a.r > 0 else .8) * s + Vector3.UP * (1.15 if wood else .75); at.y = pl.global_position.y + (1.2 if wood else .7); var star: bool = df.id == "axe_star"; pl.shake = .5
	Fx.sound(self, "chop" if wood else "mine", 0, randf_range(.85, 1.15) * (1.25 if star else 1.), at)
	if wood:
		Fx.burst(self, at, {n = 16, kind = "chip", col = Color(.80, .58, .34), size = .13, speed = 5.5, spread = 42., dir = (v.normalized() + Vector3.UP * .7).normalized(), life = 1.1, grow = .8}); Fx.burst(self, o + Vector3.UP * 5. * s, {n = 26, kind = "leaf", col = _leafcol(a.name), size = .16, speed = 1.2, spread = 180., grav = Vector3(.4, -1.6, .2), damp = .6, life = 3.2, box = Vector3(2, 1.4, 2) * s, grow = .9})
		if star: Fx.burst(self, at, {n = 26, col = df.col, size = .15, speed = 6., spread = 70., dir = v.normalized(), grav = Vector3(0, -2, 0), life = .6, glow = true}); Fx.ring(self, at, Color(.4, 1.4, 2.2, .9), 1.5, .35); Fx.flash(self, at, Color(.4, .9, 1), 4., 7., .25)
		world.set_hidden(target, true); var n := _mk(target); var id := target; var bas := n.basis; var ax := v.normalized().cross(Vector3.UP); var tw := create_tween(); tw.tween_method(func(u: float): n.basis = Basis(ax, sin(u * 26.) * .022 * (1. - u)) * bas, 0., 1., .5); tw.tween_callback(func(): n.queue_free(); if not world.hidden.get("felled%d" % id, false): world.set_hidden(id, false))
	else:
		Fx.burst(self, at, {n = 14, kind = "chip", col = Color(.52, .48, .54), size = .12, speed = 5., spread = 50., dir = (v.normalized() + Vector3.UP).normalized(), life = 1., grow = .7}); Fx.burst(self, at, {n = 22, col = Color(3, 1.9, .7), size = .055, speed = 8., spread = 65., dir = (v.normalized() + Vector3.UP * .4).normalized(), life = .5, glow = true}); Fx.burst(self, at, {n = 7, col = Color(.6, .56, .6, .4), size = .8, speed = 1., spread = 90., grav = Vector3(0, .3, 0), life = 1., grow = 1.7}); Fx.flash(self, at, Color(1, .7, .35), 2.2, 4., .12)

func _leafcol(n: String) -> Color: return {"maple": Color(.72, .26, .08), "blossom": Color(.95, .55, .65), "birch": Color(.55, .55, .12)}.get(n.get_slice("_", 0), Color(.22, .38, .10))

func _drill(d: float) -> void:
	t += d * Trade.edge("pick"); pl.tool_state = "drill"; var o := tpos(); var v := (pl.global_position - o) * Vector3(1, 0, 1); var at: Vector3 = o + v.normalized() * .85 + Vector3.UP * .75; at.y = pl.global_position.y + .85; pl.shake = .22
	if beam == null: beam = Fx.burst(self, at, {n = 110, col = Color(.6, 2.2, 3.), col2 = Color(2.6, 1.2, .4, .8), size = .07, speed = 6.5, spread = 55., dir = (v.normalized() + Vector3.UP * .5).normalized(), grav = Vector3(0, -7, 0), life = .55, glow = true, loop = true})
	if fmod(t, .22) < d: Fx.ring(self, at, Color(.4, 1.5, 2.2, .8), 1.1, .4); Fx.flash(self, at, Color(.4, .9, 1.), 2., 6., .2); Fx.sound(self, "mine", -12, 1.9 + randf() * .3, at); Fx.burst(self, at, {n = 4, col = Color(.6, .56, .6, .35), size = .8, speed = 1.1, spread = 90., grav = Vector3(0, .5, 0), life = 1.1, grow = 1.8})
	if t > 2.1: hits = 1; _finish(false)

func _finish(wood: bool) -> void:
	var id := target; var a: Dictionary = world.assets[world.inst_asset[id]]; var o := tpos(); var s := world.inst[id * 8 + 7]; world.hidden["felled%d" % id] = true; world.set_hidden(id, true); world.refresh_cell(id); var nm := _nice(a.name); var got := 1 + int(Letters.gifts.has("orchard")) + int(randf() * 100. < Skills.up("wood" if wood else "ore")); bag[nm] = bag.get(nm, 0) + got; loot.emit(("+%d  %s log" if wood else "+%d  %s") % [got, nm]); Skills.gain("wood" if wood else "ore", 25. if wood else 32.)
	if wood:
		var n := _mk(id); var stump := MeshInstance3D.new(); stump.mesh = world.lib["stump"].mesh; add_child(stump); stump.global_position = o; stump.scale = Vector3.ONE * clampf(a.r * s * 2.2, .5, 1.5); n.global_position.y += .45
		var away := (o - pl.global_position) * Vector3(1, 0, 1); away = away.normalized().rotated(Vector3.UP, randf_range(-.5, .5)); var ax := Vector3.UP.cross(away).normalized(); var bas := n.basis; var len := 8. * s; var e := o + away * len; var lim := PI / 2 - atan2(world.height(e.x, e.z) + .5 - o.y, len); Fx.sound(self, "fall", 0, randf_range(.9, 1.1), o)
		var tw := create_tween(); tw.tween_method(func(u: float): n.basis = Basis(ax, u * lim) * bas, 0., 1., 1.75).set_trans(Tween.TRANS_QUART).set_ease(Tween.EASE_IN)
		tw.tween_callback(func(): pl.shake = 1.3; Fx.sound(self, "chop", 2, .5, o); for i in 4: var q := o + away * (2.5 + i * 2.) * s; q.y = world.height(q.x, q.z) + .3; Fx.burst(self, q, {n = 9, col = Color(.55, .49, .38, .45), size = 1.8, speed = 2.6, spread = 85., grav = Vector3(0, .3, 0), life = 1.6, grow = 1.8}); Fx.burst(self, q + Vector3.UP, {n = 22, kind = "leaf", col = _leafcol(a.name), size = .18, speed = 4., spread = 75., grav = Vector3(0, -3, 0), damp = 1., life = 2.6, grow = .9}))
		tw.tween_method(func(u: float): n.basis = Basis(ax, lim * (1. - .035 * absf(sin(u * PI * 2)) * (1. - u))) * bas, 0., 1., .6); tw.tween_interval(5.); tw.tween_property(n, "position:y", n.position.y - 3.5, 2.5); tw.tween_callback(n.queue_free); _regrow(id, stump)
	else:
		var c: Color = {"ore_azure": Color(.4, 1.6, 2.6), "ore_ember": Color(2.8, .9, .3), "ore_fel": Color(.8, 2.8, .4), "ore_heart": Color(3., 1.6, .4)}.get(a.name, Color(2.4, 1.7, .6)); Fx.sound(self, "mine", 3, .6, o); Fx.flash(self, o + Vector3.UP, c, 6., 10., .4); pl.shake = 1.
		Fx.burst(self, o + Vector3.UP * .7, {n = 40, col = c, size = .16, speed = 7., spread = 80., life = 1.1, glow = true}); Fx.burst(self, o + Vector3.UP * .5, {n = 14, col = Color(.55, .52, .56, .5), size = 1.7, speed = 2.4, spread = 90., grav = Vector3(0, .4, 0), life = 1.5, grow = 1.9})
		for i in 9:
			var r := RigidBody3D.new(); var m := MeshInstance3D.new(); m.mesh = world.lib["rock_b"].mesh; var k := randf_range(.10, .24) * s; m.scale = Vector3.ONE * k; r.add_child(m); var cs := CollisionShape3D.new(); var sp := SphereShape3D.new(); sp.radius = k * .8; cs.shape = sp; r.add_child(cs); r.collision_layer = 2; r.collision_mask = 1; add_child(r); r.global_position = o + Vector3(randf() - .5, .5 + randf(), randf() - .5); r.linear_velocity = Vector3(randf() - .5, .9 + randf() * .5, randf() - .5) * 5.5; r.angular_velocity = Vector3(randf() - .5, randf() - .5, randf() - .5) * 14; var tw := r.create_tween(); tw.tween_interval(4. + randf()); tw.tween_property(m, "scale", Vector3.ONE * .001, .6); tw.tween_callback(r.queue_free)
		_regrow(id, null)
	cancel()

func _regrow(id: int, stump: Node3D) -> void:
	get_tree().create_timer(120. * (1. - .01 * Skills.up("mend"))).timeout.connect(func(): world.hidden.erase("felled%d" % id); world.set_hidden(id, false); world.refresh_cell(id); if stump: stump.queue_free())

func _tip() -> Vector3: return held.to_global(Vector3(0, 1.9 if variant.rod == 0 else 2.2, -.1)) if held else pl.global_position
func _line() -> void:
	var im := line.mesh as ImmediateMesh; im.clear_surfaces(); var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color(.9, .9, .9) if variant.rod == 0 else Color(3, .6, 2.2); im.surface_begin(Mesh.PRIMITIVE_LINE_STRIP, m); var a := _tip(); var b := bob.position; var sag := 1.2 if state == "wait" and wait > 0 else .15
	for i in 15: var u := i / 14.; im.surface_add_vertex(a.lerp(b, u) - Vector3.UP * sin(u * PI) * sag * (a.distance_to(b) * .06))
	im.surface_end()
func _splash(p: Vector3, k: float) -> void: Fx.burst(self, p, {n = int(26 * k) + 5, col = Color(.85, .95, 1, .8), size = .10, speed = 4.5 * k + 1., spread = 32., life = .8, kind = "hard"}); Fx.ring(self, p + Vector3.UP * .03, Color(.85, .95, 1, .55), 1.8 * k + .5, .9); Fx.sound(self, "splash", -12 + 10 * k, 1.3 - k * .3, p)
func _reel(ok: bool) -> void:
	state = "reel"; t = 0.; _splash(bobp, 1. if ok else .4)
	if ok:
		var s: Dictionary = spots[spot]; var f := MeshInstance3D.new(); f.mesh = world.lib[s.name].mesh; f.scale = Vector3.ONE * 1.9; add_child(f); var a := bobp; var tw := create_tween(); var nm: String = s.get("call", _nice(s.name)); if variant.rod == 1: Fx.burst(self, bobp, {n = 30, col = Color(2.6, .5, 1.8), size = .14, speed = 5., spread = 60., life = .9, glow = true})
		tw.tween_method(func(u: float): var e := pl.global_position + Vector3.UP * 1.3; f.position = a.lerp(e, u) + Vector3.UP * sin(u * PI) * 3.2; f.rotation = Vector3(u * 7., u * 4., sin(u * 30.) * .5), 0., 1., 1.15); tw.tween_callback(func(): f.queue_free(); var got := 1 + int(Letters.gifts.has("orchard")); bag[nm] = bag.get(nm, 0) + got; loot.emit("+%d  %s" % [got, nm]); Skills.gain("fish", 30.); Fx.sound(self, "pick", -6)); s.cool = 5.
	else: loot.emit("It got away...")

## one shoal that goes about with you in the wide world, in whatever water is close by
var roam := -1
var look_in := 0.
const HERE := {"Highwinter": ["fish_trout", "Ice Char"], "Frostmarch": ["fish_trout", "Ice Char"], "Duskmire": ["fish_glow", "Lantern Eel"], "Glimmerdeep": ["fish_glow", "Hum-minnow"], "Mossgrave Fen": ["fish_vile", "Fen Gulper"], "Wraithwood": ["fish_vile", "Pale Gulper"], "Blossom Vale": ["fish_koi", "Petal Koi"], "Jadewater": ["fish_koi", "Jade Koi"], "Emberfall": ["fish_vile", "Cinderfin"], "Cinder Barrens": ["fish_vile", "Cinderfin"], "Halcyon Shore": ["fish_koi", "Sunny Wrasse"], "The Islands": ["fish_koi", "Sunny Wrasse"]}
func _roam(p: Vector3) -> void:
	var a := world.land.away(p.x, p.z)
	if roam >= 0:
		var s: Dictionary = spots[roam]; if a and p.distance_squared_to(s.pos) < 45. * 45.: return
		if state in ["cast", "wait", "reel"]: return
		s.pos = Vector3(0, -900, 0); s.node.visible = false
	if not a or p.y > 9.: return
	for r: float in [9., 12., 16., 22.]: for i in 12:
		var an := pl.yaw + (i + 1) / 2 * (1 if i & 1 else -1) * TAU / 12.; var q := p + Vector3(-sin(an), 0, -cos(an)) * r
		if world.height(q.x, q.z) > -1.: continue
		var o: Array = HERE.get(main_region.call(), ["fish_trout", "Brook Trout"] if randf() < .6 else ["fish_koi", "Lantern Koi"])
		if roam < 0:
			var n := Node3D.new(); add_child(n); var fish: Array = []; for k in 6: var f := MeshInstance3D.new(); f.scale = Vector3.ONE * randf_range(1.2, 2.); n.add_child(f); fish.append([f, randf() * TAU, randf_range(.6, 1.7), randf_range(.7, 1.4) * (1 if randf() < .5 else -1), -randf_range(.25, .6)])
			roam = spots.size(); spots.append({pos = q, node = n, fish = fish, name = o[0], next = 1., cool = 0.})
		var s: Dictionary = spots[roam]; s.pos = Vector3(q.x, 0, q.z); s.node.position = s.pos; s.name = o[0]; s.call = o[1]; s.cool = 0.; for f in s.fish: f[0].mesh = world.load_asset(o[0]).mesh
		return
var main_region := func() -> String: return ""
func _fish(d: float) -> void:
	look_in -= d; if look_in < 0.: look_in = .7; _roam(pl.global_position)
	var p := pl.global_position; var tm := Time.get_ticks_msec() * .001
	for s in spots:
		s.cool = maxf(0, s.cool - d); var near: bool = p.distance_squared_to(s.pos) < 90. * 90.; s.node.visible = near and s.cool <= 0
		if not near: continue
		for f in s.fish: var a: float = f[1] + tm * f[3]; var r: float = f[2] * (1. + .25 * sin(tm * .7 + f[1])); f[0].position = Vector3(cos(a) * r, f[4] + .06 * sin(tm + f[1]), sin(a) * r); f[0].rotation = Vector3(0, -a - (0. if f[3] < 0 else PI) + sin(tm * 9. + f[1]) * .14, 0)
		s.next -= d
		if s.next < 0: s.next = randf_range(1.6, 5.); var q: Vector3 = s.pos + Vector3(randf() - .5, .03, randf() - .5) * 2.4; q.y = .05; Fx.ring(self, q, Color(.9, .97, 1, .5), 1.3, 1.1); if randf() < .3: _splash(q, .3)
