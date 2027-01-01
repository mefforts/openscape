class_name Fray extends Node3D
## Fighting. About two in five of the places in the wide world have the Unlit standing round a dead waylamp; put them out and the lamp burns again, for good (user://lamps.cfg).
## 4 draws a blade (again for the next), a click strikes, Ctrl rolls, Q lets go of the light you have gathered.
const ARMS := [
	{id = "we_dawn", name = "Dawnblade", harm = 14., force = 9., col = Color(3.2, 2.3, 1.0), tip = 1.15, moves = [["cut", .46, .17, 2.1, 2.9, 1.], ["back", .44, .16, 2.1, 2.9, 1.], ["stab", .62, .24, 1.0, 3.7, 1.7]]},
	{id = "we_moon", name = "Moonhook", harm = 13., force = 12., col = Color(1.1, 2.0, 3.4), tip = 1.7, moves = [["cut", .68, .27, 2.7, 3.7, 1.], ["back", .66, .26, 2.7, 3.7, 1.], ["spin", .92, .34, TAU, 4.0, 1.5]]},
	{id = "we_bell", name = "Cracked Bell", harm = 31., force = 30., col = Color(3.4, 1.5, .5), tip = 1.4, moves = [["smash", .98, .46, 1.4, 3.2, 1.], ["back", .86, .36, 2.0, 3.2, .9], ["quake", 1.25, .60, TAU, 4.6, 1.5]]}]
const FOOT := {6: "at the foot of the Unmade Throne", 11: "before the Hall of the Everkiln", 12: "in Frostmarch, where the hut is lit", 13: "in Suncradle, where it is always noon", 14: "in Wraithwood, under Grandmother Root", 15: "on the Windmother Plateau, under the bell"} # the lamps the lords keep, by number in OLD
static func foot(n: int) -> String: return FOOT[n] if FOOT.has(n) else "at the foot of %s, where %s waits" % [Vistas.OF[Champs.key(n)][0], Champs.ALL[Champs.key(n)][0]]
const LIVES := { # who stands round the lamps of a country, and how hard they are
	"Goldenmere Downs": ["husk husk hound", 1.], "Bellwether Coast": ["husk reed husk", 1.], "Blossom Vale": ["reed reed husk", 1.], "Kingsfold": ["husk hound hound", 1.], "The Crownlands": ["husk mason husk", 1.5], "The Hollow Hills": ["hound hound reed", 1.5], "Ironmoor": ["mason husk mason", 3.], "Titan's Steps": ["mason mason reed", 3.5],
	"Highwinter": ["drift skate skate", 3.0], "Frostmarch": ["rime skate rime", 2.5], "Stormcrown": ["rime drift rime", 3.0], "Skerrow Fjords": ["rime rime skate", 2.0], "Silverbirk": ["skate reed rime", 1.5], "Saltglass Flats": ["mirage usher scarab", 2.0], "Ochre Reach": ["scarab usher scarab", 2.0], "Copperfall Canyons": ["plinth scarab usher", 2.5], "Bonewhite": ["usher plinth mirage", 3.0], "Suncradle": ["scarab usher mirage", 2.0], "Halcyon Shore": ["mirage scarab usher", 1.5], "Thornwick": ["bramble hound bramble", 2.0], "Amberwood": ["bramble wisp hound", 1.5], "Jadewater": ["bogback wisp wisp", 2.0], "Mossgrave Fen": ["bogback bramble wisp", 2.5], "Glimmerdeep": ["wisp wisp bramble", 2.5], "Duskmire": ["bramble wisp bogback", 3.0], "Wraithwood": ["bramble bramble wisp", 3.0], "Emberfall": ["cinder magma whirl", 3.0], "Cinder Barrens": ["magma cinder cinder", 3.5]}
## lamps on the first two islands: [where, whose country, who stands there, how hard]
const OLD := [[Vector2(-146, 137), "Hearthwood", "husk husk", .4],
	[Vector2(-4904, 250), "the Vilemarch", "imp gnasher imp imp", 1.2], [Vector2(-5417, 634), "the Vilemarch", "gnasher gnasher gazer", 1.4], [Vector2(-5344, 965), "the Vilemarch", "imp gazer imp gazer imp", 1.5],
	[Vector2(-5126, -1010), "the Vilemarch", "brute imp gnasher imp", 1.7], [Vector2(-5530, -1268), "the Vilemarch", "brute gazer brute", 1.9], [Vector2(-5844, 232), "the Unmade Throne", "tyrant", 1.8],
	[Vector2(-7434, 220), "the Everkiln", "cinder whirl cinder magma", 2.], [Vector2(-6730, 1050), "the Everkiln", "cinder cinder cinder", 1.8], [Vector2(-7404, 1010), "the Everkiln", "magma cinder magma", 2.2],
	[Vector2(-6604, -1190), "the Everkiln", "whirl cinder whirl", 2.], [Vector2(-7004, 620), "the Hall of the Everkiln", "kilnlord", 2.2],
	# the four lords of the wide world, each within sight of its country's landmark (level ground: --clear)
	[Vector2(91770, -197100), "Frostmarch", "winter", 1.9], [Vector2(-127160, 85500), "Suncradle", "sunken", 1.9], [Vector2(193740, 166230), "Wraithwood", "mother", 1.9], [Vector2(-40370, 184400), "Windmother Plateau", "toll", 1.9]]
static var lit := {} # squares whose lamp burns
static var felled := 0
var w: World
var main
var pl: Player
var camps := {} # square -> {mid, lamp, light, foes, body, omni}
var arm := -1 # which blade is in the hand, -1 none
var last_arm := 0
var held: MeshInstance3D
var hp := 100.
var wind := 100.
var glow := 0.
var calm := 9. # seconds since anything hurt us
var act: Array = [] # the blow we are in the middle of
var act_t := 0.
var act_n := 0
var act_d := 0.
var next := false
var landed := false
var roll := 0.
var roll_dir := Vector3.ZERO
var press := 9.
var moved := 0.
var lock = null # the one we keep our eye on
var slow := 0. # a blow dodged at the last moment: everybody else goes slowly for a little
var stop_t := 0. # the world holds its breath when a blow lands
var down := 0.
var trail: Array = []
var ribbon := MeshInstance3D.new()
var bolts := [] # arrows: [node, camp, where, speed, harm, seconds left]
var hud: Control
var show_ := 0.
var look := 0.
var words := [] # numbers rising from what was struck: [where, text, seconds, colour]
var hard := true
var keeper: Keeper # tonight's lamplighter, if he is anywhere near
var kt := 0.
var great: Foe # one of the masters, awake
var pit: Node3D # the place under the ground we are in, or the fortress (deep.gd, hold.gd)

func setup(m) -> void:
	main = m; w = m.world; pl = m.pl; ribbon.mesh = ImmediateMesh.new(); ribbon.top_level = true; ribbon.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; ribbon.custom_aabb = AABB(Vector3(-1e5, -1e4, -1e5), Vector3(2e5, 2e4, 2e5)); add_child(ribbon)
	var mt := StandardMaterial3D.new(); mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; mt.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; mt.vertex_color_use_as_albedo = true; mt.cull_mode = BaseMaterial3D.CULL_DISABLED; mt.disable_receive_shadows = true; ribbon.material_override = mt
	hud = Control.new(); hud.set_anchors_preset(Control.PRESET_FULL_RECT); hud.mouse_filter = Control.MOUSE_FILTER_IGNORE; m.ui.root.add_child(hud); hud.draw.connect(_draw_hud); hard = not Letters.quiet
	var c := ConfigFile.new(); if not Letters.quiet and c.load("user://lamps.cfg") == OK: lit = c.get_value("f", "lit", {}); felled = c.get_value("f", "felled", 0); last_arm = c.get_value("f", "arm", 0); Keeper.freed = c.get_value("f", "freed", false)
func save_() -> void:
	if Letters.quiet or main.tour.on: return
	var c := ConfigFile.new(); c.set_value("f", "lit", lit); c.set_value("f", "felled", felled); c.set_value("f", "arm", last_arm); c.set_value("f", "freed", Keeper.freed); c.save("user://lamps.cfg")

# ---- the camps
func barred() -> bool: return main.env.beyond.size() > 0 and pit == null # behind the lone doors nobody fights
func floor_(p: Vector3) -> float: return pit.ground(p.x, p.z, p.y) if pit else w.height(p.x, p.z)
func spot(mid: Vector2, x: float, z: float) -> Vector3: return Vector3(mid.x - w.land.org.x + x, 0, mid.y - w.land.org.y + z) # from a camp's own measure to where it is drawn
func ground(mid: Vector2, x: float, z: float) -> float:
	if pit: return pit.ground(mid.x - w.land.org.x + x, mid.y - w.land.org.y + z)
	return w.height(mid.x - w.land.org.x + x, mid.y - w.land.org.y + z)
func stands(k: Vector2i) -> bool: return Wilds.hs(k.x, k.y, 83) % 5 < 2
static func old(i: int) -> Vector2i: return Vector2i(1 << 22, i)
func pitch(k: Vector2i, true_: Vector2, zone: String, own := []) -> void:
	var mid := true_.round(); var best := Vector2(24, 0); var bs := 1e9
	for i in 16: # beside the place itself, on the flattest ground there
		var q := Vector2.from_angle(i * TAU / 16.) * (23. + 5. * (i % 3)); var y := ground(mid, q.x, q.y); var s := 0.; for j in 6: var e := Vector2.from_angle(j * TAU / 6.) * 6.; s += absf(ground(mid, q.x + e.x, q.y + e.y) - y)
		if y < 1.: s += 100.
		if s < bs: bs = s; best = q
	if own.size(): best = Vector2.ZERO # these are put where they are meant to be
	mid += best.round(); var c := {mid = mid, foes = [], node = Node3D.new(), lit = lit.has(k), key = k, zone = zone, woke = false}; add_child(c.node); var gy := ground(mid, 0, 0); c.y = gy; if c.lit: lit[k] = [mid.x, mid.y, gy]
	var lamp := Foe.model(w, "fo_lamp", Vector3(.8, 7., .8)); for n in 2: if lamp[n]: var mi := MeshInstance3D.new(); mi.mesh = lamp[n]; c.node.add_child(mi); if n: mi.visibility_range_end = 45.
	if ResourceLoader.exists("res://models/fo_lamp.glb"):
		var b := StaticBody3D.new(); for s in w.load_asset("fo_lamp").shapes: var cs := CollisionShape3D.new(); cs.shape = s; b.add_child(cs)
		c.node.add_child(b)
	var li := Foe.model(w, "fo_light", Vector3(1.2, .8, 1.2)); c.light = MeshInstance3D.new(); c.light.mesh = li[0]; c.node.add_child(c.light); c.light.visible = c.lit
	c.omni = OmniLight3D.new(); c.omni.position = Vector3(0, 5.8, 0); c.omni.omni_range = 26.; c.omni.light_color = Color(1., .78, .46); c.omni.light_energy = 5. if c.lit else 0.; c.node.add_child(c.omni)
	if not Play.game: c.lit = true; c.light.visible = true; c.omni.light_energy = 5. # nobody puts a lamp out
	if not c.lit or not Play.game and own.size() and Foe.KIND[String(own[2]).split(" ")[0]].has("boss"): # the great ones stand where they stood, and only turn their heads
		var L: Array = LIVES.get(zone, ["husk hound husk", 2.]) if own.is_empty() else [own[2], own[3]]; var who: PackedStringArray = L[0].split(" "); var h := Wilds.hs(k.x, k.y, 91); var n := 3 + h % 3 if own.is_empty() else who.size()
		for i in n:
			var a := i * TAU / n + (h >> 4 & 7) * .3; var r := 5. + (h >> (7 + i) & 3) * 1.6 + (5. if Foe.KIND[who[(i + (h >> 12)) % who.size()]].has("boss") else 0.); var x := cos(a) * r; var z := sin(a) * r; var f := Foe.new(); add_child(f); f.setup(self, who[(i + (h >> 12)) % who.size()], Vector3(x, ground(mid, x, z), z), h + i * 77, L[1]); c.foes.append(f)
	camps[k] = c; _put(c)
func strike_camp(k: Vector2i) -> void:
	var c: Dictionary = camps[k]; for f in c.foes: f.queue_free()
	c.node.queue_free(); camps.erase(k)
	for b in bolts.duplicate(): if b[1] == k: b[0].queue_free(); bolts.erase(b)
func _put(c: Dictionary) -> void:
	c.node.global_position = spot(c.mid, 0, 0) + Vector3.UP * c.y
	for f: Foe in c.foes: if f.state != "dead": f.global_position = spot(c.mid, f.at.x, f.at.z) + Vector3.UP * f.at.y; f.rotation.y = f.yaw
func _tend(p: Vector3) -> void:
	var o := w.land.org; var tx := p.x + o.x; var tz := p.z + o.y
	for k in camps.keys(): if not camps[k].has("pit") and ((camps[k].mid as Vector2).distance_to(Vector2(tx, tz)) > (1100. if k.x == 1 << 22 else 620.) or main.env.beyond.size()): strike_camp(k)
	if not hard or main.env.beyond.size() or w.land.wilds == null: return
	if not w.land.away(p.x, p.z):
		for i in OLD.size(): if not camps.has(old(i)) and (OLD[i][0] as Vector2).distance_to(Vector2(tx, tz)) < 420.: pitch(old(i), OLD[i][0], OLD[i][1], OLD[i])
		return
	for i in range(12, OLD.size()): if not camps.has(old(i)) and (OLD[i][0] as Vector2).distance_to(Vector2(tx, tz)) < 900. and ResourceLoader.exists("res://models/fo_%s_body.glb" % OLD[i][2] if OLD[i][2] != "toll" else "res://models/fo_toll_eye.glb"): pitch(old(i), OLD[i][0], OLD[i][1], OLD[i])
	for i: int in Vistas.near(tx, tz, 1100.): # and whoever stands alone at the foot of the great shapes
		var v: Array = Vistas.at[i]; if v.size() < 8: continue
		var n := Champs.FIRST + int(v[0]); var vk: String = Vistas.KEY[int(v[0])]; if camps.has(old(n)) or not Champs.made(vk) or Vector2(v[6], v[7]).distance_to(Vector2(tx, tz)) > 700.: continue
		pitch(old(n), Vector2(v[6], v[7]), w.land.zones[int(v[0])].name, [0, 0, vk, 2.1])
	for k in w.land.wilds.sites:
		var s: Array = w.land.wilds.sites[k]; if s.is_empty() or camps.has(k) or not stands(k) or (s[4] as Vector2).distance_to(Vector2(tx, tz)) > 480.: continue
		var z := w.land.zone_at(s[4].x - o.x, s[4].y - o.y); pitch(k, s[4], w.land.zones[z].name if z >= 0 else "")

func _night(d: float, p: Vector3) -> void: # the lamplighter comes out when it is dark, on the longest road near you
	if keeper:
		keeper.update(d, p); if keeper == null: return
		var l := keeper.global_position.distance_to(p); if not main.tour.on and (l > 2600. or main.env.beyond.size() or keeper.state == "rounds" and w.night < .3 and l > 160.): keeper.queue_free(); keeper = null
		return
	kt -= d; if kt > 0. or not hard or w.night < .6 or main.env.beyond.size() or not w.land.away(p.x, p.z): return
	kt = 5.; walk(p, 420.)
func walk(p: Vector3, off: float) -> void: # sets him walking, about so far from here
	var P := w.land.ways.pts; var o := w.land.org; var me := Vector2(p.x + o.x, p.z + o.y); var best := PackedVector2Array(); var bh := PackedFloat32Array(); var bl := 1e9; var bs := 0.
	for q: int in w.land.ways.pieces(me.x, me.y, off + 500.):
		var a := w.land.ways.piece[q * 2]; var n := w.land.ways.piece[q * 2 + 1]; if n < 20: continue
		var H := PackedFloat32Array(); var L := PackedVector2Array(); var near := 1e9; var ns := 0.; var acc := 0.
		for i in n: # points twenty-four metres apart
			var c := Vector2(P[(a + i) * 4], P[(a + i) * 4 + 2]); if i == 0: L.append(c); H.append(P[(a + i) * 4 + 1]); continue
			var b := L[L.size() - 1]; while b.distance_to(c) >= 24.: b = b.move_toward(c, 24.); L.append(b); H.append(P[(a + i) * 4 + 1]); var e := absf(b.distance_to(me) - off); if e < near: near = e; ns = (L.size() - 1) * 24.
		if L.size() > 12 and near < bl: bl = near; best = L; bh = H; bs = ns
	if best.size() and bl < 400.: keeper = Keeper.new(); add_child(keeper); keeper.setup(self, best, bh, bs)
func all() -> Array: # everything a blade can find: [its camp or null, it]
	var out := []; for k in camps: for f in camps[k].foes: if f.state != "dead": out.append([k, f])
	if keeper and keeper.state != "peace" and not Keeper.freed: out.append([null, keeper])
	return out

# ---- what they do
func _live(c: Dictionary, f: Foe, d: float, p: Vector3) -> void:
	if f.state == "dead": return
	if pit is Hold: pit.ask(c, f)
	if f.D.has("more") and not f.turned and f.hp < f.full * .5 and f.state in ["hunt", "rest"]: _turn(f, p)
	f.t += d; f.white = maxf(f.white - d * 7., 0.); f.seen = maxf(f.seen - d, 0.); var me := spot(c.mid, f.at.x, f.at.z) + Vector3.UP * f.at.y; var to := p - me; var dist := Vector2(to.x, to.z).length(); var dir := Vector3(to.x, 0, to.z).normalized(); var want := Vector3.ZERO; var sp := 0.; var face := f.yaw
	var can := down <= 0. and absf(to.y + f.aloft()) < (16. if f.D.keep > 0. else 5. if not f.D.has("boss") else 11.) and (not pl.cam_free or bot > 0.) and Vector2(f.at.x - f.home.x, f.at.z - f.home.z).length() < 46.
	match f.state:
		"idle":
			if f.t > 4. + f.ph: f.state = "walk"; f.t = 0.; var a := f.rng.randf() * TAU; f.goal = f.home + Vector3(cos(a), 0, sin(a)) * f.rng.randf_range(.5, 4.)
		"walk":
			want = f.goal - f.at; want.y = 0.; sp = f.D.walk; if want.length() < .5 or f.t > 6.: f.state = "idle"; f.t = f.rng.randf() * 2.
		"hunt":
			var keep: float = f.D.keep; var reach: float = f.mv_reach(); face = atan2(dir.x, dir.z); sp = f.D.run
			if not can and f.seen <= 0.:
				want = f.home - f.at; if want.length() < 1.: f.state = "idle"; f.hp = f.full
			elif keep > 0. and dist < keep * .55: want = -dir * 5. + Vector3(dir.z, 0, -dir.x) * f.side * 3.; sp = f.D.walk * 1.3
			elif dist > (keep if keep > 0. else reach * .72) * 1.25: want = dir * 5.
			elif f.t > f.wait and busy_ < (2 if c.foes.size() < 4 or pit else 3) and can: f.mv = f.D.moves[f.rng.randi() % f.D.moves.size()]; f.state = "wind"; f.t = 0.; f.hit = false; busy_ += 1; f.from = f.at; f.aim = p + Vector3.UP; Fx.sound(self, "growl" if f.fam == "hound" else "low", -9. if not f.D.has("boss") else 2., {husk = 1.5, mason = .8, reed = 1.9, hound = 1.3, glare = 2.4, foreman = .5, digger = .45, first = .4, cantor = .42, hours = .8, gardener = .5, imp = 2.6, gnasher = 1.1, brute = .75, gazer = 2.1, tyrant = .4, cinder = 1.8, magma = .65, whirl = 2.8, kilnlord = .35, rime = 1.35, drift = .7, skate = 1.6, usher = 1.7, plinth = .65, scarab = 1.5, mirage = 2.6, bramble = 1.2, bogback = .6, wisp = 2.9, winter = .32, sunken = .42, mother = .38, toll = .5}.get(f.kind, 1.), me); if f.D.has("boss") and f.mv[0] == "slam": _ring(me - Vector3.UP * f.aloft(), f.mv[4], f.mv[1] + .1)
			else: want = Vector3(dir.z, 0, -dir.x) * f.side * 4. + dir * ((dist - maxf(keep, reach * .8)) * .8); sp = f.D.walk; if fmod(f.t, 3.1) < d: f.side = -f.side
		"wind":
			busy_ += 1; if f.t < f.mv[1] * .78: face = atan2(dir.x, dir.z); f.aim = p + Vector3.UP * 1.1 + pl.velocity * (dist / 27. if f.fam == "reed" else 0.)
			if f.fam == "glare" and f.mv[0] == "beam": _line(f, .012 + .02 * f.t, Color(1., .25, .18, .55))
			if f.t >= f.mv[1]: f.state = "blow"; f.t = 0.; f.from = f.at; f.leap = clampf(Vector2(f.aim.x - me.x, f.aim.z - me.z).length(), 4., f.D.get("jump", 5.2)); Fx.sound(self, "whoosh", -7., .8 if f.fam == "mason" else 1.15, me); _loose(c, f, me)
		"blow":
			busy_ += 1; var u: float = f.t / f.mv[2]
			if f.mv[0] == "leap":
				var fw := Vector3(sin(f.yaw), 0, cos(f.yaw)); var jp: float = f.leap if f.D.has("boss") else 5.2; var to_ := f.from + fw * minf(jp, jp * u); if pit == null or not pit.wall(me, spot(c.mid, to_.x, to_.z) + Vector3.UP * me.y, f.D.r): f.at = Vector3(to_.x, f.at.y, to_.z)
				f.lift = sin(clampf(u, 0., 1.) * PI) * (1. if jp < 6. else 2.4)
			if not f.hit and f.mv[0] in ["over", "sweep", "slam", "leap"] and (u > .45 if f.mv[0] != "leap" else u > .12 and u < .68):
				var re: float = f.mv[4] if f.mv[0] != "leap" else 1.5 * minf(f.D.get("big", 1.), 2.7); var off := absf(wrapf(atan2(to.x, to.z) - f.yaw, -PI, PI))
				if dist < re + .35 and off < f.mv[5] * .5 + .15 or dist < f.D.r + .4: if absf(to.y + (f.hover() + _heave(f, d) if f.D.has("boss") else 0.)) < ((2.4 if f.mv[0] != "slam" else .8) if not f.D.has("boss") else 2.8 if f.mv[0] != "slam" else 1.): f.hit = true; hurt(f.mv[6] * f.hard, dir * (7. if f.fam == "mason" else 4.), f)
			if f.t >= f.mv[2]:
				if f.mv[0] == "slam": var q: Vector3 = me - Vector3.UP * (f.D.h * .48 if f.aloft() > 0. else 0.) + Vector3(sin(f.yaw), 0, cos(f.yaw)) * 1.6; Fx.ring(self, q + Vector3.UP * .15, Color(1., .75, .4, .9), 5.4 if not f.D.has("boss") else f.mv[4], .5); Fx.burst(self, q, {n = 34 if not f.D.has("boss") else 70, col = Color(.55, .49, .40, .5), size = 1.5, speed = 6., spread = 85., grav = Vector3(0, .3, 0), life = 1., grow = 1.7}); Fx.sound(self, "stomp", -3., 1., q); pl.shake = maxf(pl.shake, .9 - dist * .04)
				f.state = "rest"; f.t = 0.; f.lift = 0.
		"rest": if f.t > f.mv[3]: f.state = "hunt"; f.t = 0.; f.mv = []; f.wait = f.rng.randf_range(.5, 1.7); f._dark()
		"reel": if f.t > (1.35 if not f.D.has("boss") else 1.8): f.state = "hunt"; f.t = 0.; f.wait = .35
	if Play.game and f.state in ["idle", "walk"] and can and dist < (17. if absf(wrapf(atan2(to.x, to.z) - f.yaw, -PI, PI)) < 1.3 else 8.) * (1. if not f.D.has("boss") else 1.7 if not pit is Hold else .85) and absf(to.y) < 12. and (not pit is Hold or pit.sees(me, p)): _wake(c)
	if want.length() > .4 and sp > 0.:
		var go := want.normalized(); var nx := f.at + go * sp * d; for g: Foe in c.foes: # room for one another
			if g != f and g.state != "dead": var a := nx - g.at; a.y = 0.; var gap: float = f.D.r + g.D.r + .5; if a.length() < gap and a.length() > .01: nx += a.normalized() * (gap - a.length()) * minf(d * 6., 1.)
		if dist < f.D.r + .75 and go.dot(dir) > 0.: nx = f.at
		if pit and pit.wall(me, spot(c.mid, nx.x, nx.z) + Vector3.UP * me.y, f.D.r): nx = f.at; f.side = -f.side if f.rng.randf() < .1 else f.side
		if ground(c.mid, nx.x, nx.z) > -.4 or f.fam == "glare" and pit == null: f.at = nx
		if f.state == "walk": face = atan2(go.x, go.z)
	if pit: pit.keep(f)
	f.go = lerpf(f.go, minf(sp / f.D.run, 1.) if want.length() > .4 else 0., 1. - exp(-d * 7.)); f.yaw = lerp_angle(f.yaw, face, 1. - exp(-d * (7. if f.state != "wind" else 5.)))
	var gy := ground(c.mid, f.at.x, f.at.z) + f.lift + _heave(f, d) + (f.hover() + .4 * sin(f.home.x + Time.get_ticks_msec() * .0009) if f.fam == "glare" else 0.); f.at.y = lerpf(f.at.y, gy, 1. - exp(-d * (14. if f.fam != "glare" else 3. if f.state != "blow" else 26.))) if f.lift == 0. else gy
	f.global_position = spot(c.mid, f.at.x, f.at.z) + Vector3.UP * f.at.y; f.rotation.y = f.yaw; var near := me.distance_squared_to(pl.cam.global_position) < (70. * 70. if not f.D.has("boss") else 190. * 190.)
	if f.far.visible == near: f.far.visible = not near; for n in f.part: f.part[n].visible = near
	if near: f.pose(d, p + Vector3.UP * 1.3)
func _turn(f: Foe, p: Vector3) -> void: # half his strength is gone, and he stops holding back
	f.turned = true; f.D = f.D.duplicate(); f.D.moves = f.D.more + f.D.moves; f.D.run *= 1.22; f.poise = f.D.poise * 1.5; f.state = "rest"; f.t = 0.; f.mv = ["slam", 1., .1, 1.5, 0., 0., 0.]; var m := f.middle(); var c: Color = f.D.col
	Fx.sound(self, "low", 4., .7, m); Fx.sound(self, "relit", -3., .55, m); pl.shake = maxf(pl.shake, 1.2); Fx.flash(self, m, c, 16., 30., .9); for i in 3: Fx.ring(self, f.global_position + Vector3.UP * (.3 + i * f.D.h * .3), Color(c.r * 3., c.g * 3., c.b * 3., .8), f.D.h * (2.6 - i * .5), .7)
	Fx.burst(self, m, {n = 90, col = Color(c.r * 4., c.g * 4., c.b * 4.), size = .14, speed = 9., spread = 180., life = 1.2, glow = true}); var v := p - f.global_position; v.y = 0.; if v.length() < f.D.h * 1.6: pl.push += v.normalized() * 11.
	for n in f.get_children(): if n is OmniLight3D: n.light_energy *= 1.8
	main.ui.say(f.D.name + " stops holding back")
func _heave(f: Foe, _d: float) -> float: # the great bell goes up, and comes down
	if f.fam != "glare" or not f.D.has("boss") or f.mv.is_empty() or f.mv[0] != "slam": return 0.
	return 5. * smoothstep(0., 1., f.t / f.mv[1]) if f.state == "wind" else -f.D.h * .06 if f.state == "blow" else -f.D.h * .06 * (1. - smoothstep(.4, 1., f.t / f.mv[3])) if f.state == "rest" else 0.
var busy_ := 0
func _ring(q: Vector3, r: float, secs: float) -> void: # where not to be
	var m := MeshInstance3D.new(); var to := TorusMesh.new(); to.outer_radius = r; to.inner_radius = r - .3; to.rings = 48; to.ring_segments = 4; m.mesh = to; var mt := StandardMaterial3D.new(); mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; mt.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; mt.albedo_color = Color(2.6, .8, .25, .8); m.material_override = mt; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(m); m.global_position = q + Vector3.UP * .12; m.scale = Vector3(.2, .3, .2); var t := create_tween(); t.tween_property(m, "scale", Vector3(1, .3, 1), secs * .8); t.tween_interval(secs * .2); t.tween_callback(m.queue_free)
func _wake(c: Dictionary) -> void:
	for f: Foe in c.foes: if f.state in ["idle", "walk"]: f.state = "hunt"; f.t = 0.; f.wait = f.rng.randf_range(.3, 1.6); f.seen = 5.
	if not c.woke: c.woke = true; Fx.sound(self, "wake", -5.); if arm < 0 and pl.mount == "": main.ui.say("They have seen you.   4 draws a blade")
func _line(f: Foe, wide: float, col: Color) -> void: # the glare lets you see where it is going to look
	if f.beam == null: f.beam = MeshInstance3D.new(); var cy := CylinderMesh.new(); cy.top_radius = 1.; cy.bottom_radius = 1.; cy.height = 1.; cy.radial_segments = 6; cy.rings = 1; f.beam.mesh = cy; f.beam.top_level = true; f.beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; f.beam.material_override = m; add_child(f.beam)
	var a := f.global_position; var b := f.aim; var v := (b - a).normalized(); b += v * 6.; var y := (b - a).normalized(); var x := y.cross(Vector3.UP if absf(y.y) < .95 else Vector3.RIGHT).normalized(); f.beam.global_transform = Transform3D(Basis(x * wide, y * a.distance_to(b), x.cross(y) * wide), (a + b) * .5); (f.beam.material_override as StandardMaterial3D).albedo_color = col
func _loose(c: Dictionary, f: Foe, me: Vector3) -> void:
	if f.fam == "glare" and f.mv[0] != "beam": return
	if f.fam == "glare":
		_line(f, .16, Color(4., 1.6, .8, 1.)); var a := f.global_position; var v := (f.aim - a).normalized(); var q := pl.global_position + Vector3.UP * .9 - a; var off := (q - v * q.dot(v)).length(); Fx.flash(self, f.aim, Color(1., .5, .3), 4., 7., .3); Fx.burst(self, f.aim, {n = 20, col = Color(4., 1.6, .7), size = .12, speed = 5., spread = 90., life = .5, glow = true}); Fx.sound(self, "blink", -6., 1.7, me)
		if off < .75 and q.dot(v) > 0.: hurt(f.mv[6] * f.hard, Vector3(v.x, 0, v.z) * 4., f)
		get_tree().create_timer(.14).timeout.connect(func(): if is_instance_valid(f): f._dark())
	elif f.fam == "reed":
		var n := MeshInstance3D.new(); n.mesh = Foe.model(w, "fo_bolt_arrow" if f.kind == "bolt" else "fo_reed_arrow", Vector3(.06, .06, 1.1))[0]; add_child(n); var a := Vector3(f.at.x, f.at.y + 1.9, f.at.z) + Vector3(sin(f.yaw), 0, cos(f.yaw)) * .7; var o := spot(c.mid, 0, 0); var v := ((f.aim - o) - a); var T := v.length() / 27.; v = v / maxf(T, .1) + Vector3.UP * 4.9 * T; bolts.append([n, c.key, a, v, f.mv[6] * f.hard, 3.])
func _fly(d: float, p: Vector3) -> void:
	for b in bolts.duplicate():
		if not camps.has(b[1]): b[0].queue_free(); bolts.erase(b); continue
		var o := spot(camps[b[1]].mid, 0, 0); b[5] -= d; if b[3] != Vector3.ZERO: b[3].y -= 9.8 * d; b[2] += b[3] * d
		var g: Vector3 = o + b[2]; if pit is Hold and b[3] != Vector3.ZERO and pit.shut(b[0].global_position, g): b[3] = Vector3.ZERO; b[5] = 4.; b[2] = b[0].global_position - o; Fx.sound(self, "chop", -14., 1.8, g); continue
		b[0].global_position = g; if b[3].length() > 1.: b[0].look_at(g - b[3], Vector3.UP if absf(b[3].normalized().y) < .99 else Vector3.RIGHT)
		if b[3] != Vector3.ZERO:
			if g.distance_to(p + Vector3.UP * .95) < .75 and roll <= 0.: hurt(b[4], Vector3(b[3].x, 0, b[3].z).normalized() * 3., null); b[5] = 0.
			elif g.y < floor_(g): b[3] = Vector3.ZERO; b[5] = 4.; Fx.sound(self, "chop", -14., 1.8, g)
		if b[5] <= 0.: b[0].queue_free(); bolts.erase(b)

# ---- the hero
func hurt(n: float, push: Vector3, f) -> void:
	if f != null and roll > .33 and roll <= .52 and slow <= 0. and down <= 0. and not main.tour.on: _in_time(f); return
	if down > 0. or roll > .12 or barred() or main.tour.on or calm < .55: return # just struck: a breath before the next
	if f: by[f.kind] = by.get(f.kind, 0.) + n
	hp -= n; taken += n; calm = 0.; pl.shake = maxf(pl.shake, .5 + n * .02); red = 1.; Fx.sound(self, "grunt", -4., .9); Fx.sound(self, "chop", -5., .7); pl.push += push; stop_t = .05
	if pl.mount != "": pl.set_mount(""); main.ui.say("Thrown")
	if n > 20. and act.size(): act = []; pl.hold = 1.
	if n > 20.: gulp = 0.
	if hp <= 0.: _fall()
func _in_time(f) -> void: # rolled through it as it fell
	times[0] += 1; slow = .75; glow = minf(glow + 20., 100.); wind = minf(wind + 30., 100.); pl.shake = maxf(pl.shake, .25); Fx.sound(self, "chime", -2., .75); Fx.sound(self, "whoosh", -6., .6); var p := pl.global_position + Vector3.UP * 1.1
	Fx.ring(self, p, Color(1.6, 2.2, 3.2, .8), 3.4, .45); words.append([p + Vector3.UP * 1.1, "In time", .9, Color(.75, .9, 1.2)]); if f is Foe: f.poise -= 14.
var times := [0, 0] # dodged in time, finished: for the tests
func lock_on() -> void:
	if lock != null: lock = null; pl.facing = null; return
	if arm < 0 or pl.mount != "": return
	var bs := 1e9
	for q in all():
		var f = q[1]; var v: Vector3 = f.global_position - pl.global_position; var l := v.length(); if l > (30. if not f.D.has("boss") else 60.) or absf(v.y) > 9.: continue
		var s := l * (.4 + absf(wrapf(atan2(-v.x, -v.z) - pl.cyaw, -PI, PI))); if s < bs: bs = s; lock = f
	pl.facing = lock; if lock != null: Fx.sound(self, "chime", -16., 2.)
func _watch() -> void: # let go of the dead, take up the next who means us harm
	if lock == null: return
	var dead: bool = not is_instance_valid(lock) or lock.state in ["dead", "peace"]
	if not dead and arm >= 0 and lock.global_position.distance_to(pl.global_position) < 70. and pl.mount == "" and down <= 0.: return
	lock = null; pl.facing = null
	if dead and arm >= 0 and down <= 0.: for q in all(): if q[1] is Foe and q[1].state not in ["idle", "walk"] and q[1].global_position.distance_to(pl.global_position) < 14.: lock_on(); return
var red := 0.
var by := {} # and who did it
var taken := 0. # all the harm so far, for the tests
func _fall() -> void:
	hp = 0.; down = 6.; act = []; pl.busy = true; pl.tool_state = "down"; Fx.sound(self, "relit", -4., .5); main.ui.announce("Your Lamp Went Out", "sit down a while; somebody will light it again", 66); main.ui.look_t = 6.
func _rise() -> void:
	sips = SIPS; gulp = 0.; hp = 100.; wind = 100.; glow = 0.; down = 0.; calm = 9.; pl.busy = false; pl.tool_state = ""; bolts = bolts.filter(func(b): b[0].queue_free(); return false)
	if pit: pit.again(); return
	for k in camps.keys(): strike_camp(k)
	if keeper: keeper.queue_free(); keeper = null; kt = 60.
	var o := w.land.org; var p := Vector2(pl.global_position.x + o.x, pl.global_position.z + o.y); var best: Dictionary = {}; var bd := INF
	for q in w.land.ways.towns: var l := Vector2(q.x, q.q).distance_to(p); if l < bd: bd = l; best = q
	if not w.land.away(pl.global_position.x, pl.global_position.z): # on the first two islands: a short walk from the lamp, out of their sight
		for q in OLD:
			if (q[0] as Vector2).distance_to(p) > 90.: continue
			var gy := w.height(q[0].x, q[0].y); var to := Vector2.ZERO; var bs := 1e9
			for i in 24: var e: Vector2 = q[0] + Vector2.from_angle(i * TAU / 24.) * 52.; var s := 0.; for j in 5: s += absf(w.height(lerpf(q[0].x, e.x, .4 + j * .15), lerpf(q[0].y, e.y, .4 + j * .15)) - gy); if s < bs: bs = s; to = e
			pl.warp(Vector3(to.x, w.height(to.x, to.y) + .4, to.y), atan2(to.x - q[0].x, to.y - q[0].y)); break
		return
	if best.size() and w.land.away(pl.global_position.x, pl.global_position.z): main.journey(best.x + sin(best.a) * 14., best.q + cos(best.a) * 14., best.a)
func draw_arm(n: int) -> void:
	if pl.mount != "" or pl.swim or down > 0.: return
	arm = n; act = []; pl.hold = 1.; if held: held.queue_free(); held = null
	if n < 0: Fx.sound(self, "whoosh", -16., .9); pl.blade = false; return
	last_arm = n; main.ga.holster(); pl.blade = true; held = MeshInstance3D.new(); held.mesh = Foe.model(w, Armoury.of(n).id, Vector3(.08, Armoury.of(n).tip, .05))[0]; main.ga.hand.add_child(held); main.armoury.drawn(held, Armoury.of(n).id); held.position = Vector3(0, -.07, -.01); held.basis = Basis(Vector3.RIGHT, -PI / 2); Fx.sound(self, "draw", -8., 1.1 - n * .12); main.ui.say(Armoury.of(n).name)
func _unhandled_input(e: InputEvent) -> void:
	if not Play.game or pl == null or pl.ui_open or down > 0. or barred(): return
	if e is InputEventMouseMotion: moved += e.relative.length()
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and arm >= 0:
		if e.pressed: press = 0.; moved = 0.
		elif press < .26 and moved < 14.: swing()
	elif e is InputEventKey and e.pressed and not e.echo:
		match e.physical_keycode:
			KEY_4: draw_arm(last_arm if arm < 0 else (arm + 1) % ARMS.size())
			KEY_5: if arm >= 0: draw_arm(-1)
			KEY_1, KEY_2, KEY_3: if arm >= 0: draw_arm(-1)
			KEY_CTRL: dodge()
			KEY_V: if arm >= 0: lock_on()
			KEY_Q: burst()
			KEY_R: if pl.mount == "" and arm >= 0: sip(); get_viewport().set_input_as_handled()
func swing() -> void:
	if arm < 0 or pl.mount != "" or pl.swim or roll > 0. or down > 0. or gulp > 0.: return
	if act.size(): next = next or act_t > act[1] * .35
	elif wind > 4.: _go()
func _go() -> void:
	var M: Array = Armoury.of(arm).moves; act_n = act_n % M.size() if since < .5 else 0; act = M[act_n]; act_n += 1; act_t = 0.; landed = false; next = false; wind = maxf(wind - (10. + 5. * arm), 0.); lull = .7
	var f = nearest(6.5, 2.4) if lock == null or not is_instance_valid(lock) or lock.global_position.distance_to(pl.global_position) > 7. + lock.D.r else lock
	if f: var v: Vector3 = f.global_position - pl.global_position; pl.yaw = atan2(-v.x, -v.z); var l: float = Vector2(v.x, v.z).length() - f.D.r; pl.push += Vector3(v.x, 0, v.z).normalized() * clampf(l - 1.6, 0., 3.4) * (4.2 if Armoury.pick[arm] != "kite" else 7.6)
	else: pl.push += Vector3(-sin(pl.yaw), 0, -cos(pl.yaw)) * 3.
	Fx.sound(self, "swing", -7., [1.15, .95, .72][arm] * randf_range(.94, 1.06))
var since := 9.
var lull := 0.
func nearest(reach: float, wide: float): # a Foe, the Keeper, or null
	var best = null; var bs := 1e9; var p := pl.global_position
	for q in all():
		var f = q[1]; var v: Vector3 = f.global_position - p; var l: float = Vector2(v.x, v.z).length() - f.D.r; var off := absf(wrapf(atan2(-v.x, -v.z) - pl.yaw, -PI, PI)); if l > reach or off > wide * .5 + .5 or absf(v.y - (f.aloft() if f is Foe else 0.)) > 4.5: continue
		var s: float = l + off * 1.6; if s < bs: bs = s; best = f
	return best
func dodge() -> void:
	if roll > 0. or not pl.on_g or pl.mount != "" or pl.swim or wind < 12. or down > 0. or pl.busy: return
	var a := (arm >= 0 or show_ > 0.); if not a: return
	act = []; pl.hold = 1.; roll = .52; wind -= 18.; lull = .6; var v := Vector3(pl.velocity.x, 0, pl.velocity.z); roll_dir = v.normalized() if v.length() > 1.5 else Vector3(sin(pl.yaw), 0, cos(pl.yaw)); Fx.sound(self, "whoosh", -9., 1.2); Fx.burst(self, pl.global_position, {n = 8, col = Color(.62, .56, .46, .4), size = .6, speed = 1.8, spread = 85., grav = Vector3(0, .3, 0), life = .6, grow = 1.6})
const SIPS := 3
var sips := SIPS # the flask of lamplight; it fills again at a lit lamp, when a chamber is cleared, and with a night's rest
var gulp := 0.
func sip() -> void:
	if gulp > 0. or roll > 0. or down > 0. or arm < 0 or pl.mount != "" or pl.swim: return
	if sips <= 0: main.ui.say("The flask is empty"); return
	if hp > 97.: main.ui.say("You are not hurt"); return
	sips -= 1; gulp = .95; act = []; next = false; pl.hold = .5; Fx.sound(self, "chime", -8., 1.5)
func fill() -> void: if sips < SIPS: sips = SIPS; main.ui.say("The flask fills with light"); Fx.sound(self, "chime", -10., 1.2)
func burst() -> void: # everything you have gathered, let go at once
	if glow < 100. or down > 0. or pl.mount != "": return
	glow = 0.; hp = minf(hp + 50., 100.); var p := pl.global_position; pl.shake = 1.4; Fx.sound(self, "relit", 0., 1.25); Fx.flash(self, p + Vector3.UP * 2., Color(1., .85, .55), 16., 26., .9)
	for i in 3: get_tree().create_timer(i * .12).timeout.connect(func(): Fx.ring(self, p + Vector3.UP * (.2 + i * .5), Color(3., 2.1, 1., .9), 10. - i * 2., .6))
	Fx.burst(self, p, {n = 170, col = Color(4., 2.8, 1.2), size = .16, speed = 13., spread = 60., grav = Vector3(0, 2., 0), life = 1.3, glow = true, box = Vector3(1.4, .2, 1.4)}); act = ["quake", .9, .1, TAU, 9., 0.]; act_t = 0.; landed = true
	for q in all(): var f = q[1]; if f.global_position.distance_to(p) < 9.5: _land(q[0], f, 85., 99., (f.global_position - p).normalized())
func _land(k, f, harm: float, force: float, dir: Vector3) -> void:
	var c: Dictionary = camps[k] if k != null else {woke = true}; harm *= 1. + .02 * Skills.up("blade"); var fin: bool = f is Foe and f.state == "reel" and act.size() > 0; if fin: harm *= 2.3 if not f.D.has("boss") else 1.9; f.t = maxf(f.t, .9)
	f.strike(harm, Vector3(dir.x, 0, dir.z), force); var at: Vector3 = f.middle(); if k == null: at = pl.global_position + Vector3.UP * 1.6 + dir * 1.8
	words.append([at + Vector3(randf() - .5, .5, 0), str(roundi(harm)) + ("!" if fin else ""), .9 if not fin else 1.3, Color(1., .92, .72) if not fin else Color(1.4, .85, .3)]); if fin: _finish(f, at, dir)
	glow = minf(glow + (12. if Keeper.freed else 6.), 100.); if not c.woke: _wake(c)
	Fx.burst(self, at, {n = 20, col = Armoury.of(maxi(arm, 0)).col, size = .075, speed = 7., spread = 70., dir = dir + Vector3.UP * .4, life = .45, glow = true}); Fx.burst(self, at, {n = 7, kind = "chip", col = Color(.30, .30, .34), size = .10, speed = 4.5, spread = 60., dir = dir + Vector3.UP * .6, life = .9, grow = .7}); Fx.flash(self, at, Color(1., .8, .5), 3., 5., .16); Fx.sound(self, "clang", -5., randf_range(.9, 1.1) * [1.12, 1.25, .7][maxi(arm, 0)], at)
	if f.state == "dead": _out(c, f, at)
	if act.size() and act[5] > 0.: main.armoury.bite(k, f, harm, act_n >= 3)
func _finish(f: Foe, at: Vector3, dir: Vector3) -> void: # struck while it could not stand
	times[1] += 1; stop_t = .16; pl.shake = 1.1; glow = minf(glow + 14., 100.); Fx.sound(self, "stomp", -2., 1.2, at); Fx.sound(self, "clang", 0., .55, at); Fx.flash(self, at, Color(1., .75, .35), 9., 12., .3); Fx.ring(self, at, Color(3.4, 1.9, .7, .9), 3.2 * maxf(f.D.h / 2.4, 1.), .4)
	Fx.burst(self, at, {n = 60, col = Armoury.of(maxi(arm, 0)).col, size = .10, speed = 13., spread = 38., dir = dir + Vector3.UP * .5, life = .6, glow = true})
func _scorch(k, c: Dictionary, f: Foe, d: float) -> void: # it goes on burning
	var b0 := f.burn; f.burn -= d; if int(b0 * 2.5) == int(f.burn * 2.5): return
	f.strike(4.5, Vector3.ZERO, 0.); Fx.burst(self, f.middle(), {n = 12, col = Color(4., 1.5, .3), size = .12, speed = 1.6, spread = 50., grav = Vector3(0, 3., 0), life = .7, glow = true, box = Vector3(.3, .5, .3)}); if f.state == "dead": _out(c, f, f.middle())
func _out(c: Dictionary, f: Foe, at: Vector3) -> void: # what held it together goes free
	felled += 1; Wear.felled_in(main.env.region_at(at)); hp = minf(hp + 10., 100.); Trade.coin += int(f.D.coins * (1. + f.hard)); Skills.gain("blade", f.D.xp * (.6 + .5 * f.hard)); glow = minf(glow + 12., 100.); Fx.sound(self, "crumble", -3., .8 if f.fam == "mason" else 1.1, at); Fx.sound(self, "chime", -10., 1.3, at); Fx.flash(self, at, Color(.7, .9, 1.), 7., 11., .7)
	Fx.burst(self, at, {n = 46, col = Color(1.3, 2.2, 3.2), size = .11, speed = 2.6, spread = 40., grav = Vector3(0, 2.6, 0), life = 2.2, glow = true, box = Vector3(.4, .6, .4), grow = .3})
	if not c.lit and c.foes.all(func(g): return g.state == "dead"):
		if c.has("pit"): c.lit = true; pit.cleared(c.pit)
		else: _relight(c)
func _relight(c: Dictionary) -> void:
	c.lit = true; lit[c.key] = [c.mid.x, c.mid.y, c.y]; save_(); if c.key.x == 1 << 22 and Pets.LORDS.has(c.key.y) and Pets.me and not Letters.quiet: get_tree().create_timer(9.).timeout.connect(func(): Pets.me.give(Pets.LORDS[c.key.y]))
	Trade.coin += 25; await get_tree().create_timer(1.1).timeout; if not is_instance_valid(c.node): return
	var p: Vector3 = c.node.global_position; c.light.visible = true; Fx.sound(self, "relit", 0.); pl.shake = .5; create_tween().tween_property(c.omni, "light_energy", 5., 1.2); Fx.flash(self, p + Vector3.UP * 6., Color(1., .8, .45), 18., 60., 1.8)
	for i in 4: get_tree().create_timer(i * .3).timeout.connect(func(): if is_instance_valid(c.node): Fx.ring(self, p + Vector3.UP * (5.8 - i * 1.7), Color(3., 1.9, .8, .85), 9. + i * 7., 1.5))
	Fx.burst(self, p + Vector3.UP * 5.8, {n = 160, col = Color(4., 2.4, .8), size = .14, speed = 7., spread = 180., grav = Vector3(0, -1.2, 0), life = 2.6, glow = true, grow = .2}); hp = 100.; sips = SIPS; Skills.gain("blade", 90.)
	var ch := Champs.key(c.key.y) if c.key.x == 1 << 22 else ""
	if ch != "": main.ui.announce(Champs.ALL[ch][0], Champs.ALL[ch][5], 60); main.ui.look_t = 7.
	if ch != "": return
	main.ui.announce("A Lamp Is Lit", "%d now burn, and each can be seen from the next" % lit.size() if lit.size() > 1 else "the first in a very long time. J opens the book of what there is to do", 62); main.ui.look_t = 6.; if main.ui.chart_o: main.ui.chart_o.queue_redraw()

var stuck := 0.
var eye = null # whom it is after
var bot := 0. # fights for itself: how good it is, 0 to 1 (tests and films)
func _fight(d: float) -> void:
	var best = null; var bs := 1e9; var p := pl.global_position; pl.auto_in = Vector2.ZERO
	for q in all():
		var o = q[1]; var l: float = o.global_position.distance_to(p); if o is Foe: l += 7. * float(o.hp) / float(o.full) - (2.5 if o == eye else 0.) - (3. if float(o.D.keep) > 0. and l < 14. else 0.) # finish what is begun, and those who throw things first
		if l < bs: bs = l; best = o
	eye = best
	if best == null or down > 0.: return
	var v: Vector3 = best.global_position - p; pl.yaw = lerp_angle(pl.yaw, atan2(-v.x, -v.z), 1. - exp(-d * 9.)); pl.cyaw = lerp_angle(pl.cyaw, pl.yaw + .5, 1. - exp(-d * 2.)); var l: float = Vector2(v.x, v.z).length() - best.D.r
	for k in camps: for f: Foe in camps[k].foes:
		if f.state == "wind" and f.mv[1] - f.t < clampf(.38 - f.mv[2] * (.68 if f.mv[0] == "leap" else 1.), .03, .17) and f.global_position.distance_to(p) < f.mv[4] + 1.5 * f.scale.x and fmod(f.ph, 1.) < bot: dodge()
	if hp < 42. and sips > 0 and l > .8 and bot > .3 and not (best.state in ["wind", "blow"] and l < 6.) and gulp <= 0. and roll <= 0.: sip()
	if gulp > 0.: pl.auto_in = Vector2(0, -1); return
	for b in bolts: if b[3].length() > 5. and fmod(b[5], 1.) < bot and (b[0].global_position as Vector3).distance_to(p) < 5.: dodge()
	if keeper and best == keeper and keeper.state in ["wind", "blow"]: # out of the ring; sideways from the slam; roll through the sweep
		var u: float = keeper.t / Keeper.MOVES[keeper.mv][0]; var smart := bot > .5
		if keeper.mv == "snuff" and smart: pl.auto_in = Vector2(0, 1); pl.yaw = atan2(v.x, v.z); if keeper.state == "wind" and u > .3 and l < 11.: dodge()
		elif keeper.mv == "slam" and u > .75 and smart: pl.auto_in = Vector2(1, 0); dodge()
		elif keeper.mv == "sweep" and keeper.state == "blow" and smart: dodge()
		elif l > 2.6: pl.auto_in = Vector2(0, 1)
		else: swing()
		return
	if glow >= 100. and l < 6.: burst()
	elif l > 3.2: stuck = stuck + d if Vector2(pl.velocity.x, pl.velocity.z).length() < 1. or stuck > .4 and fmod(stuck, 3.) < 2.9 else 0.; pl.auto_in = Vector2(0, 1) if stuck < .4 else Vector2(1. if fmod(stuck, 3.) < 1.7 else -1., .25)
	elif not best is Foe or not best.D.has("boss") or wind > 40. or act.size() and wind > 26.: swing() # keep breath enough to roll out of the way
func update(d: float) -> void:
	if bot > 0.: _fight(d)
	var p := pl.global_position; look -= d; if look < 0.: look = .4; _tend(p)
	if stop_t > 0.: stop_t -= d; d *= .08
	_watch(); var fd := d; if slow > 0.: slow -= d; fd = d * .28
	press += d; since += d; calm += d; lull -= d; red = maxf(red - d * 2.2, 0.); busy_ = 0; var near := false; great = null
	for k in camps:
		var c: Dictionary = camps[k]; _put(c)
		for f: Foe in c.foes.duplicate():
			if f.state == "dead":
				if f._tumble(d): c.foes.erase(f); f.queue_free()
			else:
				if f.chill > 0.: f.chill -= d
				if f.burn > 0.: _scorch(k, c, f, d)
				if f.state == "dead": continue
				_live(c, f, fd * (.5 if f.chill > 0. else 1.), p); near = near or f.state not in ["idle", "walk"]
				if f.D.has("boss") and f.state not in ["idle", "walk", "dead"]: great = f
	_night(d, p); near = near or keeper != null and keeper.state not in ["rounds", "peace"]
	var boss := keeper != null and keeper.state != "rounds" or great != null; main.env.strife = [1. if near else 0., 1. if boss else 0.]; pl.loom_t = clampf((great.D.h - 4.) / 6., 0., 1.) if great and pit == null else .7 if boss and pit == null else 0.
	_fly(fd, p); show_ = move_toward(show_, 1. if near or arm >= 0 or hp < 100. else 0., d * 2.)
	if calm > 4.5 and down <= 0.: hp = minf(hp + d * 9., 100.)
	if lull <= 0.: wind = minf(wind + d * 42., 100.)
	if not near and sips < SIPS and calm > 6.: for k in camps: if camps[k].lit and camps[k].node.global_position.distance_to(p) < 9.: fill(); break
	if not near: glow = maxf(glow - d * .5, 0.)
	if arm >= 0 and (pl.mount != "" or pl.swim or main.ga.kind != ""): draw_arm_away()
	pl.tuck = 0.
	if down > 0.:
		down -= d; pl.tool_state = "down"; pl.tool_phase = clampf((6. - down) / 1.2, 0., 1.); main.behind.shut.color = Color(0, 0, 0, smoothstep(2.6, .8, down)); _up()
	elif roll > 0.:
		roll -= d; pl.push = roll_dir * 9.5 * clampf(roll / .52 + .25, 0., 1.); pl.tuck = 1. - clampf(roll / .52, 0., 1.); pl.hold = 0.; pl.roll_yaw = atan2(-roll_dir.x, -roll_dir.z); _still()
	elif gulp > 0.: # a mouthful: the light goes in over most of a second, and a blow spills the rest
		var g0 := gulp; gulp -= d; pl.hold = .5; pl.tool_state = "drink"; pl.tool_phase = 1. - clampf(gulp / .95, 0., 1.); if gulp < .55: hp = minf(hp + minf(d, g0) * 88., 100.)
		if g0 >= .55 and gulp < .55: Fx.flash(self, p + Vector3.UP * 1.6, Color(1., .8, .45), 5., 8., .5); Fx.burst(self, p + Vector3.UP * 1.2, {n = 26, col = Color(3.4, 2.2, .9), size = .07, speed = 1.1, spread = 180., grav = Vector3(0, 1.4, 0), life = 1.1, glow = true, box = Vector3(.35, .5, .35), grow = .3})
	elif act.size():
		act_t += d; pl.hold = .22; pl.tool_state = act[0]; pl.tool_phase = clampf(act_t / act[1], 0., 1.); since = 0.; var u := act_t / float(act[1]); var h: float = act[2] / act[1]
		if not landed and act_t >= act[2]: _blow()
		if held and u > h - .22 and u < h + .28: var t := held.global_transform; trail.append([t * Vector3(0, Armoury.of(arm).tip, 0), t * Vector3(0, Armoury.of(arm).tip * .45, 0), .16])
		_over()
	elif arm >= 0 and pl.mount == "" and not pl.swim: pl.tool_state = "ready"
	_ribbon(d); if show_ > 0. or words.size() or red > 0.: hud.queue_redraw()
	hud.visible = show_ > 0. or words.size() > 0 or red > 0.
func _up() -> void: if down <= 0.: _rise(); create_tween().tween_property(main.behind.shut, "color:a", 0., 1.2)
func _still() -> void: if roll <= 0.: pl.hold = 1.; pl.push *= .3
func _over() -> void:
	if act_t < act[1] * (.72 if next else 1.): return
	act = []; pl.hold = 1.
	if next and wind > 4.: _go()
func draw_arm_away() -> void: arm = -1; act = []; pl.hold = 1.; pl.blade = false; if held: held.queue_free(); held = null
func _blow() -> void:
	landed = true; var p := pl.global_position; var got := 0; var A: Dictionary = Armoury.of(arm)
	if act[0] in ["quake", "smash"]: var q := p + Vector3(-sin(pl.yaw), 0, -cos(pl.yaw)) * (1.9 if act[0] == "smash" else .2); q.y = w.height(q.x, q.z) if absf(w.height(q.x, q.z) - p.y) < 2. else p.y; pl.shake = 1.; Fx.ring(self, q + Vector3.UP * .1, Color(3., 1.7, .7, .8), 2.4 if act[0] == "smash" else 5., .4); Fx.burst(self, q, {n = 22, col = Color(.58, .52, .42, .5), size = 1., speed = 4., spread = 80., grav = Vector3(0, .3, 0), life = .8, grow = 1.7}); Fx.sound(self, "chime", -6., .5)
	for q in all():
		var k = q[0]; var f = q[1]; var v: Vector3 = f.global_position - p; var l: float = Vector2(v.x, v.z).length() - f.D.r; var off := absf(wrapf(atan2(-v.x, -v.z) - pl.yaw, -PI, PI)); if l > act[4] or off > act[3] * .5 + .1 and l > .5 or absf(v.y - (f.aloft() if f is Foe else 0.)) > 4.4: continue
		got += 1; _land(k, f, A.harm * act[5] * (1. if got == 1 else .65) * randf_range(.92, 1.08) * (1. + .10 * float(Trade.meal == "work")), A.force * act[5], v.normalized())
	if main.loose and main.loose.sweep(p, pl.yaw, act[4] + .3, act[3]) and got == 0: got = 1; stop_t = .03; pl.shake = maxf(pl.shake, .2); return
	if got: stop_t = [.055, .06, .11][arm]; pl.shake = maxf(pl.shake, [.35, .4, .8][arm])
func _ribbon(d: float) -> void:
	var im := ribbon.mesh as ImmediateMesh; im.clear_surfaces(); for q in trail: q[2] -= d
	trail = trail.filter(func(q): return q[2] > 0.); if trail.size() < 3 or arm < 0: return
	ribbon.global_transform = Transform3D(); var c: Color = Armoury.of(arm).col; im.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for i in trail.size(): var a: float = trail[i][2] / .16 * float(i) / trail.size(); im.surface_set_color(Color(c.r, c.g, c.b, a * .8)); im.surface_add_vertex(trail[i][0]); im.surface_set_color(Color(c.r, c.g, c.b, 0.)); im.surface_add_vertex(trail[i][1])
	im.surface_end()

func _bar(at: Vector2, wide: float, tall: float, u: float, c: Color, a: float) -> void:
	hud.draw_rect(Rect2(at - Vector2(1, 1), Vector2(wide + 2, tall + 2)), Color(.02, .018, .015, .72 * a)); hud.draw_rect(Rect2(at, Vector2(wide * clampf(u, 0., 1.), tall)), Color(c, a)); hud.draw_rect(Rect2(at + Vector2(0, tall), Vector2(wide, 1)), Color(.86, .72, .46, .5 * a))
func _draw_hud() -> void:
	var s := hud.size; var a := show_; var cam := pl.cam; var x := 34.; var f := main.ui.caps as Font
	if a > 0.:
		_bar(Vector2(x, 34), 300, 11, hp / 100., Color(.72, .16, .10) if hp > 28. or fmod(Time.get_ticks_msec() * .001, .5) < .25 else Color(1., .4, .2), a); _bar(Vector2(x, 51), 220, 6, wind / 100., Color(.40, .62, .26), a)
		_bar(Vector2(x, 63), 150, 6, glow / 100., Color(1., .80, .36) if glow < 100. else Color(1.4, 1.2, .8), a); if glow >= 100.: hud.draw_string(f, Vector2(x + 160, 72), "Q   Daybreak", HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color(1., .9, .64, a))
	if a > 0.:
		for i in SIPS: var q := Vector2(x + 316 + i * 17, 39); var on := i < sips; hud.draw_colored_polygon([q + Vector2(0, -8), q + Vector2(5.5, 2), q + Vector2(3.5, 7), q + Vector2(-3.5, 7), q + Vector2(-5.5, 2)], Color(1.2, .82, .36, a) if on else Color(.1, .09, .08, .6 * a)); hud.draw_circle(q + Vector2(0, 2.5), 2., Color(1.5, 1.3, .9, a * float(on)))
		if hp < 60. and sips > 0: hud.draw_string(f, Vector2(x + 372, 46), "R   Drink", HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color(1., .9, .64, a))
	for k in camps: for g: Foe in camps[k].foes:
		if g.state == "dead" or g.D.has("boss") or g.seen <= 0. and g.state in ["idle", "walk"]: continue
		var q: Vector3 = g.global_position + Vector3.UP * (g.D.h + .45 if g.fam != "glare" else 1.2); if cam.is_position_behind(q) or q.distance_to(cam.global_position) > 42.: continue
		var v := cam.unproject_position(q); var wide := 78. if g.fam != "mason" else 120.; _bar(v - Vector2(wide * .5, 0), wide, 5, g.hp / g.full, Color(.78, .20, .12).lerp(Color(1, 1, 1), g.white), 1.)
	if lock != null and is_instance_valid(lock) and lock.state != "dead": var lq: Vector3 = lock.middle(); if not cam.is_position_behind(lq): var lv := cam.unproject_position(lq); hud.draw_circle(lv, 5.5, Color(0, 0, 0, .5)); hud.draw_circle(lv, 3.6, Color(1.2, 1.1, .9, .95))
	for k in camps: for g: Foe in camps[k].foes: if g.state == "reel": var rq: Vector3 = g.middle(); if not cam.is_position_behind(rq) and rq.distance_to(cam.global_position) < 30.: var rv := cam.unproject_position(rq); var rr := 15. + 5. * sin(Time.get_ticks_msec() * .02); hud.draw_polyline([rv + Vector2(0, -rr), rv + Vector2(rr, 0), rv + Vector2(0, rr), rv + Vector2(-rr, 0), rv + Vector2(0, -rr)], Color(1.4, .85, .3, .95), 3.)
	var big = keeper if keeper and keeper.seen > 0. and keeper.state != "peace" else great
	if big: # his name, and how much is left of him
		var wide := minf(s.x * .5, 760.); var v := Vector2((s.x - wide) * .5, s.y - 118.); hud.draw_string_outline(f, v - Vector2(0, 10), big.D.name, HORIZONTAL_ALIGNMENT_CENTER, wide, 24, 5, Color(0, 0, 0, .7)); hud.draw_string(f, v - Vector2(0, 10), big.D.name, HORIZONTAL_ALIGNMENT_CENTER, wide, 24, Color(1., .90, .72)); _bar(v, wide, 9, big.hp / big.full, Color(.80, .34, .10).lerp(Color(1, 1, 1), big.white), 1.)
	for q in words: q[2] -= get_process_delta_time(); q[0].y += get_process_delta_time() * 1.3; if not cam.is_position_behind(q[0]): var v := cam.unproject_position(q[0]); var al := clampf(q[2] * 2.5, 0., 1.); hud.draw_string_outline(f, v, q[1], HORIZONTAL_ALIGNMENT_CENTER, -1, 24, 6, Color(.05, .04, .03, al * .8)); hud.draw_string(f, v, q[1], HORIZONTAL_ALIGNMENT_CENTER, -1, 24, Color(q[3], al))
	words = words.filter(func(q): return q[2] > 0.)
	if red > 0.: for i in 5: hud.draw_rect(Rect2(Vector2(i * 14, i * 14), s - Vector2(i * 28, i * 28)), Color(.7, .05, .02, red * .22 * (1. - i * .18)), false, 28.)
