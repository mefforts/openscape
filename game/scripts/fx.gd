class_name Fx extends RefCounted
static var cache := {}
static func sound(n: Node, name: String, db := 0., pitch := 1., at = null) -> void:
	var s: AudioStream = load("res://audio/%s.wav" % name); var p
	if at != null: p = AudioStreamPlayer3D.new(); p.unit_size = 9.; p.max_distance = 90.
	else: p = AudioStreamPlayer.new()
	p.stream = s; p.volume_db = db; p.pitch_scale = pitch; n.get_tree().root.add_child(p)
	if at != null: p.global_position = at
	p.play(); p.finished.connect(p.queue_free)
static func tex(kind: String) -> Texture2D:
	if cache.has(kind): return cache[kind]
	if kind == "spray": # flung water: many drops thinning outward, over a little mist
		var im := Image.create(96, 96, true, Image.FORMAT_RGBA8); var rn := RandomNumberGenerator.new(); rn.seed = 9; var acc := PackedFloat32Array(); acc.resize(9216)
		for y in 96: for x in 96: acc[y * 96 + x] = .17 * pow(maxf(1. - Vector2(x - 48, y - 48).length() / 46., 0.), 1.3)
		for i in 210:
			var c := Vector2.from_angle(rn.randf() * TAU) * 43. * sqrt(rn.randf()) * rn.randf_range(.45, 1.) + Vector2(48, 48); var q := rn.randf_range(.8, 3.1)
			for y in range(maxi(int(c.y - q), 0), mini(int(c.y + q) + 2, 96)): for x in range(maxi(int(c.x - q), 0), mini(int(c.x + q) + 2, 96)): acc[y * 96 + x] += .8 * clampf(1.2 - Vector2(x, y).distance_to(c) / q, 0., 1.)
		for y in 96: for x in 96: im.set_pixel(x, y, Color(1, 1, 1, minf(acc[y * 96 + x], 1.)))
		im.generate_mipmaps(); cache[kind] = ImageTexture.create_from_image(im); return cache[kind]
	var g := GradientTexture2D.new(); g.width = 64; g.height = 64; g.fill = GradientTexture2D.FILL_RADIAL; g.fill_from = Vector2(.5, .5); g.fill_to = Vector2(1, .5); var r := Gradient.new(); r.colors = PackedColorArray([Color(1, 1, 1, 1), Color(1, 1, 1, .55 if kind == "soft" else 1.), Color(1, 1, 1, 0)]); r.offsets = PackedFloat32Array([0, .35 if kind == "soft" else .7, .96]); g.gradient = r; cache[kind] = g; return g
## one-call particle burst. o: n,col,col2,size,speed,spread,dir,grav,life,glow,kind(soft|chip|leaf),loop,box,grow
static func burst(par: Node, at: Vector3, o: Dictionary) -> GPUParticles3D:
	var p := GPUParticles3D.new(); var m := ParticleProcessMaterial.new(); var k: String = o.get("kind", "soft"); var loop: bool = o.get("loop", false)
	p.amount = o.get("n", 20); p.lifetime = o.get("life", 1.); p.one_shot = not loop; p.explosiveness = 0. if loop else o.get("expl", .95); m.direction = o.get("dir", Vector3.UP); m.spread = o.get("spread", 60.); var sp: float = o.get("speed", 3.); m.initial_velocity_min = sp * o.get("slow", .45); m.initial_velocity_max = sp; m.gravity = o.get("grav", Vector3(0, -9, 0)); m.damping_min = o.get("damp", 0.); m.damping_max = m.damping_min
	m.angle_min = -180; m.angle_max = 180; m.angular_velocity_min = -280; m.angular_velocity_max = 280
	if o.has("box"): m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; m.emission_box_extents = o.box
	var s: float = o.get("size", .1); m.scale_min = s * .5; m.scale_max = s; var cv := Curve.new(); cv.add_point(Vector2(0, o.get("start", 1.))); cv.add_point(Vector2(1, o.get("grow", .0))); cv.max_value = 4; var ct := CurveTexture.new(); ct.curve = cv; m.scale_curve = ct
	var c: Color = o.get("col", Color.WHITE); var g := Gradient.new(); g.colors = PackedColorArray([c, o.get("col2", c), Color(o.get("col2", c), 0)]); g.offsets = PackedFloat32Array([0, .6, 1]); var gt := GradientTexture1D.new(); gt.gradient = g; gt.use_hdr = true; m.color_ramp = gt; p.process_material = m
	var mt := StandardMaterial3D.new(); mt.vertex_color_use_as_albedo = true; mt.cull_mode = BaseMaterial3D.CULL_DISABLED
	if k == "chip": var b := BoxMesh.new(); b.size = Vector3(1, .35, .6); mt.roughness = .9; b.material = mt; p.draw_pass_1 = b; m.particle_flag_rotate_y = true
	else:
		mt.albedo_texture = tex(k if k in ["soft", "spray"] else "hard"); mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; mt.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; mt.billboard_keep_scale = o.get("scaled", true); mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED if o.get("glow", false) else BaseMaterial3D.SHADING_MODE_PER_VERTEX
		if o.get("glow", false): mt.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		else: mt.proximity_fade_enabled = true; mt.proximity_fade_distance = .4
		var q := QuadMesh.new(); q.size = Vector2.ONE if k != "leaf" else Vector2(1, .5); q.material = mt; p.draw_pass_1 = q
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; p.visibility_aabb = AABB(Vector3(-12, -8, -12), Vector3(24, 22, 24)); par.add_child(p); p.global_position = at; p.emitting = true
	if not loop and not o.get("keep", false): p.finished.connect(p.queue_free)
	return p
static func flash(par: Node, at: Vector3, c: Color, e: float, r: float, t: float) -> void:
	var l := OmniLight3D.new(); l.light_color = c; l.light_energy = e; l.omni_range = r; par.add_child(l); l.global_position = at; var tw := l.create_tween(); tw.tween_property(l, "light_energy", 0., t); tw.tween_callback(l.queue_free)
static func ring(par: Node, at: Vector3, c: Color, r: float, t: float) -> void:
	var m := MeshInstance3D.new(); var q := TorusMesh.new(); q.inner_radius = .93; q.outer_radius = 1.; q.rings = 40; q.ring_segments = 4; var mt := StandardMaterial3D.new(); mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; mt.albedo_color = c; q.material = mt; m.mesh = q; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; par.add_child(m); m.global_position = at; m.scale = Vector3(.1, .1, .1); var tw := m.create_tween().set_parallel(); tw.tween_property(m, "scale", Vector3(r, .2, r), t).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD); tw.tween_property(mt, "albedo_color:a", 0., t); tw.chain().tween_callback(m.queue_free)
