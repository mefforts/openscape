class_name Small extends Node3D
## The small life of every country: what flies up out of the grass, what flutters over it and what hops away (models sm_*, tools/small.py). shaders/small.gdshader moves them;
## here is only who lives where, and who has been startled. Each square of ground has the same company every time.
const S := 34.   # metres to a square
const FAR := 3   # squares round about that are lived in
const KIND := { # what it does (0 bird, 1 flutterer, 2 ground), how many together, beats a second, [see `way` in the shader], how near one may come, when it is about: "d" day, "n" night, "" always, and for birds that never land "air"
	finch = [0, 9, 20, 6., [13., 6.5, 9., 20.], 11., "d"], gull = [0, 5, 10, 2.2, [24., 13., 10., 28.], 14., "d"], heronet = [0, 4, 8, 1.8, [26., 11., 9., 28.], 18., "d"], raven = [0, 5, 11, 2.9, [18., 10., 9., 24.], 13., ""],
	snowbunting = [0, 10, 22, 5., [14., 6.5, 9., 20.], 11., "d"], parakeet = [0, 6, 14, 4.3, [16., 9., 10., 22.], 12., "d"], sandgrouse = [0, 7, 14, 4., [18., 7., 11., 20.], 11., "d"], lanternfinch = [0, 7, 14, 5., [12., 6., 7., 24.], 9., "n"],
	kitehawk = [0, 1, 2, 1.4, [34., 26., 10., 30.], 0., "d", "air"], owl = [0, 1, 1, 2., [20., 8., 7., 26.], 9., "n"], cinderwing = [0, 6, 12, 3.6, [17., 9., 10., 24.], 12., ""], paperbird = [0, 8, 16, 2.8, [13., 7., 6.5, 26.], 10., ""],
	morpho = [1, 3, 6, 5., [], 0., "d"], amberwing = [1, 3, 8, 6., [], 0., "d"], glassmoth = [1, 4, 8, 4., [], 0., "n"], dragonfly = [1, 2, 5, 24., [], 0., "d"], petalfly = [1, 5, 10, 7., [], 0., ""], sparkbeetle = [1, 5, 10, 13., [], 0., "n"],
	hare = [2, 1, 3, 2.4, [2.4, .42, 15., 2.4], 8., ""], frog = [2, 2, 5, 1.6, [1.2, .34, 4., 1.6], 4., ""], crab = [2, 3, 7, 3., [1.4, .0, 5., 1.8], 5., ""], lizard = [2, 1, 3, 4., [1.6, .0, 8., 1.5], 5.5, "d"], fennec = [2, 1, 2, 3., [2.6, .26, 14., 2.4], 8., ""], squirrel = [2, 1, 3, 3.2, [2.2, .24, 11., 2.], 6.5, "d"],
	penguin = [2, 5, 10, 2., [1.6, .0, 4., 3.2], 3., ""], hedgecone = [2, 1, 2, 2.7, [1.4, .0, 3., 3.], 3., ""], skink = [2, 2, 4, 3.8, [1.6, .0, 8., 1.5], 5., ""], tumblebeetle = [2, 1, 3, 3., [2.2, .0, 4., 3.], 3., ""]}
const LIVES := { # who is at home in which country; a name twice is there twice as often
	"Goldenmere Downs": "finch finch amberwing hare morpho kitehawk sparkbeetle", "Thornwick": "raven squirrel hedgecone glassmoth owl", "Bellwether Coast": "gull gull crab amberwing hare", "Saltglass Flats": "tumblebeetle tumblebeetle lizard sandgrouse glassmoth",
	"Highwinter": "snowbunting snowbunting penguin owl hare", "Frostmarch": "snowbunting penguin penguin owl", "Stormcrown": "raven kitehawk snowbunting", "Skerrow Fjords": "gull gull crab penguin raven", "Silverbirk": "finch squirrel hedgecone amberwing owl",
	"Violet Steppe": "sandgrouse hare kitehawk amberwing finch", "Ochre Reach": "sandgrouse lizard kitehawk fennec", "Copperfall Canyons": "lizard lizard kitehawk sandgrouse", "Bonewhite": "raven lizard skink sandgrouse", "Suncradle": "fennec fennec sandgrouse lizard kitehawk",
	"Amberwood": "squirrel squirrel hedgecone amberwing finch owl", "Blossom Vale": "paperbird paperbird petalfly petalfly hare", "The Crownlands": "finch finch amberwing hare paperbird", "Titan's Steps": "kitehawk raven hare snowbunting", "Ironmoor": "raven raven hare cinderwing",
	"Mossgrave Fen": "frog frog dragonfly dragonfly heronet sparkbeetle", "Jadewater": "parakeet parakeet morpho frog dragonfly heronet", "Halcyon Shore": "gull crab crab parakeet morpho", "Duskmire": "raven frog glassmoth lanternfinch owl", "Emberfall": "cinderwing cinderwing lizard skink",
	"Cinder Barrens": "cinderwing lizard skink", "Glimmerdeep": "skink skink lanternfinch glassmoth glassmoth sparkbeetle", "Wraithwood": "owl raven glassmoth lanternfinch hedgecone", "Windmother Plateau": "kitehawk kitehawk finch hare paperbird", "The Hollow Hills": "hare hare finch lanternfinch sparkbeetle",
	"Greywater": "heronet heronet frog dragonfly gull", "Kingsfold": "finch amberwing hare squirrel hedgecone", "Last Light": "gull snowbunting penguin raven",
	"The Verdance": "parakeet parakeet morpho morpho frog dragonfly", "Embermesa": "lizard fennec sandgrouse kitehawk", "The Frostspine": "snowbunting snowbunting penguin owl hare", "Mirrormere": "heronet dragonfly frog finch", "Larkspur": "finch amberwing", "Vantage City": "", "Hollowcrown Keep": "raven",
	"The Vilemarch": "raven cinderwing skink", "The Everkiln": "cinderwing cinderwing lizard", "": "finch finch amberwing hare squirrel morpho sparkbeetle"}
const PIV := {
	finch = [[0, 0, 0], [0.01575, 0.0045, 0], [-0.01575, 0.0045, 0], [0.108, 0.0045, 0.003375], [-0.108, 0.0045, 0.003375], [0, 0.01008, -0.02639], [0, 0, 0.0295], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]],
	gull = [[0, 0, 0], [0.0455, 0.013, 0], [-0.0455, 0.013, 0], [0.3445, 0.013, -0.07475], [-0.3445, 0.013, -0.07475], [0, 0.01872, -0.08288], [0, 0, 0.09262], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]],
	heronet = [[0, 0, 0], [0.0375, 0.015, 0], [-0.0375, 0.015, 0], [0.3825, 0.015, 0.02625], [-0.3825, 0.015, 0.02625], [0, 0.0168, -0.0918], [0, 0, 0.1026], [0, 0, 0], [0, 0, 0], [0.0225, 0, 0.0975], [-0.0225, 0, 0.0975]],
	raven = [[0, 0, 0], [0.042, 0.012, 0], [-0.042, 0.012, 0], [0.294, 0.012, -0.006], [-0.294, 0.012, -0.006], [0, 0.02112, -0.0765], [0, 0, 0.0855], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]],
	snowbunting = [[0, 0, 0], [0.0175, 0.005, 0], [-0.0175, 0.005, 0], [0.12, 0.005, 0.01], [-0.12, 0.005, 0.01], [0, 0.0104, -0.02933], [0, 0, 0.03277], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]],
	parakeet = [[0, 0, 0], [0.0245, 0.007, 0], [-0.0245, 0.007, 0], [0.1645, 0.007, -0.01925], [-0.1645, 0.007, -0.01925], [0, 0.01232, -0.04462], [0, 0, 0.04988], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]],
	sandgrouse = [[0, 0, 0], [0.0245, 0.007, 0], [-0.0245, 0.007, 0], [0.175, 0.007, 0.00175], [-0.175, 0.007, 0.00175], [0, 0.01456, -0.04462], [0, 0, 0.04988], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]],
	lanternfinch = [[0, 0, 0], [0.01575, 0.0045, 0], [-0.01575, 0.0045, 0], [0.1057, 0.0045, 0.00225], [-0.1057, 0.0045, 0.00225], [0, 0.01224, -0.02754], [0, 0, 0.03078], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]],
	kitehawk = [[0, 0, 0], [0.077, 0.022, 0], [-0.077, 0.022, 0], [0.594, 0.022, -0.0165], [-0.594, 0.022, -0.0165], [0, 0.0352, -0.1515], [0, 0, 0.1693], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]],
	owl = [[0, 0, 0], [0.049, 0.014, 0], [-0.049, 0.014, 0], [0.336, 0.014, -0.007], [-0.336, 0.014, -0.007], [0, 0.03584, -0.08925], [0, 0, 0.09975], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]],
	cinderwing = [[0, 0, 0], [0.0315, 0.009, 0], [-0.0315, 0.009, 0], [0.216, 0.009, 0.00675], [-0.216, 0.009, 0.00675], [0, 0.01584, -0.05508], [0, 0, 0.06156], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]],
	paperbird = [[0, 0, 0], [0.021, 0.006, 0], [-0.021, 0.006, 0], [0.141, 0.006, 0], [-0.141, 0.006, 0], [0, 0.00768, -0.03519], [0, 0, 0.03933], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]],
	morpho = [[0, 0, 0], [0.0042, 0, -0.0028], [-0.0042, 0, -0.0028], [0.0616, 0.0028, 0], [-0.0616, 0.0028, 0], [0, 0, -0.021], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]],
	amberwing = [[0, 0, 0], [0.0039, 0, -0.0026], [-0.0039, 0, -0.0026], [0.0572, 0.0026, 0], [-0.0572, 0.0026, 0], [0, 0, -0.0195], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]],
	glassmoth = [[0, 0, 0], [0.0051, 0, -0.0034], [-0.0051, 0, -0.0034], [0.0748, 0.0034, 0], [-0.0748, 0.0034, 0], [0, 0, -0.0255], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]],
	dragonfly = [[0, 0, 0], [0.0108, 0.0054, -0.018], [-0.0108, 0.0054, -0.018], [0.0108, 0.0054, 0.0108], [-0.0108, 0.0054, 0.0108], [0, 0, -0.027], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]],
	petalfly = [[0, 0, 0], [0.0036, 0, -0.0024], [-0.0036, 0, -0.0024], [0.0528, 0.0024, 0], [-0.0528, 0.0024, 0], [0, 0, -0.018], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]],
	sparkbeetle = [[0, 0, 0], [0.0048, 0.0024, -0.008], [-0.0048, 0.0024, -0.008], [0.0048, 0.0024, 0.0048], [-0.0048, 0.0024, 0.0048], [0, 0, -0.012], [0, 0, 0.0112], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]],
	hare = [[0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0.2642, -0.1314], [0, 0.2081, 0.1888], [0.07205, 0.2161, -0.1154], [-0.07205, 0.2161, -0.1154], [0.08806, 0.1921, 0.1328], [-0.08806, 0.1921, 0.1328]],
	frog = [[0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0.09376, -0.01088], [0, 0, 0], [0.09077, 0.06782, -0.0206], [-0.09077, 0.06782, -0.0206], [0.08429, 0.0581, 0.08313], [-0.08429, 0.0581, 0.08313]],
	crab = [[0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0.1159, -0.003253], [0, 0, 0], [0.09832, 0.08779, 0.00377], [-0.09832, 0.08779, 0.00377], [0.1053, 0.08077, 0.07049], [-0.1053, 0.08077, 0.07049]],
	lizard = [[0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0.08919, -0.1716], [0, 0.07135, 0.06029], [0.04757, 0.07135, -0.1359], [-0.04757, 0.07135, -0.1359], [0.04757, 0.07135, 0.0365], [-0.04757, 0.07135, 0.0365]],
	fennec = [[0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0.1861, -0.1824], [0, 0.1344, 0.01919], [0.04652, 0.1551, -0.1721], [-0.04652, 0.1551, -0.1721], [0.03618, 0.1241, -0.01699], [-0.03618, 0.1241, -0.01699]],
	squirrel = [[0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0.2417, -0.1366], [0, 0.1396, 0.02453], [0.04834, 0.2095, -0.1258], [-0.04834, 0.2095, -0.1258], [0.05908, 0.1289, -0.01306], [-0.05908, 0.1289, -0.01306]],
	penguin = [[0, 0, 0], [0.16, 0.44, -0.024], [-0.16, 0.44, -0.024], [0, 0, 0], [0, 0, 0], [0, 0.512, -0.024], [0, 0.152, 0.088], [0, 0, 0], [0, 0, 0], [0.088, 0.104, -0.032], [-0.088, 0.104, -0.032]],
	hedgecone = [[0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0.1091, -0.02222], [0, 0, 0], [0.06061, 0.06061, -0.02222], [-0.06061, 0.06061, -0.02222], [0.06061, 0.06061, 0.1354], [-0.06061, 0.06061, 0.1354]],
	skink = [[0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0.07597, -0.1481], [0, 0.06078, 0.04947], [0.04052, 0.06078, -0.1177], [-0.04052, 0.06078, -0.1177], [0.04052, 0.06078, 0.02921], [-0.04052, 0.06078, 0.02921]],
	tumblebeetle = [[0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0.08702, 0.05179], [0, 0, 0], [0.04834, 0.08218, 0.06146], [-0.04834, 0.08218, 0.06146], [0.05318, 0.08702, 0.1485], [-0.05318, 0.08702, 0.1485]]}
var main
var w: World
var now := 10.
var look := 0.
var org := Vector2.INF
var groups := {} # square -> [kind, [each: home, startled at, its number, which way it goes, slope]]
var who := {} # kind -> [MultiMeshInstance3D, material]
var stale := {}
var bare := false

func setup(m) -> void: main = m; w = m.world
static func hf(x: int, y: int, s: int) -> float: return float(Wilds.hs(x, y, s) & 0xFFFF) / 65536.
func _make(k: String) -> void:
	var A: Array = KIND[k]; var mi := MultiMeshInstance3D.new(); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = w.load_asset("sm_" + k).mesh; mi.multimesh = mm
	var mt := ShaderMaterial.new(); mt.shader = load("res://shaders/small.gdshader"); var pv := PackedVector3Array(); for q in PIV[k]: pv.append(Vector3(q[0], q[1], q[2]))
	mt.set_shader_parameter("PIV", pv); mt.set_shader_parameter("kind", A[0]); mt.set_shader_parameter("flaps", A[3]); mt.set_shader_parameter("big", [1.75, 1.7, 1.45][A[0]] * (.72 if k in ["kitehawk", "owl", "heronet", "gull", "penguin"] else 1.)); mt.set_shader_parameter("two", 1. if k in ["dragonfly", "sparkbeetle"] else 0.); mt.set_shader_parameter("reach", 70. if A[0] == 1 else 110.)
	if A[4].size(): mt.set_shader_parameter("way", Vector4(A[4][0], A[4][1], A[4][2], A[4][3]))
	mi.material_override = mt; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if A[0] == 2 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.custom_aabb = AABB(Vector3(-30000, -5000, -30000), Vector3(60000, 12000, 60000)); add_child(mi); who[k] = [mi, mt]
func _company(c: Vector2i) -> Array: # who lives in this square
	var x := (c.x + .2 + .6 * hf(c.x, c.y, 91)) * S; var z := (c.y + .2 + .6 * hf(c.x, c.y, 92)) * S; var lx := x - org.x; var lz := z - org.y
	if hf(c.x, c.y, 93) > (.52 if only == "" else 2.): return []
	var y := w.height(lx, lz); if y < .5: return []
	var L: PackedStringArray = (only if only != "" else String(LIVES.get(main.env.region_at(Vector3(lx, y, lz)), LIVES[""]))).split(" ", false); if L.is_empty(): return []
	var k: String = L[int(hf(c.x, c.y, 94) * L.size()) % L.size()]; var A: Array = KIND[k]; if k in ["crab"] and y > 14. or k in ["penguin"] and y < .6: return []
	var n := int(lerpf(A[1], A[2] + .99, hf(c.x, c.y, 95))); var out := []; var dir := hf(c.x, c.y, 96) * 6.28; var wide: float = [4.5, 7., 5.][A[0]]
	for i in n:
		var a := i * 2.4 + dir; var r := wide * sqrt((i + .5) / n); var h := Vector3(lx + cos(a) * r, 0, lz + sin(a) * r); h.y = w.height(h.x, h.z); if h.y < .3: continue
		var g := Vector2(w.height(h.x + 1., h.z) - h.y, w.height(h.x, h.z + 1.) - h.y); if g.length() > .75 and A[0] == 2: continue
		if A[0] == 1: h.y += .95 + .7 * hf(c.x * 31 + i, c.y, 97)
		out.append([h, -1. if A.size() > 7 else 0., float((c.x * 7 + c.y * 13 + i * 37) & 511) + float(i & 1) * .0, dir + (i * .11 if A[0] == 0 else i * 2.1), g])
	return [k, out]
func _put(k: String) -> void:
	if not who.has(k): _make(k)
	var buf := PackedFloat32Array(); var n := 0
	for c in groups:
		if groups[c].is_empty() or groups[c][0] != k: continue
		for q in groups[c][1]: var h: Vector3 = q[0]; buf.append_array([1., 0., 0., h.x, 0., 1., 0., h.y, 0., 0., 1., h.z, q[1], q[2] + fposmod(q[3], TAU) / 7., q[4].x, q[4].y]); n += 1
	var mm: MultiMesh = who[k][0].multimesh; if mm.instance_count != n: mm.instance_count = n
	if n: mm.buffer = buf
	who[k][0].set_meta("n", n)
func update(d: float, p: Vector3) -> void:
	now += d; look -= d; var night: float = w.night
	visible = main.env.beyond.is_empty() and (main.deep == null or main.deep.at < 0)
	for k in who: var mi: MultiMeshInstance3D = who[k][0]; var A: String = KIND[k][6]; mi.visible = mi.get_meta("n", 0) > 0 and (A == "" or A == "d" and night < .6 or A == "n" and night > .35); if mi.visible: who[k][1].set_shader_parameter("now", now)
	if look > 0. or not visible or bare: return
	look = .08; var o: Vector2 = w.land.org if w.land else Vector2.ZERO
	if o != org: # the floor of the world has been moved under us
		for c in groups: if groups[c].size(): stale[groups[c][0]] = true
		org = o; groups = {}
	var at := Vector2i(floori((p.x + o.x) / S), floori((p.z + o.y) / S)); var made := 0
	for r in FAR + 1:
		for i in range(-r, r + 1): for j in range(-r, r + 1):
			var c := at + Vector2i(i, j); if maxi(absi(i), absi(j)) != r or groups.has(c) or made > 5: continue
			groups[c] = _company(c); made += 1; if groups[c].size(): stale[groups[c][0]] = true
	for c in groups.keys(): if maxi(absi(c.x - at.x), absi(c.y - at.y)) > FAR + 2:
		if groups[c].size(): stale[groups[c][0]] = true
		groups.erase(c)
	if not main.pl.cam_free: _startle(main.pl.global_position)
	for k in stale: _put(k)
	stale = {}
var scared := 0 # how many times something has flown up or run from us (for the checks)
var only := ""
func show_(k: String, p: Vector3, ago: float) -> void: # for pictures: nobody but these, startled so many seconds ago
	only = k; groups = {}; for z in who: who[z][0].multimesh.instance_count = 0; who[z][0].set_meta("n", 0)
	var o: Vector2 = w.land.org if w.land else Vector2.ZERO; org = o; var A: Array = KIND[k]; var out := []; var fw: Vector3 = -main.pl.cam.global_basis.z; fw.y = 0.; fw = fw.normalized(); var c: Vector3 = p + fw * [7., 4., 4.2][A[0]]
	for i in int(A[2]): var a := i * 2.4; var h: Vector3 = c + Vector3(cos(a), 0, sin(a)) * [3., 1.6, 1.5][A[0]] * sqrt((i + .5) / A[2]); h.y = w.height(h.x, h.z) + (.9 + .1 * (i % 5) if A[0] == 1 else .0); out.append([h, now - ago - i * .045 if ago >= 0. else 0., float(i * 37 % 511), -2.1 + i * (.02 if A[0] == 0 else 2.1), Vector2.ZERO])
	groups[Vector2i(floori((p.x + o.x) / S), floori((p.z + o.y) / S))] = [k, out]; _put(k); bare = true
func _startle(p: Vector3) -> void:
	var fast: float = clampf(main.pl.velocity.length() / 9., .35, 1.3) if not main.pl.cam_free else 1.
	for i in range(-1, 2): for j in range(-1, 2):
		var c := Vector2i(floori((p.x + org.x) / S) + i, floori((p.z + org.y) / S) + j); if not groups.has(c) or groups[c].is_empty(): continue
		var k: String = groups[c][0]; var A: Array = KIND[k]; var near: float = A[5] * fast; if near <= 0. or A[6] == "d" and w.night >= .6 or A[6] == "n" and w.night <= .35: continue
		var all: Array = groups[c][1]; var up := false
		for q in all:
			if q[1] > 0. and now > q[1] + A[4][3]: # it has come home, or got to where it was running
				if A[0] == 2: var e := Vector2(cos(q[3]), sin(q[3])) * float(A[4][2]); q[0].x += e.x; q[0].z += e.y; q[0].y = w.height(q[0].x, q[0].z); q[4] = Vector2(w.height(q[0].x + 1., q[0].z) - q[0].y, w.height(q[0].x, q[0].z + 1.) - q[0].y).limit_length(.8)
				q[1] = 0.; stale[k] = true
			if q[1] == 0. and (q[0] as Vector3).distance_squared_to(p) < near * near: up = true; if A[0] == 2: _run(q, p, A); stale[k] = true
		if up:
			scared += 1
			if A[0] == 0: # one goes, and they all go
				var v := Vector2(all[0][0].x - p.x, all[0][0].z - p.z).angle(); for n in all.size(): var q: Array = all[n]; if q[1] == 0.: q[3] = v + (n % 5 - 2) * .10; q[1] = now + .02 + n * .045
				stale[k] = true; Fx.sound(self, "flap", -9., 1.5 if A[3] > 3.5 else 1.1, all[0][0])
func _run(q: Array, p: Vector3, A: Array) -> void:
	var a := Vector2(q[0].x - p.x, q[0].z - p.z).angle() + sin(q[2]) * .7; var far_: float = A[4][2]
	for t in 5: # not into the water or up a wall
		var e := Vector2(cos(a), sin(a)); var h: float = w.height(q[0].x + e.x * far_, q[0].z + e.y * far_); if h > .4 and absf(h - q[0].y) < far_ * .6: q[4] = e * (h - q[0].y) / far_; break
		a += .8
	q[3] = fposmod(a, TAU); q[1] = now
