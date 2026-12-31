extends SceneTree
## Asks the wide world's own ground (shaders/land.glsl, before any town or road is cut into it) for its height at a list of places. tools/ways.py runs this.
##   godot --path game --script res://tools/ground_query.gd -- in.bin out.bin     (needs a graphics card, so not --headless)
## in: float32 x, z, cell, 0 for each place, whole metres; out: the same with the height in the last.
func _init() -> void:
	var a := OS.get_cmdline_user_args(); var q := FileAccess.get_file_as_bytes(a[0]); var n := q.size() / 16; var rd := RenderingServer.create_local_rendering_device(); var t0 := Time.get_ticks_msec()
	var raw := FileAccess.get_file_as_bytes("res://world/land.bin").decompress(512 * 512 * 33, FileAccess.COMPRESSION_DEFLATE); var L := 512 * 512 * 8
	var f := RDTextureFormat.new(); f.width = 1024; f.height = 1024; f.array_layers = 1; f.texture_type = RenderingDevice.TEXTURE_TYPE_2D_ARRAY; f.format = RenderingDevice.DATA_FORMAT_R32_SFLOAT; f.usage_bits = RenderingDevice.TEXTURE_USAGE_STORAGE_BIT
	var h := rd.texture_create(f, RDTextureView.new()); f.format = RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM; var l := rd.texture_create(f, RDTextureView.new())
	var g := RDTextureFormat.new(); g.width = 512; g.height = 512; g.array_layers = 2; g.texture_type = RenderingDevice.TEXTURE_TYPE_2D_ARRAY; g.format = RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT; g.usage_bits = RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_CAN_UPDATE_BIT
	var ft := rd.texture_create(g, RDTextureView.new(), [raw.slice(0, L), raw.slice(L, L * 2)]); var ss := RDSamplerState.new(); ss.mag_filter = RenderingDevice.SAMPLER_FILTER_LINEAR; ss.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR; var sm := rd.sampler_create(ss)
	const M := 1 << 20; var b := rd.storage_buffer_create(16 + M * 16); var sh := rd.shader_create_from_spirv((load("res://shaders/land.glsl") as RDShaderFile).get_spirv()); var U := []
	for v in [[RenderingDevice.UNIFORM_TYPE_IMAGE, 0, [h]], [RenderingDevice.UNIFORM_TYPE_IMAGE, 1, [l]], [RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE, 2, [sm, ft]], [RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER, 3, [b]]]:
		var u := RDUniform.new(); u.uniform_type = v[0]; u.binding = v[1]
		for id in v[2]: u.add_id(id)
		U.append(u)
	var st := rd.uniform_set_create(U, sh, 0); var pipe := rd.compute_pipeline_create(sh); var out := FileAccess.open(a[1], FileAccess.WRITE)
	for at in range(0, n, M):
		var m := mini(M, n - at); var hd := PackedByteArray(); hd.resize(16); hd.encode_s32(0, m); rd.buffer_update(b, 0, 16, hd); rd.buffer_update(b, 16, m * 16, q.slice(at * 16, (at + m) * 16)); var pc := PackedByteArray(); pc.resize(32); pc.encode_s32(12, 2)
		var c := rd.compute_list_begin(); rd.compute_list_bind_compute_pipeline(c, pipe); rd.compute_list_bind_uniform_set(c, st, 0); rd.compute_list_set_push_constant(c, pc, 32); rd.compute_list_dispatch(c, 128, ceili(m / 8192.), 1); rd.compute_list_end(); rd.submit(); rd.sync()
		out.store_buffer(rd.buffer_get_data(b, 16, m * 16))
	out.close(); print("asked %d places in %d ms" % [n, Time.get_ticks_msec() - t0]); quit()
