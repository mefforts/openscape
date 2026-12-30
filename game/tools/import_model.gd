@tool
extends EditorScenePostImport
## Swaps glTF placeholder materials for the shared world materials and bakes collision shapes at import time.
const M := {"s": "surface", "l": "leaf", "f": "facade", "g": "glass", "h": "holo", "e": "energy"}
func _post_import(scene: Node) -> Object:
	for c in scene.find_children("*", "MeshInstance3D", true, false):
		var m: Mesh = c.mesh
		if c.name == "col": scene.set_meta("shape", m.create_trimesh_shape()); c.get_parent().remove_child(c); c.free(); continue
		for i in m.get_surface_count(): var o := m.surface_get_material(i); m.surface_set_material(i, load("res://materials/%s.tres" % M.get(o.resource_name if o else "s", "surface")))
	return scene
