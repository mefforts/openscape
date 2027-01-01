@tool
extends EditorScenePostImport
## Swaps glTF placeholder materials for the shared world materials and bakes collision shapes at import time.
const M := {"s": "surface", "l": "leaf", "f": "facade", "g": "glass", "h": "holo", "e": "energy"}
const CUT := {"castle_front": 36., "castle_market": 20., "castle_terrace": 30., "castle_village": 36., "castle_walls": 40., "castle_spires": 30.} # so large that every shadow map would hold the whole of them: cut into blocks of so many metres
func _post_import(scene: Node) -> Object:
	var fit: Dictionary = {}; if FileAccess.file_exists("res://world/matched.json"): fit = JSON.parse_string(FileAccess.get_file_as_string("res://world/matched.json")).get(get_source_file().get_file().get_basename(), {}) # tools/match.py
	for c in scene.find_children("*", "MeshInstance3D", true, false):
		var m: Mesh = c.mesh
		if c.name == "col": scene.set_meta("shape", m.create_trimesh_shape()); c.get_parent().remove_child(c); c.free(); continue
		for i in m.get_surface_count(): var o := m.surface_get_material(i); m.surface_set_material(i, load("res://materials/%s.tres" % M.get(o.resource_name if o else "s", "surface")))
		var n := get_source_file().get_file().get_basename()
		if fit.has(String(c.name)) and c.mesh != null and not (c.get_parent().has_node("mesh") and c.get_parent().get_node("mesh").mesh == c.mesh): c.mesh = _fitted(m, fit[String(c.name)])
		if c.name == "mesh" and CUT.has(n): scene.set_meta("parts", _cut(m, CUT[n]))
	return scene

func _fitted(m: ArrayMesh, k: Array) -> ArrayMesh: # the same shape in another shade, its leaves larger or smaller
	var out := ArrayMesh.new(); var S: Array = m.get("_surfaces").duplicate(true); var leaf: Shader = load("res://shaders/leaf.gdshader")
	for i in S.size():
		var mt := m.surface_get_material(i); var is_leaf: bool = mt is ShaderMaterial and mt.shader == leaf
		if is_leaf and absf(float(k[3]) - 1.) > .01:
			var A := m.surface_get_arrays(i); var v: PackedVector3Array = A[Mesh.ARRAY_VERTEX]; var ix: PackedInt32Array = A[Mesh.ARRAY_INDEX]; var of := PackedInt32Array(); for j in v.size(): of.append(j)
			var moved := true
			while moved:
				moved = false
				for t in range(0, ix.size(), 3):
					var lo := mini(of[ix[t]], mini(of[ix[t + 1]], of[ix[t + 2]])); for j in 3: if of[ix[t + j]] != lo: of[ix[t + j]] = lo; moved = true
			var sum := {}; for j in v.size(): var q: Array = sum.get(of[j], [Vector3.ZERO, 0]); sum[of[j]] = [q[0] + v[j], q[1] + 1]
			for j in v.size(): var q: Array = sum[of[j]]; if q[1] < 33: var c: Vector3 = q[0] / q[1]; v[j] = c + (v[j] - c) * float(k[3])
			A[Mesh.ARRAY_VERTEX] = v; var C: PackedColorArray = A[Mesh.ARRAY_COLOR]; for j in C.size(): C[j] = Color(minf(C[j].r * k[0], 1.), minf(C[j].g * k[1], 1.), minf(C[j].b * k[2], 1.), C[j].a)
			A[Mesh.ARRAY_COLOR] = C; out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A, [], {}, m.surface_get_format(i) & Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES); out.surface_set_material(out.get_surface_count() - 1, mt); continue
		if m.surface_get_format(i) & Mesh.ARRAY_FORMAT_COLOR:
			var d: PackedByteArray = S[i].attribute_data; var n: int = S[i].vertex_count; var fm: int = S[i].format; var st := RenderingServer.mesh_surface_get_format_attribute_stride(fm, n); var at := RenderingServer.mesh_surface_get_format_offset(fm, n, RenderingServer.ARRAY_COLOR)
			for j in n: for e in 3: var b := j * st + at + e; d[b] = clampi(roundi(d[b] * float(k[e])), 0, 255)
			S[i].attribute_data = d
		var one := out.get("_surfaces") as Array; one.append(S[i]); out.set("_surfaces", one)
	return out

func _cut(m: Mesh, size: float) -> Array: # by the middle of each triangle
	var cells := {}
	for i in m.get_surface_count():
		var A := m.surface_get_arrays(i); var v: PackedVector3Array = A[Mesh.ARRAY_VERTEX]; var ix: PackedInt32Array = A[Mesh.ARRAY_INDEX]; var by := {}
		for t in range(0, ix.size(), 3):
			var q := (v[ix[t]] + v[ix[t + 1]] + v[ix[t + 2]]) / 3.; var k := Vector2i(floori(q.x / size), floori(q.z / size))
			if not by.has(k): by[k] = []
			by[k].append(t)
		for k in by:
			var to := {}; var nx := PackedInt32Array(); var from := PackedInt32Array()
			for t in by[k]:
				for j in 3:
					var a: int = ix[t + j]
					if not to.has(a): to[a] = from.size(); from.append(a)
					nx.append(to[a])
			var B := []; B.resize(Mesh.ARRAY_MAX); B[Mesh.ARRAY_INDEX] = nx
			for s in Mesh.ARRAY_MAX:
				if s == Mesh.ARRAY_INDEX or A[s] == null or A[s].size() == 0: continue
				var w: int = A[s].size() / v.size(); var d = A[s].duplicate(); d.resize(from.size() * w)
				for p in from.size(): for x in w: d[p * w + x] = A[s][from[p] * w + x]
				B[s] = d
			if not cells.has(k): cells[k] = ArrayMesh.new()
			var f := 0; for s in 4: if A[Mesh.ARRAY_CUSTOM0 + s] != null: f |= (m.surface_get_format(i) & (Mesh.ARRAY_FORMAT_CUSTOM_MASK << (Mesh.ARRAY_FORMAT_CUSTOM_BASE + s * Mesh.ARRAY_FORMAT_CUSTOM_BITS)))
			cells[k].add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, B, [], {}, f); cells[k].surface_set_material(cells[k].get_surface_count() - 1, m.surface_get_material(i))
	return cells.values()
