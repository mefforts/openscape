@tool
extends EditorScenePostImport
## Swaps glTF placeholder materials for the shared world materials and bakes collision shapes at import time.
const M := {"s": "surface", "l": "leaf", "f": "facade", "g": "glass", "h": "holo", "e": "energy"}
const CUT := {"castle_front": 36., "castle_market": 20., "castle_terrace": 30., "castle_village": 36., "castle_walls": 40., "castle_spires": 30.} # so large that every shadow map would hold the whole of them: cut into blocks of so many metres
func _post_import(scene: Node) -> Object:
	for c in scene.find_children("*", "MeshInstance3D", true, false):
		var m: Mesh = c.mesh
		if c.name == "col": scene.set_meta("shape", m.create_trimesh_shape()); c.get_parent().remove_child(c); c.free(); continue
		for i in m.get_surface_count(): var o := m.surface_get_material(i); m.surface_set_material(i, load("res://materials/%s.tres" % M.get(o.resource_name if o else "s", "surface")))
		var n := get_source_file().get_file().get_basename()
		if c.name == "mesh" and CUT.has(n): scene.set_meta("parts", _cut(m, CUT[n]))
	return scene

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
