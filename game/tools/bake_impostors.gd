extends SceneTree
## Photographs trees for the far distance. For each model: 8 x 8 views over the upper hemisphere (hemi-octahedral), once as colour + coverage,
## once as object-space normal + occlusion. tools/impostors.py runs this on the software renderer and packs the result into texture arrays.
const N := 8
const PX := 4096
const LEAF := """shader_type spatial;render_mode unshaded,cull_disabled;global uniform sampler2D cards_tex:source_color,filter_linear_mipmap,repeat_disable;uniform int mode=0;varying vec3 on;
void vertex(){on=NORMAL;}
void fragment(){vec4 c=textureLod(cards_tex,UV,min(textureQueryLod(cards_tex,UV).x,2.));vec2 cu=vec2(fract(UV.x*8.),UV.y);vec2 ce=smoothstep(vec2(0.),vec2(.03),cu)*smoothstep(vec2(1.),vec2(.97),cu);if(c.a*ce.x*ce.y<.42)discard;ALBEDO=mode==0?c.rgb*COLOR.rgb:mode==1?normalize(on)*.5+.5:vec3(COLOR.a);}"""
const SURF := """shader_type spatial;render_mode unshaded,cull_back;global uniform sampler2DArray atlas_alb:source_color,filter_linear_mipmap_anisotropic,repeat_enable;uniform int mode=0;varying vec3 on;varying flat float layer;
void vertex(){on=NORMAL;layer=floor(UV2.x+.5);}
void fragment(){ALBEDO=mode==0?texture(atlas_alb,vec3(UV,layer)).rgb*COLOR.rgb:mode==1?normalize(on)*.5+.5:vec3(COLOR.a);}"""
func dir(i: int, j: int) -> Vector3:
	var u := i / float(N - 1) * 2. - 1.; var v := j / float(N - 1) * 2. - 1.; var p := Vector2(u + v, u - v) * .5; return Vector3(p.x, 1. - absf(p.x) - absf(p.y), p.y).normalized()
func _init() -> void: _go()
func _go() -> void:
	await process_frame
	var a := OS.get_cmdline_user_args(); var out: String = a[0]; var info := {}
	var vp := SubViewport.new(); vp.size = Vector2i(PX, PX); vp.transparent_bg = true; vp.use_hdr_2d = true; vp.own_world_3d = true; vp.render_target_update_mode = SubViewport.UPDATE_DISABLED; root.add_child(vp)
	var cam := Camera3D.new(); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; vp.add_child(cam); cam.current = true
	var mats := {}
	for k in {"l": LEAF, "s": SURF}: var sh := Shader.new(); sh.code = {"l": LEAF, "s": SURF}[k]; var m := ShaderMaterial.new(); m.shader = sh; mats[k] = m
	for nm in a.slice(1):
		var s: Node = (load("res://models/%s.glb" % nm) as PackedScene).instantiate(); var mesh: Mesh
		for c in s.get_children(): if c is MeshInstance3D and c.name == "mesh": mesh = c.mesh.duplicate()
		s.free(); var P := PackedVector3Array()
		for i in mesh.get_surface_count():
			var mt := mesh.surface_get_material(i); mesh.surface_set_material(i, mats["l" if mt and mt.resource_path.contains("leaf") else "s"]); P.append_array(mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX])
		var lo := Vector3(1e9, 0, 1e9); var hi := Vector3(-1e9, -1e9, -1e9)
		for p in P: lo = Vector3(minf(lo.x, p.x), 0, minf(lo.z, p.z)); hi = hi.max(p)
		var ct := (lo + hi) * .5; var r := 0.
		for p in P: if p.y > -.1: r = maxf(r, p.distance_to(ct))
		r *= 1.01; var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = mesh; mm.instance_count = N * N
		for j in N: for i in N:
			var d := dir(i, j); var x := Vector3.UP.cross(d); x = Vector3.RIGHT if x.length() < .01 else x.normalized(); var y := d.cross(x); var b := Basis(x, y, d).transposed()
			mm.set_instance_transform(j * N + i, Transform3D(b, b * -ct + Vector3((i + .5) * 2. * r, -(j + .5) * 2. * r, 0)))
		var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.lod_bias = 128.; vp.add_child(mi); cam.size = N * 2. * r; cam.position = Vector3(N * r, -N * r, r * 3.); cam.near = .1; cam.far = r * 6.
		for mode in 3:
			for k in mats: mats[k].set_shader_parameter("mode", mode)
			vp.render_target_update_mode = SubViewport.UPDATE_ONCE; await process_frame; await RenderingServer.frame_post_draw; await process_frame
			var im := vp.get_texture().get_image(); im.convert(Image.FORMAT_RGBAF); var f := FileAccess.open("%s/%s_%d.raw" % [out, nm, mode], FileAccess.WRITE); f.store_buffer(im.get_data()); f.close()
		info[nm] = [ct.x, ct.y, ct.z, r]; mi.free(); print("shot ", nm)
	var f := FileAccess.open(out + "/info.json", FileAccess.WRITE); f.store_string(JSON.stringify(info)); f.close(); quit()
