extends Node3D
## The quarrel in the middle of the Forsworn Span. Each end sends what it has along the bridge, and at the heart of the coil the two rivers meet and push.
## tools/quarrel.py writes the bridge's own line to world/quarrel.json. Everything follows one clock, so a picture of a moment is always the same.
const GOLD := Color(1., .60, .17)
const FEL := Color(.30, 1., .08)
const ROUND := 14. # seconds between one side's waves; the other's come half-way between
var hub := Vector3.ZERO
var mats := [] # gold river, green river
var clash: ShaderMaterial
var volley: ShaderMaterial
var lamp: OmniLight3D
var glow: MeshInstance3D
func setup(mo) -> void:
	var J: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://world/quarrel.json")); hub = Vector3(J.hub[0], J.hub[1], J.hub[2])
	var P := []; for a: Array in J.line: P.append([Vector3(a[0], a[1], a[2]), Vector3(a[3], a[4], a[5]), Vector3(a[6], a[7], a[8])]) # where, right, up
	for side in 2:
		var Q := P.slice(0, int(J.down) + 1); if side: Q = P.slice(int(J.up)); Q.reverse()
		var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var sg := 1. if side == 0 else -1.; var col := GOLD if side == 0 else FEL
		for k in 6:
			var L := PackedVector3Array(); var flag := PackedByteArray()
			for i in Q.size(): # four wind round the road outside its rings, one thick one runs beneath, and one high above
				var u := i * 8.; var q: Array = Q[i]; var a := u * TAU / (190. + 23. * k) * (1. if k % 2 else -1.) + k * TAU / 4.; var r := 16.5 + 2.2 * sin(u * .021 + k); var grow := smoothstep(0., 90., u)
				var v: Vector3 = q[1] * cos(a) * r + q[2] * (sin(a) * r + 2.5) if k < 4 else (q[2] * -10.5 + q[1] * sin(u * .03) * 2. if k == 4 else q[2] * (25. + 3. * sin(u * .017)))
				L.append(q[0] + v * maxf(grow, .25))
			var n := L.size(); var A := L[n - 1]; var d := (L[n - 1] - L[n - 4]).normalized(); var w0 := TAU * k / 6.; var out := Vector3(cos(w0), sin(w0), 0.) * (3. if k != 4 else .5); var E := hub + Vector3(0, 0, 34. * sg) + out * 1.6
			for i in range(1, 33): # off the road, and round into the heart
				var u := i / 32.; var b1 := A + d * 78. + Vector3.UP * (6. + 5. * k); var b2 := E + Vector3(0, 0, 62. * sg) + out * 7.; var m := 1. - u; L.append(A * m * m * m + b1 * 3. * m * m * u + b2 * 3. * m * u * u + E * u * u * u)
			for i in range(1, 12): L.append(E.lerp(hub + out * .35, i / 11.))
			var left := PackedFloat32Array(); left.resize(L.size()); for i in range(L.size() - 2, -1, -1): left[i] = left[i + 1] + L[i].distance_to(L[i + 1])
			for i in L.size() - 1:
				for c: Array in [[0, -1.], [0, 1.], [1, 1.], [0, -1.], [1, 1.], [1, -1.]]:
					var j: int = i + c[0]; st.set_color(Color(col, 1. if j >= L.size() - 12 else 0.)); st.set_normal((L[mini(j + 1, L.size() - 1)] - L[maxi(j - 1, 0)]).normalized()); st.set_uv(Vector2(c[1], left[j])); var near_ := smoothstep(170., 20., left[j]); st.set_uv2(Vector2(([1.5, 1.2, 1.4, 1.1, 2.6, 1.9][k]) * lerpf(1., 1.7, near_), k * .173 + side * .4)); st.add_vertex(L[j])
		for k in 3: # and what neither can hold goes up, still wound round the other
			var L := PackedVector3Array(); for i in 121: var u := i / 120.; var a := u * 15. + PI * side + k * .33; L.append(hub + Vector3(cos(a), 0, sin(a)) * (3. + 26. * u + 40. * u * u * u) + Vector3.UP * (4. + 780. * u))
			for i in 120: for c: Array in [[0, -1.], [0, 1.], [1, 1.], [0, -1.], [1, 1.], [1, -1.]]: var j: int = i + c[0]; st.set_color(Color(col * (1. - j / 120.), .3)); st.set_normal((L[mini(j + 1, 120)] - L[maxi(j - 1, 0)]).normalized()); st.set_uv(Vector2(c[1], -j * 7.)); st.set_uv2(Vector2([3.6, 1.6, 1.2][k] * (1. + j / 60.), k * .31 + side * .5)); st.add_vertex(L[j])
		var mt := ShaderMaterial.new(); mt.shader = load("res://shaders/torrent.gdshader"); mt.set_shader_parameter("late", side * ROUND * .5); mt.set_shader_parameter("hub", hub); mats.append(mt); _mesh(st.commit(), mt).extra_cull_margin = 40.
	# the bowls and the ring
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var A := 72; var R := 14
	for side in 2: for i in A: for j in R:
		for c: Array in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]:
			var a: float = TAU * (i + c[0]) / A; var u: float = float(j + c[1]) / R; st.set_color(Color(GOLD if side == 0 else FEL, 0.)); st.set_normal(Vector3(0, 0, 1. - 2. * side)); st.set_uv(Vector2(float(i + c[0]) / A, u)); st.add_vertex(Vector3(cos(a), sin(a), 0) * u * 58.)
	for i in A: for c: Array in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]:
		var a: float = TAU * (i + c[0]) / A; st.set_color(Color(1, 1, 1, 1)); st.set_normal(Vector3.UP); st.set_uv(Vector2(float(i + c[0]) / A, c[1])); st.add_vertex(Vector3(cos(a), c[1] * 2. - 1., sin(a)))
	clash = ShaderMaterial.new(); clash.shader = load("res://shaders/clash.gdshader"); var cm := _mesh(st.commit(), clash); cm.position = hub; cm.custom_aabb = AABB(Vector3(-340, -60, -340), Vector3(680, 130, 680))
	# the volleys
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; var qm := QuadMesh.new(); qm.size = Vector2(2, 2); mm.mesh = qm; mm.instance_count = 130
	for i in 130: mm.set_instance_transform(i, Transform3D()); mm.set_instance_custom_data(i, Color(float(i >> 1), float(i & 1), 0, 0) if i < 128 else Color(float(i - 128), 2., 0, 0)) # the last two are the glare
	volley = ShaderMaterial.new(); volley.shader = load("res://shaders/volley.gdshader"); volley.set_shader_parameter("hub", hub); var vm := MultiMeshInstance3D.new(); vm.multimesh = mm; vm.material_override = volley; vm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; vm.custom_aabb = AABB(hub - Vector3(190, 120, 190), Vector3(380, 260, 380)); vm.visibility_range_end = 7600.; add_child(vm)
	# lightning from the heart to the towers that hold it
	var sp := SurfaceTool.new(); sp.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 12:
		var a := deg_to_rad([55., 100., 150., 235., 280., 330.][i % 6]); var to := Vector3(hub.x + sin(a) * 122., 70. + 66. * fposmod(i * .618, 1.), hub.z + cos(a) * 122.); var pts := PackedVector3Array(); for c in 33: pts.append(hub.lerp(to, c / 32.))
		mo._strip(sp, pts, .42, i * .177, Color(1., .72, .34, 1.) if i % 6 < 3 else Color(.50, 1., .24, 1.), 0.)
	var sm := ShaderMaterial.new(); sm.shader = load("res://shaders/current.gdshader"); _mesh(sp.commit(), sm).extra_cull_margin = 60.
	lamp = OmniLight3D.new(); lamp.omni_range = 250.; lamp.omni_attenuation = .8; lamp.light_specular = .4; lamp.distance_fade_enabled = true; lamp.distance_fade_begin = 900.; lamp.distance_fade_length = 300.; add_child(lamp)
func _mesh(m: Mesh, mt: Material) -> MeshInstance3D:
	var mi := MeshInstance3D.new(); mi.mesh = m; mi.material_override = mt; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi); return mi
func update(t: float, eye: Vector3) -> void:
	visible = Vector2(eye.x - hub.x, eye.z - hub.z).length() < 7600.; if not visible: return
	var g := fposmod(t, ROUND); var f := fposmod(t - ROUND * .5, ROUND); var push := func(x: float) -> float: return smoothstep(0., .45, x) * exp(-x * .33)
	var front: float = (push.call(f) - push.call(g)) * 21. + 2.6 * sin(t * 2.3) + 1.7 * sin(t * 3.7 + 1.); var since := minf(g, f); var flare := exp(-since * 1.1) + .12 * sin(t * 9.) * sin(t * 5.3)
	RenderingServer.global_shader_parameter_set("war", t)
	for m: ShaderMaterial in mats: m.set_shader_parameter("clock", t); m.set_shader_parameter("front", front)
	clash.set_shader_parameter("clock", t); clash.set_shader_parameter("front", front); clash.set_shader_parameter("flare", maxf(flare, 0.)); clash.set_shader_parameter("since", since); var c := GOLD if g < f else FEL; clash.set_shader_parameter("won", Vector3(c.r, c.g, c.b)); volley.set_shader_parameter("clock", t); volley.set_shader_parameter("front", front); volley.set_shader_parameter("flare", maxf(flare, 0.))
	lamp.position = hub + Vector3(0, 0, front); lamp.light_color = Color(1., .78, .46).lerp(Color(.50, 1., .28), smoothstep(-16., 16., front)); lamp.light_energy = (2.4 + 9. * maxf(flare, 0.))
