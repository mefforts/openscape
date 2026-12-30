class_name Wader extends Node3D
## The Sleepwalker: a hundred and fifty metres of carved stone wading round the island. Where he is follows from the clock alone: each foot is planted on the sea bed where the walk puts it and stays there until it is lifted, and the legs are worked out from that.
## The model and the garden on his shoulders come from tools/wader.py.
const ROUND := [[-1560, 1180], [-1250, 1480], [-1010, 1740], [-800, 2000], [-400, 2090], [100, 2110], [420, 1990], [760, 1870], [1130, 1740], [1450, 1590], [1700, 1330], [1890, 1060], [2040, 760], [2110, 420], [2110, 0], [2030, -350], [1910, -700], [1800, -1050], [1660, -1400], [1560, -1700], [1700, -1850],
	[1900, -1480], [2030, -1080], [2150, -700], [2260, -350], [2330, 0], [2340, 380], [2310, 760], [2180, 1090], [1980, 1380], [1750, 1640], [1400, 1860], [950, 2010], [120, 2330], [-420, 2310], [-900, 2210], [-1190, 1940], [-1440, 1660], [-1720, 1390], [-1780, 1200]] # out along the coast, back further out
const STRIDE := 78. # metres from one fall of a foot to the next fall of the same foot
const PACE := 9.2
const STANCE := .64 # the part of a stride a foot is on the ground
const START := 2700. # off the harbour mouth
var world: World
var rig: Rig
var way := PackedVector3Array()
var length := 0.
var ahead := 0. # he hurries when nobody can see him
var s := START
var tf := Transform3D.IDENTITY # the shoulders, in the measures of the model
var feet := [[Vector3.ZERO, 0., -1.], [Vector3.ZERO, 0., -1.]] # where, how high lifted, how far through the swing
var land := [99., 99.]
var spray := []
var bodies := []
var plot: Dictionary
var was := [-1., -1.]
var quiet := false

func setup(w: World) -> void:
	world = w; var c := Curve3D.new(); var n := ROUND.size()
	for i in n + 1: var a: Array = ROUND[(i - 1 + n) % n]; var b: Array = ROUND[i % n]; var e: Array = ROUND[(i + 1) % n]; var t := Vector3(e[0] - a[0], 0, e[1] - a[1]) / 6.; c.add_point(Vector3(b[0], 0, b[1]), -t, t)
	length = floorf(c.get_baked_length() / STRIDE) * STRIDE; var m := int(length / 8.); for i in m: way.append(c.sample_baked(i * c.get_baked_length() / m, true)) # a whole number of strides, so that the round closes without a stumble
	rig = Rig.make("wader", w); add_child(rig); for q in rig.meshes: q.extra_cull_margin = 60.
	plot = JSON.parse_string(FileAccess.get_file_as_string("res://world/wader.json"))
	for i in 2:
		var p := Fx.burst(self, Vector3(0, -90, 0), {n = 900, size = 3.6, speed = 17., spread = 58., life = 2.3, box = Vector3(9, .5, 9), grow = 1.9, loop = true, col = Color(1.8, 1.95, 2.1, .42), col2 = Color(1.5, 1.65, 1.8, .24), scaled = true, kind = "spray", slow = .15, grav = Vector3(0, -9.8, 0)}); p.visibility_aabb = AABB(Vector3(-60, -20, -60), Vector3(120, 70, 120)); p.emitting = false; spray.append(p)
	for q in [["root", Vector3(0, 76, 0), 18., 40.], ["chest", Vector3(0, 98, 1), 17., 38.], ["head", Vector3(0, 131, -13), 10., 28.], ["arm_l", Vector3(-34, 98, 1), 9., 40.], ["arm_r", Vector3(34, 98, 1), 9., 40.], ["fore_l", Vector3(-38, 62, 0), 9.5, 48.], ["fore_r", Vector3(38, 62, 0), 9.5, 48.], ["leg_l", Vector3(-12.5, 55, -1), 10., 46.], ["leg_r", Vector3(12.5, 55, -1), 10., 46.], ["shin_l", Vector3(-13, 24, 0), 10., 44.], ["shin_r", Vector3(13, 24, 0), 10., 44.]]:
		var body := AnimatableBody3D.new(); body.sync_to_physics = false; var cs := CollisionShape3D.new(); var cp := CapsuleShape3D.new(); cp.radius = q[2]; cp.height = q[3]; cs.shape = cp; cs.disabled = true; body.add_child(cs); add_child(body); bodies.append([body, cs, q[0], q[1]])

func at(x: float) -> Vector3: var u := fposmod(x, length) / length * way.size(); var i := int(u) % way.size(); return way[i].lerp(way[(i + 1) % way.size()], u - int(u))
func dir(x: float) -> Vector3: return (at(x + 16.) - at(x - 16.)).normalized()
func bed(p: Vector3) -> float: return clampf(world.height(p.x, p.z), -36., 6.)
func foot(i: int, x: float) -> Array: # [sole on the bed, how high it is lifted, how far through the swing or -1, which way it points]
	var f := x / STRIDE + .5 * i; var n := floorf(f); f -= n; var o := (n - .5 * i + STANCE * .5) * STRIDE; var u := -1.; var lift := 0.
	if f > STANCE: u = (f - STANCE) / (1. - STANCE); o += STRIDE * smoothstep(0., 1., u); lift = 15. * pow(sin(u * PI), 1.2) * (1.15 - .3 * u)
	var v := dir(o); var p := at(o) + v.cross(Vector3.UP) * (13. if i else -13.); p.y = bed(p); return [p, lift, u, v]

func pose(x: float, d := 9.) -> void: # the whole of him, x metres along his round
	s = x; var a := foot(0, x); var b := foot(1, x); feet = [a, b]; var f := dir(x); var ph := x / STRIDE * TAU; var p := at(x); p.y = 0.
	for k in 5: p.y += bed(at(x + (k - 2) * 18.)) * .2
	rig.transform = Transform3D(Basis(f.cross(Vector3.UP).normalized(), Vector3.UP, -f), p); var lean := dir(x - 30.).cross(dir(x + 30.)).y
	var sw := sin(ph - .55); var bob := cos(ph * 2. - TAU * STANCE) # his weight goes over the foot that stands
	rig.p("root", -.05, .10 * sin(ph + .4), .035 * sw - lean * .1); rig.p("chest", -.09 + .02 * bob, -.20 * sin(ph + .2), -.055 * sw); rig.p("neck", .05, .07 * sin(ph + .1), .02 * sw); rig.p("head", .07 - .035 * cos(ph * 2. - 2.6), .05 * sin(ph), .05 * sin(ph - 1.1))
	for i in 2: # the arms hang, and follow late
		var q := ph + PI * i; var side: String = ["l", "r"][i]; var o := -1. if i == 0 else 1.; rig.p("arm_" + side, .06 - .27 * sin(q + PI * .5 - .5), 0, o * (.03 + .02 * bob)); rig.p("fore_" + side, .20 - .15 * sin(q + PI * .5 - 1.1)); rig.p("hand_" + side, .10 - .10 * sin(q + PI * .5 - 1.7))
	rig.flush(d, 9.); var sk := rig.sk; sk.set_bone_pose_position(0, sk.get_bone_rest(0).origin + Vector3(1.9 * -sw, -6.2 + 1.4 * bob, 0)); var inv := rig.transform.affine_inverse()
	for i in 2:
		var side: String = ["l", "r"][i]; var q: Array = feet[i]; var u: float = q[2]; var toe := 0. if u < 0. else -.62 * sin(PI * pow(u, .7)) * (1. - u * 1.25) # heel first off the ground, toes first in the air
		var ankle: Vector3 = inv * (q[0] + Vector3.UP * (8. + q[1])); rig.reach("leg_" + side, "shin_" + side, "foot_" + side, ankle, Vector3(.10 if i else -.10, 0, -1), 1.)
		var pg := sk.get_bone_global_pose(rig.b["shin_" + side]).basis.get_rotation_quaternion(); var want := (rig.basis.inverse() * Basis(q[3].cross(Vector3.UP), Vector3.UP, -q[3])).get_rotation_quaternion() * Quaternion(Vector3.RIGHT, toe); sk.set_bone_pose_rotation(rig.b["foot_" + side], pg.inverse() * want)
	tf = (rig.transform * part("chest")).orthonormalized()
func part(n: String) -> Transform3D: var i: int = rig.b[n]; return rig.sk.get_bone_global_pose(i) * rig.sk.get_bone_global_rest(i).affine_inverse() # takes a point of the model as it was built to where it is now

func ground(p: Vector3) -> Array: # is the garden under p? [its height there]
	if p.distance_squared_to(tf * Vector3(0, 121, 5)) > 1600.: return []
	var l := tf.affine_inverse() * p; var u: float = l.x - plot.x; var v: float = l.z - plot.z; var w := int(plot.w); if u < 0. or v < 0. or u >= w - 1.01 or v >= plot.y.size() / w - 1.01: return []
	var i := int(u); var j := int(v); var k := j * w + i; var y: Array = plot.y; if minf(minf(y[k], y[k + 1]), minf(y[k + w], y[k + w + 1])) < 0.: return []
	var h: float = (tf * Vector3(l.x, lerpf(lerpf(y[k], y[k + 1], u - i), lerpf(y[k + w], y[k + w + 1], u - i), v - j), l.z)).y; return [h] if p.y > h - 3. and p.y < h + 14. else []

func update(d: float, clock: float, eye: Vector3) -> void:
	var x := START + clock * PACE + ahead; var gone := Vector2(eye.x - at(x).x, eye.z - at(x).z).length(); visible = gone < 5200.
	if gone > 3000. and not quiet: ahead += d * PACE * 6.; x += d * PACE * 6.
	var wm: ShaderMaterial = world.mat("water")
	if not visible or eye.x < -2300.: visible = false; wm.set_shader_parameter("wade", 0.); return
	pose(x); var near_ := gone < 420.
	for q in bodies:
		if q[1].disabled == near_: q[1].disabled = not near_
		if near_: q[0].transform = rig.transform * part(q[2]) * Transform3D(Basis.IDENTITY, q[3])
	for i in 2:
		var u: float = feet[i][2]; land[i] += d; var side: String = ["l", "r"][i]; var knee: Vector3 = (rig.transform * rig.sk.get_bone_global_pose(rig.b["shin_" + side])).origin; var sole: Vector3 = (rig.transform * rig.sk.get_bone_global_pose(rig.b["foot_" + side])).origin
		if u < 0. and was[i] >= 0.: land[i] = 0.; _fall(sole, eye)
		var at_ := knee.lerp(sole, clampf(knee.y / maxf(knee.y - sole.y, 1.), 0., 1.)); var push := sin(PI * u) if u >= 0. else 0.
		wm.set_shader_parameter("leg%d" % i, Vector4(at_.x, at_.z, push, land[i])); was[i] = u; var sp: GPUParticles3D = spray[i]; sp.emitting = push > .45 and gone < 1500.; sp.global_position = Vector3(at_.x, .4, at_.z) + dir(x) * 8.
	wm.set_shader_parameter("wade", 1.); var h: Vector3 = dir(x); wm.set_shader_parameter("wade_dir", Vector2(h.x, h.z))
func _fall(p: Vector3, eye: Vector3) -> void: # heard, and felt, as late as it is far
	var e := eye.distance_to(p); if quiet or e > 1300.: return
	get_tree().create_timer(maxf(e / 700., .01)).timeout.connect(func(): Fx.sound(self, "stomp", 9. - e * .022, .34); Fx.sound(self, "splash", 2. - e * .024, .42); var pl = get_parent().get_parent().pl; pl.shake = maxf(pl.shake, .55 * exp(-e / 330.)))
