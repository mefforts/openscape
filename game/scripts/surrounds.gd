class_name Surrounds
## The land round each wonder: what was thrown up or sunk when it came to rest, the path to it, what people have stood there since, and the rocks and trees that have grown in (world/surrounds.json, tools/surrounds.py).
## ways.gd sends the path and the swells to the ground, wilds.gd sows the trees and rocks, towns.gd stands up the pieces along with the wonder itself.
static var at := {} # number among Finds.all -> {foot, track: rows for Ways, swell: rows for Ways, put}
static var grow := {} # square of 128 m -> [[model, x, z, turned, size, sunk], ...]
## and the countries two and a half kilometres across that belong to the great ruins and the landmarks (world/precincts.json, tools/precincts.py)
static var wide: Array[Dictionary] = [] # {x, z, r, track, swell, broad: the swells that are seen from far off, level, parts: [{x, z, put}, ...]}
static func load_() -> void:
	if at.size() or not FileAccess.file_exists("res://world/surrounds.json"): return
	for q: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://world/surrounds.json")):
		var t := PackedFloat32Array(); var s := PackedFloat32Array()
		for v: Array in q.track: t.append_array([v[0], v[1], v[2], v[3]])
		for v: Array in q.swell: s.append_array([v[0], v[1], v[2], 4000. + v[3]])
		at[int(q.i)] = {foot = float(q.foot), track = t, swell = s, put = q.put}
		for v: Array in q.grow: (grow.get_or_add(Vector2i(floori(v[1] / 128.), floori(v[2] / 128.)), []) as Array).append(v)
	if not FileAccess.file_exists("res://world/precincts.json"): return
	for q: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://world/precincts.json")):
		var t := PackedFloat32Array(); var s := PackedFloat32Array(); var b := PackedFloat32Array(); var l := PackedFloat32Array()
		for o: Array in q.track: for v: Array in o: t.append_array([v[0], v[1], v[2], v[3]])
		for v: Array in q.swell:
			s.append_array([v[0], v[1], v[2], 4000. + v[3]]); if v[3] > 45.: b.append_array([v[0], v[1], v[2], 4000. + v[3]])
		for v: Array in q.level: l.append_array([v[0], v[1], v[2], 3000. + v[3]])
		wide.append({x = float(q.x), z = float(q.z), r = 420. if q.mark else 1500., track = t, swell = s, broad = b, level = l, parts = q.parts})
		for v: Array in q.grow: (grow.get_or_add(Vector2i(floori(v[1] / 128.), floori(v[2] / 128.)), []) as Array).append(v)
	under(); cities(); realms()
## The quarters round the old middle of the chief towns (world/cities.json and .bin, tools/cities.py): streets, squares, houses, walls
static var city := {} # number of a town -> its entry in `wide`
static func cities() -> void:
	if not FileAccess.file_exists("res://world/cities.json") or OS.has_environment("NOCITIES"): return
	var js: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://world/cities.json")); var B := FileAccess.get_file_as_bytes("res://world/cities.bin").to_float32_array()
	for q: Dictionary in js.towns:
		var t := PackedFloat32Array(); var l := PackedFloat32Array(); var s := PackedFloat32Array(); var c := PackedFloat32Array(); var P := []
		for o: Array in q.track: for v: Array in o: t.append_array([v[0], v[1], v[2], v[3]])
		for v: Array in q.level: l.append_array([v[0], v[1], v[2], 3000. + v[3]])
		for v: Array in q.disc: s.append_array([v[0], v[1], v[2], 1000. + v[3]])
		for v: Array in q.clear: c.append_array([v[0], v[1], v[2], 1000. + v[3]])
		for v: Array in q.parts: P.append({x = float(v[0]), z = float(v[1]), put = B.slice(int(v[2]) * 9, int(v[2] + v[3]) * 9)})
		var e := {x = float(q.x), z = float(q.z), r = float(q.r), track = t, swell = s, broad = PackedFloat32Array(), level = l, clear = c, parts = P, names = js.names, walks = q.walks, squares = q.disc, nof = q.nof, paint = float(q.paint), city = int(q.i)}
		wide.append(e); city[int(q.i)] = e
		for v: Array in q.grow: (grow.get_or_add(Vector2i(floori(v[1] / 128.), floori(v[2] / 128.)), []) as Array).append(v)
static func realms() -> void: # the land of somebody else's countries (world/realms.json, tools/realms.py)
	for q: Dictionary in Realms.load_():
		var t := PackedFloat32Array(); var s := PackedFloat32Array(); var b := PackedFloat32Array(); var l := PackedFloat32Array()
		for o: Array in q.track: for v: Array in o: t.append_array([v[0], v[1], v[2], v[3]])
		for v: Array in q.swell:
			s.append_array([v[0], v[1], v[2], 4000. + v[3]]); if v[3] > 45.: b.append_array([v[0], v[1], v[2], 4000. + v[3]])
		for v: Array in q.level: l.append_array([v[0], v[1], v[2], 3000. + v[3]])
		for v: Array in q.get("pits", []): l.append_array([v[0], v[1], v[2], 5000. + v[3]])
		wide.append({x = float(q.x), z = float(q.z), r = 1500., track = t, swell = s, broad = b, level = l, parts = q.parts, clear = PackedFloat32Array([q.x, 0., q.z, 1000. + float(q.get("open", q.room * .9))]), realm = true})
		for v: Array in q.grow: (grow.get_or_add(Vector2i(floori(v[1] / 128.), floori(v[2] / 128.)), []) as Array).append(v)
static func under() -> void: # the ground before the doors of the halls below (world/tombs.json)
	if not FileAccess.file_exists("res://world/tombs.json"): return
	for q: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://world/tombs.json")):
		var t := PackedFloat32Array(); var l := PackedFloat32Array(); var c := PackedFloat32Array()
		for v: Array in q.track: t.append_array([v[0], v[1], v[2], v[3]])
		for v: Array in q.level: l.append_array([v[0], v[1], v[2], 3000. + v[3]]); c.append_array([v[0], v[1], v[2], 1000. + v[3] * .92])
		wide.append({x = float(q.org[0]), z = float(q.org[2]), r = 440., track = t, swell = PackedFloat32Array(), broad = PackedFloat32Array(), level = l, clear = c, parts = []})
static func about(x: float, z: float, r: float, out: PackedFloat32Array) -> void: # rows for Ways.within
	for q in wide:
		if absf(q.x - x) > r + q.r or absf(q.z - z) > r + q.r: continue
		if r >= 1000.:
			if r < 8400.: out.append_array(q.level); out.append_array(q.swell if r < 4300. else q.broad); if r < 4300.: out.append_array(q.track)
			continue
		out.append_array(q.track); out.append_array(q.get("clear", PackedFloat32Array()))
		if q.has("city"): continue
		if q.r > 1000.: for i in range(0, q.track.size(), 12): if absf(q.track[i] - x) < r + 40. and absf(q.track[i + 2] - z) < r + 40.: out.append_array([q.track[i], 0., q.track[i + 2], 1031.]) # the way in lies open
		for p: Dictionary in q.parts: if absf(p.x - x) < r + 320. and absf(p.z - z) < r + 320.: for e: Array in p.put: if absf(e[1] - x) < r + 50. and absf(e[2] - z) < r + 50.: out.append_array([e[1], 0., e[2], 1001.5 if e[7] < 9. else 1000. + e[7] * .8])
