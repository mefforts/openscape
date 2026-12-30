class_name Rates extends CompositorEffect
## Looks at the finished picture and tells the graphics card which parts of the next one can be shaded two or four pixels at a time (variable rate shading).
## Outlines are not affected: only the colour inside a surface is worked out less often, and only where shaders/rates.glsl finds nothing to lose.
var lim := .012 # how unlike two neighbouring pixels may be, on a scale from black to white
var deep := .30 # below this part of it, sixteen pixels at once
var tex := Texture2DRD.new()
var rd: RenderingDevice
var sh: RID; var pipe: RID; var out: RID; var samp: RID; var had := Vector2i.ZERO; var was := Vector3.FORWARD
func _init() -> void:
	effect_callback_type = CompositorEffect.EFFECT_CALLBACK_TYPE_POST_TRANSPARENT; access_resolved_color = true
	RenderingServer.call_on_render_thread(func():
		rd = RenderingServer.get_rendering_device(); if not rd: return
		sh = rd.shader_create_from_spirv((load("res://shaders/rates.glsl") as RDShaderFile).get_spirv()); pipe = rd.compute_pipeline_create(sh); samp = rd.sampler_create(RDSamplerState.new()))
func _notification(w: int) -> void:
	if w == NOTIFICATION_PREDELETE and rd: for r in [sh, samp, out]: if r.is_valid(): rd.free_rid(r)
func _render_callback(_t: int, data: RenderData) -> void:
	if not rd or not pipe.is_valid(): return
	var b := data.get_render_scene_buffers() as RenderSceneBuffersRD; var s := b.get_internal_size() if b else Vector2i.ZERO
	if s.x < 16 or s.y < 16: return
	var g := Vector2i((s.x + 15) / 16, (s.y + 15) / 16)
	if g != had:
		had = g; var f := RDTextureFormat.new(); f.width = g.x; f.height = g.y; f.format = RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM
		f.usage_bits = RenderingDevice.TEXTURE_USAGE_STORAGE_BIT | RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_TO_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT
		var old := out; out = rd.texture_create(f, RDTextureView.new()); rd.texture_clear(out, Color(0, 0, 0, 1), 0, 1, 0, 1); tex.texture_rd_rid = out
		if old.is_valid(): rd.free_rid(old)
	var a := RDUniform.new(); a.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE; a.binding = 0; a.add_id(samp); a.add_id(b.get_color_layer(0))
	var c := RDUniform.new(); c.uniform_type = RenderingDevice.UNIFORM_TYPE_IMAGE; c.binding = 1; c.add_id(out)
	var sd := data.get_render_scene_data(); var now := sd.get_cam_transform().basis; var d := now.inverse() * was; was = -now.z; var pr := sd.get_cam_projection(); var go := Vector2i.ZERO
	if d.z < -.2: go = Vector2i(roundi(d.x / -d.z * pr.x.x * s.x * .5), roundi(d.y / d.z * absf(pr.y.y) * s.y * .5))
	else: go = Vector2i(9999, 0)
	var pc := PackedByteArray(); pc.resize(32); pc.encode_s32(16, go.x); pc.encode_s32(20, go.y); pc.encode_s32(0, s.x); pc.encode_s32(4, s.y); pc.encode_float(8, lim); pc.encode_float(12, deep)
	var l := rd.compute_list_begin(); rd.compute_list_bind_compute_pipeline(l, pipe); rd.compute_list_bind_uniform_set(l, UniformSetCacheRD.get_cache(sh, 0, [a, c]), 0); rd.compute_list_set_push_constant(l, pc, 32); rd.compute_list_dispatch(l, (g.x + 7) / 8, (g.y + 7) / 8, 1); rd.compute_list_end()
func shares() -> String: ## for tuning: how many tiles in a hundred are shaded pixel by pixel, in pairs, in squares, by sixteens
	if not rd or not out.is_valid(): return "off"
	var d := rd.texture_get_data(out, 0); var n := [0, 0, 0, 0]
	for i in range(0, d.size(), 4): n[3 if d[i] > 200 else int(d[i] > 100) + int(d[i + 1] > 100)] += 1
	return "full %d%%  pairs %d%%  squares %d%%  sixteens %d%%" % n.map(func(q): return roundi(400. * q / d.size()))
