class_name Contact extends CompositorEffect
## Shade where things meet (shaders/contact.glsl). The engine's own wants every surface drawn a second time for its slopes, 2.2 ms on a laptop 4050; this reads them from the depths, which are there already.
var reach := 1.5 # metres
var force := 2.6
var fade := 160. # metres, gone by here
var rd: RenderingDevice
var sh: RID; var pipe: RID; var out: RID; var spare: RID; var near_: RID; var had := Vector2i.ZERO
func _init() -> void:
	effect_callback_type = CompositorEffect.EFFECT_CALLBACK_TYPE_POST_TRANSPARENT; access_resolved_color = true; access_resolved_depth = true
	RenderingServer.call_on_render_thread(func():
		rd = RenderingServer.get_rendering_device(); if not rd: return
		sh = rd.shader_create_from_spirv((load("res://shaders/contact.glsl") as RDShaderFile).get_spirv()); pipe = rd.compute_pipeline_create(sh); near_ = rd.sampler_create(RDSamplerState.new()))
func _notification(w: int) -> void:
	if w == NOTIFICATION_PREDELETE and rd: for r in [sh, near_, out, spare]: if r.is_valid(): rd.free_rid(r)
func _tex(b: int, r: RID) -> RDUniform: var u := RDUniform.new(); u.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE; u.binding = b; u.add_id(near_); u.add_id(r); return u
func _img(b: int, r: RID) -> RDUniform: var u := RDUniform.new(); u.uniform_type = RenderingDevice.UNIFORM_TYPE_IMAGE; u.binding = b; u.add_id(r); return u
func _render_callback(_t: int, data: RenderData) -> void:
	if not rd or not pipe.is_valid(): return
	var b := data.get_render_scene_buffers() as RenderSceneBuffersRD; var s := b.get_internal_size() if b else Vector2i.ZERO
	if s.x < 16 or s.y < 16: return
	var g := Vector2i((s.x + 1) / 2, (s.y + 1) / 2)
	if g != had:
		had = g; var f := RDTextureFormat.new(); f.width = g.x; f.height = g.y; f.format = RenderingDevice.DATA_FORMAT_R16G16_SFLOAT; f.usage_bits = RenderingDevice.TEXTURE_USAGE_STORAGE_BIT | RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
		if not spare.is_valid(): var f1 := RDTextureFormat.new(); f1.width = 1; f1.height = 1; f1.format = f.format; f1.usage_bits = f.usage_bits; spare = rd.texture_create(f1, RDTextureView.new())
		var old := out; out = rd.texture_create(f, RDTextureView.new()); if old.is_valid(): rd.free_rid(old)
	var pr := data.get_render_scene_data().get_cam_projection(); var deep := b.get_depth_layer(0); var pic := b.get_color_layer(0)
	for i in 2:
		var pc := PackedByteArray(); pc.resize(48); var q := [s.x, s.y, 1. / pr.x.x, 1. / absf(pr.y.y), pr.get_z_near(), pr.get_z_far(), reach, force]
		for k in 8: pc.encode_float(k * 4, q[k])
		pc.encode_s32(32, i); pc.encode_float(36, fade)
		var l := rd.compute_list_begin(); rd.compute_list_bind_compute_pipeline(l, pipe); rd.compute_list_bind_uniform_set(l, UniformSetCacheRD.get_cache(sh, 0, [_tex(0, deep), _img(1, out if i == 0 else spare), _tex(2, out if i == 1 else deep), _img(3, pic)]), 0)
		rd.compute_list_set_push_constant(l, pc, 48); var n := g if i == 0 else s; rd.compute_list_dispatch(l, (n.x + 7) / 8, (n.y + 7) / 8, 1); rd.compute_list_end()
