class_name Mending extends Node3D
## The one thing there is to do in this world. The makers of the ring left five tuning forks, one for each note it was poured in. Find them, wake them, and strike the last blow left in the anvil beyond the bridge, and the ring closes.
## Nobody tells you any of this straight out: the forks can be heard before they are seen, the townsfolk know roughly where they hum, and the stones on the second island know the rest.
const NOTES := [ # name, what it says when it wakes, how the townsfolk speak of it, x, z, height above the ground or the water, pitch
	["The Note Under the Arch", "it has been waiting for someone to say when", "in the grass under the fallen span", -28., 372., 0., 1.],
	["The Note in the Lake", "the sleeper's lips move, a very little", "out on the lake, beside the sleeper's chin", -40., -325., .9, 1.125],
	["The Note Behind the Water", "the falls miss a beat", "in the pool where the water comes down", -1163., 606., .9, 1.25],
	["The Note at the Watch", "nobody left to relieve them, until now", "up in the ice, where the watch still stands", -717.2, -1184.6, .1, 1.5],
	["The Note That Walks", "he smiles, and does not wake", "somewhere out at sea. It moves. Don't ask me how a thing like that moves", 0., 0., 0., 1.6667]]
const ANVIL := Vector3(-7384, 0, 1010)
const AIM := [1.10, 1.24, 1.37, 2.12, 2.24] # where on the ring each light goes, as angles
const SPANS := [[1.13446, 5.], [1.309, 7.], [2.18166, 12.]] # the missing pieces: where, and when in the film each comes home
const COUNT := ["none", "one", "two", "three", "four", "five"]
var m
var world: World
var mo: Motion
var woken := [false, false, false, false, false]
var whole := false
var forks: Array[Node3D] = []
var rays: Array[MeshInstance3D] = []
var orbs: Array[MeshInstance3D] = []
var beacon: MeshInstance3D
var spans: Array[MeshInstance3D] = []
var shards: MultiMeshInstance3D
var bits := []
var flare: MeshInstance3D
var near := -1 # which fork is in reach; 9 the anvil
var call_ := 3.
var clock := 0.
var busy := false

func setup(main) -> void:
	m = main; world = m.world; mo = m.motion; var c := ConfigFile.new()
	if not "--selftest" in OS.get_cmdline_user_args() and not "--shots" in OS.get_cmdline_user_args() and c.load("user://mending.cfg") == OK: woken = c.get_value("m", "woken", woken); whole = c.get_value("m", "whole", false)
	var line := PackedVector3Array(); for i in 61: line.append(Vector3.UP * i / 60. * 1000.)
	for i in 6: # five to the ring, and one over the anvil
		var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); mo._strip(st, line, 2.6 if i < 5 else 5., i * .21, Color(.35, .82, 1., 0.) if i < 5 else Color(1., .62, .22, 0.), .7); var ray := MeshInstance3D.new(); ray.mesh = st.commit(); var mt := ShaderMaterial.new(); mt.shader = load("res://shaders/current.gdshader"); ray.material_override = mt; ray.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; ray.extra_cull_margin = 400.; ray.visible = false; add_child(ray)
		if i == 5: beacon = ray; ray.position = Vector3(ANVIL.x, world.height(ANVIL.x, ANVIL.z) + 17., ANVIL.z); ray.scale.y = 1.6
		else: rays.append(ray)
	var glow := StandardMaterial3D.new(); glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; glow.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; glow.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; glow.albedo_texture = Fx.tex("soft"); glow.albedo_color = Color(.45, 1.15, 1.7, .6); glow.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; glow.billboard_keep_scale = true; glow.disable_fog = true
	for i in 5:
		var e := world.load_asset("note_fork" if i < 4 else "note_fork_s"); var f := Node3D.new(); var mi := MeshInstance3D.new(); mi.mesh = e.mesh; mi.visibility_range_end = 700.; f.add_child(mi); add_child(f); forks.append(f)
		var q: Array = NOTES[i]; f.position = Vector3(q[3], maxf(world.height(q[3], q[4]), 0.) + q[5], q[4]); f.rotation.y = i * 1.3
		if i < 4: var body := StaticBody3D.new(); var cs := CollisionShape3D.new(); var cy := CylinderShape3D.new(); cy.radius = 2.; cy.height = 6.; cs.shape = cy; cs.position.y = -2.2; body.add_child(cs); f.add_child(body)
		var o := MeshInstance3D.new(); var qm := QuadMesh.new(); qm.size = Vector2(2.6, 2.6); o.mesh = qm; o.material_override = glow; o.position.y = 4.7; o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; f.add_child(o); orbs.append(o)
	var seg: Mesh = world.load_asset("ring_seg").mesh; var se := world.load_asset("ring_shard"); var r := RandomNumberGenerator.new(); r.seed = 5; var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = se.far if se.far else se.mesh
	for g in SPANS:
		var t: float = g[0]; var mi := MeshInstance3D.new(); mi.mesh = seg; mi.transform = Transform3D((Basis(Vector3.UP, atan2(-Motion.DIR.z, Motion.DIR.x)) * Basis(Vector3.BACK, PI * .5 - t)).scaled(Vector3.ONE * 1.67), mo.at_ring(t)); mi.visible = false; add_child(mi); spans.append(mi)
		for k in 46: bits.append([mi.transform * Vector3(r.randf_range(-46, 46), r.randf_range(-7, 7), r.randf_range(-9, 9)), mo.at_ring(t) + Vector3(r.randfn(), r.randfn() * .7 - .5, r.randfn()) * 210., g[1], r.randf_range(.35, .9), Vector3(r.randfn(), r.randfn(), r.randfn()).normalized(), r.randf_range(0., 1.)])
	mm.instance_count = bits.size(); shards = MultiMeshInstance3D.new(); shards.multimesh = mm; shards.visible = false; shards.custom_aabb = AABB(Motion.MID - Vector3(1500, 300, 1500), Vector3(3000, 1900, 3000)); add_child(shards)
	flare = MeshInstance3D.new(); var fq := QuadMesh.new(); fq.size = Vector2(1, 1); flare.mesh = fq; var fm: StandardMaterial3D = glow.duplicate(); fm.albedo_color = Color(3.4, 2.6, 1.6, 1.); flare.material_override = fm; flare.visible = false; flare.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(flare)
	_state()

func count() -> int: return woken.count(true)
func _state() -> void:
	for i in 5: rays[i].visible = woken[i] and not whole and Play.game
	for s in spans: s.visible = whole
	beacon.visible = count() == 5 and not whole; mo.flow.set_shader_parameter("whole", 1. if whole else 0.); Talk.notes = [] if whole else range(5).filter(func(i): return not woken[i]).map(func(i): return NOTES[i]); Talk.whole = whole
	for id in debris(): world.set_hidden(id, whole)
func debris() -> Array: # the loose pieces that hang where the ring is broken: gone once it is not
	var out := []
	for g in world.groups:
		if world.assets[int(g[0])].name == "ring_shard": for k in int(g[2]): if world.inst[(int(g[1]) + k) * 8 + 1] > 150.: out.append(int(g[1]) + k)
	return out
func _save() -> void:
	if "--selftest" in OS.get_cmdline_user_args(): return
	var c := ConfigFile.new(); c.set_value("m", "woken", woken); c.set_value("m", "whole", whole); c.save("user://mending.cfg")

func update(d: float, eye: Vector3) -> void:
	clock += d; var w: Transform3D = mo.walker.tf; forks[4].transform = Transform3D(w.basis * .62, w * Vector3(-15, 122.0, 8)); forks[4].visible = mo.walker.visible; var night: float = world.night
	for i in 5:
		var f := forks[i]; var on: bool = woken[i]; orbs[i].scale = Vector3.ONE * ((1.5 if on else .55) + (.25 if on else .10) * sin(clock * (5. if on else 1.7) + i)); if not rays[i].visible: continue
		var from := f.to_global(Vector3(0, 5.2, 0)); var v := mo.at_ring(AIM[i]) - from; var x := v.cross(Vector3.FORWARD).normalized(); rays[i].transform = Transform3D(Basis(x, v / 1000., x.cross(v.normalized())), from)
	call_ -= d
	if call_ < 0.: # one that sleeps still hums; one that is awake answers it
		call_ = randf_range(5., 7.5); var at := -1; var best := 170.
		for i in 5: var q := forks[i].global_position.distance_to(eye); if q < best: best = q; at = i
		if at >= 0 and not busy: _ring_out(at, -16. if not woken[at] else -9.)
func _ring_out(i: int, db: float) -> void:
	var p := AudioStreamPlayer3D.new(); p.stream = load("res://audio/fork.wav"); p.pitch_scale = NOTES[i][6]; p.volume_db = db; p.unit_size = 38.; p.max_distance = 260.; forks[i].add_child(p); p.position.y = 4.; p.finished.connect(p.queue_free); p.play()

func seek(p: Vector3) -> String: # the prompt, if there is something here to do
	near = -1; if busy or whole or not Play.game: return ""
	for i in 5: if not woken[i] and forks[i].global_position.distance_to(p) < (5.6 if i < 4 else 4.): near = i; return "E   Wake the note"
	if count() == 5 and Vector2(p.x - ANVIL.x, p.z - ANVIL.z).length() < 34.: near = 9; return "E   Strike the last blow"
	return ""
func act() -> void:
	if near == 9: mend()
	elif near >= 0: wake(near)
func wake(i: int) -> void:
	woken[i] = true; near = -1; Skills.gain("mend", 250.); _ring_out(i, 4.); var f := forks[i]; var at := f.global_position + Vector3.UP * 4.; _state(); _save(); var n := count(); rays[i].visible = false
	for k in 3: get_tree().create_timer(k * .35).timeout.connect(func(): Fx.ring(m, f.global_position + Vector3.UP * 4., Color(.7, 2., 2.8, .8), 16. + k * 9., 1.5))
	Fx.flash(m, at, Color(.5, .85, 1.), 9., 40., 1.6); Fx.burst(m, at, {n = 90, col = Color(.7, 2., 3.), size = .12, speed = 9., spread = 180., grav = Vector3(0, 1.5, 0), life = 2.2, glow = true, grow = .2}); m.pl.shake = maxf(m.pl.shake, .35)
	m.ui.announce(NOTES[i][0], NOTES[i][1], 60); m.ui.look_t = 8.; await get_tree().create_timer(.9).timeout; rays[i].visible = not whole
	await get_tree().create_timer(7.4).timeout; if whole or busy: return
	m.ui.announce("%s of Five" % COUNT[n].capitalize() if n < 5 else "All Five", ["", "the ring heard that", "something up there has started to turn", "the lake is ringing, very quietly", "even the city has stopped to listen", "there is one blow left in the anvil past the bridge, where the sky burns"][n], 54); m.ui.look_t = 8.

# where the eye is in each part of the film: seconds, from, to, looking from, to. Metres; u is out from the plane of the ring
func _shots() -> Array:
	var side := Motion.DIR.cross(Vector3.UP).normalized() * -1.; var a := mo.at_ring(1.22); var b := mo.at_ring(2.18)
	var g := world.height(150, 700)
	return [[9.6, a + side * 520. + Vector3(-60, -190, 0), a + side * 400. + Vector3(90, -120, 0), a + Vector3.DOWN * 30., a + Vector3.UP * 10.], [5.2, b + side * 430. + Vector3(120, -60, 0), b + side * 350. + Vector3(20, -110, 0), b, b],
		[14., Vector3(150, g + 30., 700), Vector3(150, g + 78., 650), Vector3(190, 320, -705), Vector3(190, 470, -705)]]
func sit(cam: Camera3D, t: float) -> void: # the camera where the film has it at t
	for sh in _shots():
		if t < sh[0] or sh[0] > 12.: var u := clampf(t / sh[0], 0., 1.); u = u * u * (3. - 2. * u); cam.global_position = (sh[1] as Vector3).lerp(sh[2], u); cam.look_at((sh[3] as Vector3).lerp(sh[4], u)); return
		t -= sh[0]
func film(t: float) -> void: # the state of the sky, t seconds into the film
	shards.visible = t < 12.2
	for i in bits.size():
		var q: Array = bits[i]; var u := clampf((t - (q[2] - 4.6 + q[5] * 1.2)) / 3.3, 0., 1.); u = u * u * (3. - 2. * u); var p: Vector3 = (q[1] as Vector3).lerp(q[0], u); var o: Vector3 = p - Motion.MID; p += Vector3(-o.z, 0, o.x).normalized() * sin(u * PI) * 90.; var k: float = q[3] * (1. if t < q[2] + .1 else 0.0001)
		shards.multimesh.set_instance_transform(i, Transform3D(Basis(q[4], t * (.5 + q[5]) * (1. - u)).scaled(Vector3.ONE * k), p))
	flare.visible = false
	for i in 3:
		var s: float = t - SPANS[i][1]; spans[i].visible = s > 0.; if s > -.25 and s < 1.6: flare.visible = true; flare.position = spans[i].position; flare.scale = Vector3.ONE * (430. * smoothstep(-.25, .05, s) * exp(-maxf(s, 0.) * 2.4) + 1.)
	mo.flow.set_shader_parameter("whole", smoothstep(12., 14.5, t) * (1. + 2.2 * exp(-maxf(t - 14.5, 0.) * .5)))
func mend() -> void:
	busy = true; near = -1; var pl = m.pl; var at := Vector3(ANVIL.x, world.height(ANVIL.x, ANVIL.z) + 17., ANVIL.z); Fx.sound(m, "stomp", 14., .5); Fx.sound(m, "mine", 10., .4); Fx.sound(m, "fork", 6., .5); pl.shake = 1.4
	Fx.flash(m, at, Color(1., .75, .4), 30., 120., 1.4); Fx.burst(m, at, {n = 200, col = Color(4., 2.2, .7), size = .3, speed = 32., spread = 80., life = 2.4, glow = true, grow = .3}); for k in 3: Fx.ring(m, at, Color(4., 2., .7, .9), 30. + k * 22., 1.6 + k * .4)
	await get_tree().create_timer(2.6).timeout; var tour: Tour = m.tour; tour.begin(true); tour.note.text = ""; tour.title.text = ""; tour.sub.text = ""; m.env.weather = "Clear"; m.env.hour = 19.5; for id in debris(): world.set_hidden(id, true)
	var player := AudioStreamPlayer.new(); player.stream = load("res://audio/mend.wav"); player.volume_db = -3.; add_child(player); player.finished.connect(player.queue_free); player.play(); mo.sing = 9.; var t := 0.; var cam: Camera3D = pl.cam; cam.fov = 58.
	for sh in _shots():
		cam.global_position = sh[1]; world.focus = sh[1]; world.stream(true); world.last_cell = Vector2i(99999, 9); m.env.snap(cam, sh[1]); var s := 0.; var last: bool = sh[0] > 12.
		while s < sh[0] and not tour.stop:
			var d := minf(get_process_delta_time(), .05); s += d; t += d; var u: float = s / sh[0]; u = u * u * (3. - 2. * u); cam.global_position = (sh[1] as Vector3).lerp(sh[2], u); cam.look_at((sh[3] as Vector3).lerp(sh[4], u)); pl.global_position = cam.global_position + Vector3.DOWN * 400.; film(t); tour.black.color.a = maxf(1. - s / .5, smoothstep(sh[0] - (1.6 if last else .3), sh[0], s))
			if last: tour.title.text = "The Ring Is Whole"; tour.sub.text = "one long note, rising"; tour.title.modulate.a = smoothstep(2.4, 4.4, s) * (1. - smoothstep(10.5, 12., s)); tour.sub.modulate.a = smoothstep(4., 5.6, s) * (1. - smoothstep(10.5, 12., s))
			await get_tree().process_frame
		if tour.stop: break
	film(60.); whole = true; busy = false; flare.visible = false; shards.visible = false; tour.note.text = "Space: next     Esc: leave the tour"; tour.finish(); _state(); _save()
