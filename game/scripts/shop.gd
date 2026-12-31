class_name Shop extends RefCounted
## One house in every town of the wide world is a shop: a hatter's, a map seller's, five more, one for each way of building (rooms in_WAY_s, tools/shops.py).
## Each sells two things to wear that are sold nowhere else (tools/wares.py), and one that came a long way and costs half as much again. A giant copy of the goods turns on a post outside. Home (home.gd) opens the door.
const WARES := {down = ["h_hive", "h_brim"], north = ["b_sledge", "h_peak"], sand = ["s_flask", "h_prism"], steppe = ["b_kite", "s_reel"], lamp = ["b_maps", "h_globe"], glow = ["b_jar", "s_caps"], kiln = ["s_door", "h_pot"]}
const KEEPER := {down = "the hatter", north = "the outfitter", sand = "the glass blower", steppe = "the kite maker", lamp = "the map seller", glow = "the light catcher", kiln = "the armourer"}
const SAYS := {down = ["That one suits you. They all suit you. I need the shelf.", "Mind the tall ones, they hold grudges."], north = ["Going up? Everybody says no, and then they buy rope.", "The goat is not for sale. The goat was very clear."],
	sand = ["Breathe out slowly near the blue ones.", "I have dropped only one, and I still think of it."], steppe = ["If it pulls, let it. It knows the way.", "Hold this a moment. No, with both hands."],
	lamp = ["Half of these roads are true. I sell you the other half cheaper.", "You are here. That much I am sure of."], glow = ["Keep your voice down, the evening stock is asleep.", "It is only borrowed light. Everything is."], kiln = ["Nobody has hit anybody with these for years. Lovely, isn't it.", "It will turn a dragon. The tulips are extra."]}
const WHERE := {down = "Goldenmere Downs and Bellwether Coast", north = "Highwinter and Ironmoor", sand = "Ochre Reach and Halcyon Shore", steppe = "Suncradle and the Violet Steppe", lamp = "Jadewater and Blossom Vale", glow = "Thornwick and Glimmerdeep", kiln = "Emberfall and the Cinder Barrens"}
static func house(u: Dictionary) -> int: # which house of a town it is: the one nearest the middle
	if not u.has("shop"):
		var best := -1; var bd := 1e9
		for i in u.plan.size():
			var q: Array = u.plan[i]; var l := Vector2(q[1], q[2]).length()
			if Home.lived(q[0]) and l < bd: bd = l; best = i
		u.shop = best
	return u.shop
static func maker(id: String) -> String: # the way of building whose shop has it
	for k in WARES: if id in WARES[k]: return k
	return ""
static func stock(way: String, seed_: int) -> Array: # what stands on the three stands
	var far := []; for k in WARES: if k != way: far.append_array(WARES[k])
	return WARES[way] + [far[absi(seed_ / 7) % far.size()]]
static func price(id: String, way: String) -> int: var p: int = Wear.ALL[id][2][1]; return p if id in WARES[way] else p * 3 / 2
static func piece(w: World, id: String, big: float) -> Node3D: # a thing on show, standing on its lowest point and turning about its middle
	var e: Dictionary = w.load_asset("wr_" + id); if not Foe.skinned.has(id): Foe.skinned[id] = true; for q in [e.mesh, e.det]: if q: w.skin_mesh(q)
	var h := Node3D.new(); var t := Node3D.new(); h.add_child(t); var b: AABB = e.mesh.get_aabb(); var s := big / maxf(b.size.x, maxf(b.size.y, b.size.z)); var c := b.get_center()
	for q in [e.mesh, e.det]: if q: var m := MeshInstance3D.new(); m.mesh = q; m.scale = Vector3.ONE * s; m.position = -Vector3(c.x, b.position.y, c.z) * s; t.add_child(m)
	t.set_meta("axis", "y"); t.set_meta("rate", .45); h.set_meta("tall", b.size.y * s); return h
static func sign_(w: World, T: Towns, u: Dictionary) -> void: # the post by the door, once a town stands
	u.signed = true; var i := house(u); if i < 0 or not Wear.has(WARES[u.town.way][0]) or not ResourceLoader.exists("res://models/shop_post.glb"): return
	var q: Array = u.plan[i]; var t: Dictionary = u.town; var c := T.where_(t, q[1], q[2]); var a: float = t.a + q[3]; var b: AABB = T.size[q[0]]; var f := Vector3(sin(a), 0, cos(a)); var r := Vector3(f.z, 0, -f.x)
	var p: Vector3 = Vector3(c.x - w.land.org.x, 0, c.y - w.land.org.y) + f * (b.end.z * q[4] + .5) + r * (b.get_center().x * q[4] + 2.1); p.y = w.height(p.x, p.z)
	var h := Node3D.new(); h.basis = Basis(Vector3.UP, a); h.position = p; T.add_child(h); var still := Node3D.new(); still.set_meta("axis", "y"); still.set_meta("rate", 0.); h.add_child(still); var e: Dictionary = w.load_asset("shop_post"); w.skin_mesh(e.mesh)
	for m_ in [e.mesh, e.det]: if m_: var m := MeshInstance3D.new(); m.mesh = m_; m.visibility_range_end = 260.; h.add_child(m)
	var g := piece(w, WARES[t.way][1 if t.way == "kiln" else 0], 1.5); g.position = p + h.basis * Vector3(0, 3.76 - g.get_meta("tall"), 1.3); T.add_child(g); u.turn.append(h); u.turn.append(g)
	var l := OmniLight3D.new(); l.light_color = Color("ffb868"); l.omni_range = 7.; l.light_energy = 1.4; l.distance_fade_enabled = true; l.distance_fade_begin = 50.; l.distance_fade_length = 30.; l.position = Vector3(0, 3.6, .8); h.add_child(l)
