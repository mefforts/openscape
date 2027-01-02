class_name Player extends CharacterBody3D
const WALK := 6.0
const HORSE := WALK * 1.8     # +80 %
const GRIFFIN := WALK * 2.8   # +180 %
const STAGES := {"horse": [.8, 1., 2., 3.], "griffin": [1.8, 3., 5., 9.]} # extra speed over walking; R steps through them
var stage := {"horse": 0, "griffin": 0}
var air_sp := GRIFFIN
var wake: MeshInstance3D
var tips := [[], []]
var riding := false
var road := 0. # the windroad: how fast it is carrying the griffin, m/s
const ROAD := 900.
var world: World
var cam := Camera3D.new()
var hero: Rig
var horse: Rig
var grif: Rig
var mount := ""
var steed := "" # what comes when you call: nobody = the horse, else one of Beasts.STEEDS
var sride := [0., 0.] # its stride, and how fast its legs go
var stable: Stable
var perch := [] # on a hillwalker's back: [square, which, x, z, how it was turned]
var yaw := 0.0
var facing = null # a foe the eye is kept on (fray.gd): then one walks round it instead of turning
var cyaw := 0.0
var cpitch := -.20
var zoom := 5.6
var zoom_t := 5.6
var loom := 0. # how far the camera steps back for something as tall as a house (Fray)
var loom_t := 0.
var cdist := 5.6
var lmb := false
var rmb := false
var charms := {"Skyhop Boots": true, "Featherfall Mantle": true, "Blink Stone": true}
var jumps := 0
var blink_cd := 0.0
var gliding := false
var swim := false
var diving := false
var tool_state := "" # set by Gather
var tool_phase := 0.0
var busy := false
var turn := 0.0
var step_acc := 0.0
var flap_s := 0.0
var bank := 0.0
var step_off := 0.0
var fpitch := 0.0
var shape := CollisionShape3D.new()
var body := Node3D.new()
var lantern := OmniLight3D.new()
var ui_open := false
var walk_t := 0.
var on_g := false
var deck := -1 # which sky-whale is carrying us, or from 100 up which ship
var haul := [] # climbing over the side of a boat: [ship, from, over the rail, where one stands, how far, how long it takes]
var deck_tf := Transform3D()
var on_deck := false
var rode := false
var coyote := 0.
var cam_free := false
var auto_in := Vector2.ZERO
var auto_run := false # middle click: keep going forward until told otherwise
var eye := Vector3.ZERO
var shake := 0.0
var push := Vector3.ZERO # thrown, or throwing ourselves, forward (fray.gd)
var hold := 1. # how freely the feet move while the arms are busy
var tuck := 0. # how far round a roll
var roll_yaw := 0.
var blade := false
signal msg(t: String)
signal staged

func _ready() -> void:
	var c := CapsuleShape3D.new(); c.radius = .34; c.height = 1.8; shape.shape = c; shape.position.y = .92; add_child(shape); floor_max_angle = deg_to_rad(52); floor_snap_length = .5; safe_margin = .03
	add_child(body); hero = Rig.make("hero", world); horse = Rig.make("horse", world); grif = Rig.make("griffin", world); body.add_child(hero); body.add_child(horse); body.add_child(grif); horse.visible = false; grif.visible = false
	lantern.light_color = Color(1, .76, .44); lantern.omni_range = 9.; lantern.position = Vector3(-.3, 1.1, -.35); lantern.light_energy = 0; body.add_child(lantern)
	cam.fov = 58; cam.near = .08; cam.far = 60000; cam.top_level = true; add_child(cam); cam.make_current(); var at := CameraAttributesPractical.new(); cam.attributes = at

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_LEFT: lmb = e.pressed
		if e.button_index == MOUSE_BUTTON_RIGHT:
			rmb = e.pressed
			if rmb: yaw = cyaw
		if e.pressed and e.button_index == MOUSE_BUTTON_MIDDLE and not ui_open and not busy: auto_run = not auto_run; msg.emit("Auto-run on" if auto_run else "Auto-run off")
		if e.pressed and e.button_index == MOUSE_BUTTON_WHEEL_UP: zoom_t = maxf(zoom_t * .87, 1.6)
		if e.pressed and e.button_index == MOUSE_BUTTON_WHEEL_DOWN: zoom_t = minf(zoom_t * 1.15, reach())
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if (lmb or rmb) and not ui_open else Input.MOUSE_MODE_VISIBLE
	elif e is InputEventMouseMotion and (lmb or rmb) and not ui_open:
		cyaw -= e.relative.x * .0042; cpitch = clampf(cpitch - e.relative.y * .0036, -1.35, 1.15)
		if rmb: yaw = cyaw
	elif e is InputEventKey and e.pressed and not e.echo and not ui_open:
		match e.physical_keycode:
			KEY_W, KEY_UP, KEY_S, KEY_DOWN: auto_run = false
			KEY_H: set_mount("horse" if mount != "horse" else "")
			KEY_G: set_mount("griffin" if mount != "griffin" else "")
			KEY_F: blink()
			KEY_R: shift_stage(-1 if e.shift_pressed else 1)
			KEY_Z: toggle("Skyhop Boots")
			KEY_X: toggle("Featherfall Mantle")
			KEY_C: toggle("Blink Stone")
			KEY_SPACE: jump()

func toggle(n: String) -> void: charms[n] = not charms[n]; msg.emit("%s %s" % [n, "enabled" if charms[n] else "disabled"]); Fx.sound(self, "pick", -14, 1.2 if charms[n] else .8)

func pace(m: String) -> float: return WALK * (1. + STAGES[m][stage[m]]) # metres a second
func shift_stage(n: int) -> void:
	if mount == "": msg.emit("Mount first: H for the horse, G for the griffin"); return
	stage[mount] = posmod(stage[mount] + n, 4); msg.emit("%s  +%d%%" % [mount.capitalize(), roundi(STAGES[mount][stage[mount]] * 100.)]); Fx.sound(self, "whoosh", -14, .8 + .22 * stage[mount]); staged.emit()

func set_mount(m: String) -> void:
	if busy or m == mount: return
	if m != "" and get_parent().env.beyond.size(): msg.emit("It will not follow you in here"); return
	if m == "horse" and swim: msg.emit("The horse will not swim here"); return
	var own: bool = m != "" and stable != null and stable.call_out(m); if stable and not own: stable.visible = false
	if m == "horse": steed = Letters.steed if not own else ""
	perch = []; mount = m; horse.visible = m == "horse" and steed == "" and not own; grif.visible = m == "griffin" and not own; var cs: CapsuleShape3D = shape.shape; cs.radius = .34 if m == "" else .62; cs.height = 1.8 if m == "" else 2.5; shape.position.y = .92 if m == "" else 1.27
	Fx.burst(get_parent(), global_position + Vector3.UP, {n = 30, col = Color(2.4, 1.7, .8, .8), col2 = Color(1.2, .8, .4, .3), size = .13, glow = true, speed = 3.5, spread = 180., grav = Vector3(0, .6, 0), life = .8, box = Vector3(.6, .6, 1), grow = 1.4}); Fx.sound(self, "whoosh", -8)
	if m != "": zoom_t = maxf(zoom_t, 8.5 if m == "horse" else 11.)
	else: zoom_t = minf(zoom_t, 6.)

func jump() -> void:
	if perch.size(): perch = []; velocity = Vector3(-sin(yaw) * 5., 9., -cos(yaw) * 5.); on_g = false; Fx.sound(self, "whoosh", -10); return
	if busy or mount == "griffin": return
	if swim: velocity.y = 5. if not diving else velocity.y; return
	if on_g or coyote > 0.: velocity.y = (8.2 if not Letters.gifts.has("forge") else 10.) * (1. + .0025 * Skills.up("climb")) * Trade.fed("jump") if mount == "" else (9.2 if steed != "frostelk" else 13.5); jumps = 1; coyote = 0.; on_g = false; Fx.sound(self, "whoosh", -18, 1.3)
	elif jumps < 2 and charms["Skyhop Boots"] and mount == "":
		jumps = 2; velocity.y = 9.4; Fx.ring(get_parent(), global_position + Vector3.UP * .1, Color(.6, .95, 1, .9), 1.7, .45); Fx.burst(get_parent(), global_position, {n = 18, col = Color(1.4, 2.4, 3, .9), size = .16, speed = 3., spread = 90., dir = Vector3.DOWN, grav = Vector3.ZERO, life = .5, glow = true}); Fx.sound(self, "whoosh", -8, 1.5)

func blink() -> void:
	if not charms["Blink Stone"] or blink_cd > 0 or busy: return
	blink_cd = .9 if not Letters.gifts.has("clockwork") else .45; var f := Vector3(-sin(yaw), 0, -cos(yaw)); var from := global_position + Vector3.UP * 1.0; var d := 15. + .2 * Skills.up("dream")
	var q := PhysicsRayQueryParameters3D.create(from, from + f * d, 1, [get_rid()]); var h := get_world_3d().direct_space_state.intersect_ray(q)
	if h: d = maxf(from.distance_to(h.position) - .7, 0.)
	var to := global_position + f * d; var gy := world.height(to.x, to.z); if to.y < gy: to.y = gy + .05
	for i in 7: Fx.burst(get_parent(), global_position.lerp(to, i / 6.) + Vector3.UP * 1.1, {n = 7, col = Color(.7, 1.6, 3.4, .8), col2 = Color(1.6, .7, 3, .5), size = .32, speed = 1.3, spread = 180., grav = Vector3.ZERO, life = .55, glow = true})
	Fx.flash(get_parent(), to + Vector3.UP, Color(.5, .8, 1), 5., 9., .35); global_position = to; velocity.y = maxf(velocity.y, 0); Fx.sound(self, "blink", -8)

func warp(p: Vector3, y := NAN) -> void:
	auto_run = false; global_position = p; velocity = Vector3.ZERO; deck = -1; haul = []; on_deck = false; world.focus = p; world.stream(true); if not is_nan(y): yaw = y; cyaw = y
	eye = p + Vector3.UP * 1.6

func _process(d: float) -> void:
	d = minf(d, .05); blink_cd = maxf(0, blink_cd - d); var k := Input.is_physical_key_pressed; var inp := Vector2.ZERO; var tn := 0.
	if not ui_open and not busy:
		inp.y = float(k.call(KEY_W) or k.call(KEY_UP) or (lmb and rmb)) - float(k.call(KEY_S) or k.call(KEY_DOWN)); var ad := float(k.call(KEY_D) or k.call(KEY_RIGHT)) - float(k.call(KEY_A) or k.call(KEY_LEFT))
		if lmb and rmb: auto_run = false
		if auto_run: inp.y = 1.
		if rmb or facing != null: inp.x = ad
		else: tn = -ad
	elif busy: auto_run = false
	inp += auto_in; var pyaw := yaw
	yaw += tn * 2.5 * d
	if facing != null and is_instance_valid(facing) and not cam_free:
		var fv: Vector3 = facing.middle() - global_position; var fy := atan2(-fv.x, -fv.z); var fl := Vector2(fv.x, fv.z).length(); if hold > .4 or mv_free(): yaw = lerp_angle(yaw, fy, 1. - exp(-d * 11.))
		if not rmb and not lmb: cyaw = lerp_angle(cyaw, fy, 1. - exp(-d * 6.)); cpitch = lerpf(cpitch, clampf(atan2(fv.y - 1.5, maxf(fl, 2.)) * .6 - .14, -.6, .5), 1. - exp(-d * 4.))
	elif not rmb and not lmb and not cam_free and (inp.length() > .1 or tn != 0): cyaw = lerp_angle(cyaw, yaw, 1. - exp(-d * 4.5))
	var mv := inp.limit_length(1.); var f := Vector3(-sin(yaw), 0, -cos(yaw)); var rt := Vector3(cos(yaw), 0, -sin(yaw)); var dir := f * mv.y + rt * mv.x; var gy := world.height(global_position.x, global_position.z); var wy := 0.
	var cv: Caves = get_parent().caves; var under_: bool = cv != null and cv.inside(global_position) >= 0
	if under_:
		wy = cv.water(global_position); gy = -9. if wy > -1e5 else global_position.y - .2; if wy < -1e5: wy = minf(0., global_position.y - 40.) # below the land the land is no floor, and the water has a level of its own
	else: wy = maxf(maxf(world.tarn(global_position.x, global_position.z), 0.), get_parent().realms.water(global_position.x, global_position.z) if get_parent().realms else 0.)
	_carry(); swim = gy < wy - 1.0 and global_position.y < wy - .75 and mount != "griffin"
	if swim and mount == "horse" and steed == "lanternback": swim = false; gy = -.75; wy = 0. # it swims, and does not see what the fuss is about
	if swim and mount == "horse": set_mount("")
	if perch.size(): _aloft(d, mv, dir); return
	if haul.size(): _hauled(d); return
	var sp := WALK * Trade.fed("speed") * (1. + .004 * Skills.up("wander")) * (1.35 if k.call(KEY_SHIFT) and mount == "" else 1.) * (.7 if mv.y < 0 else 1.); var gliding_ := gliding; gliding = false
	if mount != "griffin": road = 0.
	if mount == "griffin":
		sp = pace("griffin"); air_sp = sp; var up := float(k.call(KEY_SPACE)) - float(k.call(KEY_CTRL) or k.call(KEY_V)); if ui_open or busy: up = 0.
		on_g = (is_on_floor() or on_deck) and up <= 0
		var pit := cpitch if rmb and not on_g else 0.
		if rmb and mv.y > 0 and on_g and cpitch > .16: on_g = false; pit = cpitch # look up and go: take off
		fpitch = lerpf(fpitch, pit * (1. if mv.y > .1 else 0.), 1. - exp(-d * 6.))
		var up_h := global_position.y - maxf(gy, 0.); var want_ := clampf((up_h - 110.) * 1.5, 0., ROAD * (1. + .01 * Skills.up("sky"))) if k.call(KEY_SHIFT) and mv.y > .1 and not on_g else 0. # high up with Shift held the wind does the work, the higher the faster
		if road < 40. and want_ > 60. and air_sp > 0. and not riding: riding = true; msg.emit("The windroad takes you"); Fx.sound(self, "whoosh", -4, .5)
		if want_ <= 0. and road < 30.: riding = false
		road = move_toward(road, want_, d * (170. if want_ > road else 420.)); sp = maxf(sp, road)
		if road > 60.: # and it lifts over what is coming
			var hi := 0.
			for a in 5: var q := global_position + f * road * (.7 + a * .9); hi = maxf(hi, world.height(q.x, q.z))
			up = clampf((hi + 260. - global_position.y) / (road * 1.6), 0., .8) if up == 0. and hi + 260. > global_position.y else up
		var fly := (f * cos(fpitch) + Vector3.UP * sin(fpitch)) * mv.y + rt * mv.x; fly += Vector3.UP * up; fly = fly.limit_length(1.) * sp # flight speed is exact in every direction
		if on_g: fly = dir * WALK + Vector3.DOWN * 2.
		velocity = velocity.lerp(fly, 1. - exp(-d * (3.2 if not on_g else 10.))); if global_position.y < .9 and gy < 0: velocity.y = maxf(velocity.y, 1.2)
	else:
		if mount == "horse": sp = (pace("horse") if mv.y >= 0 else HORSE * .5) * (Beasts.STEEDS[steed][3] if steed != "" else 1.) * (1.25 if Letters.gifts.has("snow") else 1.) * (1. + .005 * Skills.up("ride")) * Trade.fed("ride")
		var acc := 14. if on_g else 4.5; if swim: sp = WALK * (.62 if not Letters.gifts.has("tide") else 1.24) * (1. + .01 * Skills.up("swim"))
		if gliding_ and Letters.gifts.has("garden"): sp *= 2.; acc = 2.5
		var h := Vector3(velocity.x, 0, velocity.z).lerp(dir * sp * hold, 1. - exp(-d * acc)); var vy := velocity.y
		if swim: # look down and swim, or hold Ctrl, to dive; weightless until you surface
			jumps = 0; var ud := 0. if ui_open or busy else float(k.call(KEY_SPACE)) - float(k.call(KEY_CTRL) or k.call(KEY_V)); var pt := cpitch if rmb and mv.y > .1 else 0.; var want := (ud + sin(pt) * mv.y) * WALK * .62
			if global_position.y > wy - 1.3 and want > -.4: diving = false
			elif want < -.4: diving = true
			if diving: vy = lerpf(vy, want, 1. - exp(-d * 4.)); h *= lerpf(1., cos(pt), 1. - exp(-d * 4.)); 
			else: vy = lerpf(vy, clampf((wy - 1.18 - global_position.y) * 5., -4, 5), 1. - exp(-d * 6.))
		else:
			vy -= 22. * d; diving = false
			if charms["Featherfall Mantle"] and vy < -2.2 and not on_g and mount == "" and coyote < -.3: vy = minf(-2.2, vy + 70. * d); gliding = true # not for every stair
			vy = maxf(vy, -48.)
		velocity = Vector3(h.x, vy, h.z)
	if busy: velocity = Vector3(0, velocity.y, 0)
	if push.length_squared() > .01: velocity.x += push.x; velocity.z += push.z
	for i in [0, 2]: # the wind turns you round before the sea runs out; the world is 512 km wide
		var o: float = global_position[i] + world.land.org[i / 2]; var out := absf(o) - Land.HALF + 3000.; if out > 0. and signf(velocity[i]) == signf(o): velocity[i] *= clampf(1. - out / 160., 0., 1.)
	var was := on_g; var fv := velocity.y; floor_snap_length = 0. if velocity.y > .5 or mount == "griffin" and not on_g else .5
	if on_g and mount != "griffin": _step(d)
	if on_deck and on_g and velocity.y < .1: velocity.y = 0. # the hide below does the falling and rising for us
	move_and_slide()
	if push != Vector3.ZERO: velocity.x -= push.x; velocity.z -= push.z; push = push.lerp(Vector3.ZERO, 1. - exp(-d * 9.)) if push.length_squared() > .01 else Vector3.ZERO
	if not under_ and global_position.y < gy - .05 and not (cv != null and cv.open_(global_position)): global_position.y = gy; velocity.y = maxf(velocity.y, 0.); on_g = true
	else: on_g = is_on_floor() if mount != "griffin" else is_on_floor() and velocity.y < .6
	if was and not on_g and fv < .5 and velocity.y < .5 and mount != "griffin" and not swim and push == Vector3.ZERO: # down a stair or over the brow of a slope the feet stay on the ground
		var c_ := KinematicCollision3D.new(); var tf_ := global_transform
		if test_move(tf_, Vector3.DOWN * .7, c_) and c_.get_normal().y > .62: global_position += c_.get_travel(); velocity.y = 0.; on_g = true
	on_deck = false
	if deck >= 100:
		if (on_g or mount == "griffin" and velocity.length() < 7.) and not rode and not deck & 1 and get_parent().ships.carries(deck): rode = true; var nm: Array = get_parent().ships.called(deck); get_parent().ui.announce(nm[0], nm[1], 58); get_parent().ui.look_t = 7.
	elif deck >= 0:
		var q: Array = get_parent().motion.deck(global_position)
		if q.size() and velocity.y < .6 and (global_position.y < q[1] + .03 or was and global_position.y < q[1] + 1.):
			var up_ := deck_tf.basis.y; global_position += up_ * ((q[1] - global_position.y) / up_.y); velocity.y = maxf(velocity.y, 0.); on_deck = true; on_g = true
			if not rode: rode = true; get_parent().ui.announce(["The Eldest Swimmer", "One of the Pod", "One of the Pod", "One of the Pod", "The Sleepwalker"][deck], ["it was already old when the arch broke", "it does not seem to mind", "it does not seem to mind", "it does not seem to mind", "his brother in the lake never got up"][deck], 60); get_parent().ui.look_t = 7.
	if on_g: jumps = 0; coyote = .12
	else: coyote -= d
	if on_g and not was and fv < -5: Fx.burst(get_parent(), global_position, {n = 14, col = Color(.62, .56, .46, .4), size = .7, speed = 2.2, spread = 85., grav = Vector3(0, .3, 0), life = .7, grow = 1.6}); Fx.sound(self, "step", -4, .8)
	var hv := Vector2(velocity.x, velocity.z).length(); var dy := wrapf(yaw - pyaw, -PI, PI) / maxf(d, .001); turn = lerpf(turn, clampf(dy * .45 + mv.x * -.35, -1, 1), 1. - exp(-d * 5.))
	# feet, hooves, wings
	if on_g and hv > .8:
		step_acc += hv * d
		if step_acc > (2.2 if mount != "horse" else 1.7): step_acc = 0.; Fx.sound(self, "hoof" if mount == "horse" else "step", -17 if mount == "" else -13, randf_range(.85, 1.15)); _footfall(gy)
	if mount == "griffin" and not on_g and sin(grif.flap) < 0 and flap_s >= 0 and grif.act.get("eff", 0) > .3: Fx.sound(self, "flap", -14, randf_range(.9, 1.1))
	flap_s = sin(grif.flap); var facing := atan2(-velocity.x, -velocity.z) if hv > .8 and mv.length() > .1 and not rmb and mount == "" else yaw
	if mount == "" and rmb and mv.length() > .1: facing = yaw + atan2(-mv.x, maxf(mv.y, .0) + .35) * .8 if mv.y >= 0 else yaw
	if hold < .5: facing = roll_yaw if tuck > 0. else yaw
	body.rotation.y = lerp_angle(body.rotation.y, facing, 1. - exp(-d * (13. if mount == "" else 7.))); var fl := mount == "griffin" and not on_g
	bank = lerpf(bank, turn * (.62 if fl else .10) if mount != "" else 0., 1. - exp(-d * 3.5)); body.rotation.z = bank
	var slope := 0.
	if mount != "" and not fl and on_g: var a := global_position + f * 1.1; var b := global_position - f * 1.1; if global_position.y - gy < .6: slope = atan2(world.height(a.x, a.z) - world.height(b.x, b.z), 2.2)
	step_off = clampf(lerpf(step_off, 0., 1. - exp(-d * 14.)), -.8, 0.); body.position.y = step_off
	body.rotation.x = lerpf(body.rotation.x, asin(clampf(velocity.y / air_sp, -.9, .9)) * .85 if fl else slope, 1. - exp(-d * 5.))
	var lv := body.global_basis.inverse() * velocity; var s := {speed = hv, vel = lv, vy = velocity.y, ground = on_g or coyote > .04, mount = mount, glide = gliding, swim = swim, dive = clampf(-velocity.y / 3.7, -1, 1) if diving else 0., turn = turn, tool = tool_state, tp = tool_phase, tuck = tuck}
	var bs_: Beasts = get_parent().beasts
	if mount == "horse" and steed != "" and bs_ and bs_.kinds.has(steed):
		_friend(d, hv, s, bs_)
		if steed == "cinderhog" and hv > 8. and on_g and randf() < d * 22.: Fx.burst(get_parent(), global_position + Vector3.UP * .15 + f * -.8, {n = 3, col = Color(4., 1.6, .4), size = .05, speed = 2.4, spread = 60., life = .7, glow = true})
	elif mount == "horse": horse.horse(d, s); _seat(horse, d, s); s.bob = sin(horse.phase + .6) * minf(horse.spd / 8., 1.); s.lean = minf(horse.spd / 10., 1.) * .5
	elif mount == "griffin": grif.griffin(d, s); _seat(grif, d, s); s.bob = -sin(grif.flap) * grif.act.get("eff", 0.) * grif.air; s.lean = grif.air * .8
	else: hero.position = Vector3(0, .0, 0); hero.rotation = Vector3.ZERO
	if bs_ and (mount != "horse" or steed == ""): bs_.mine = []
	hero.hero(d, s); lantern.light_energy = lerpf(lantern.light_energy, 1.5 * maxf(world.night, .0 if shape.disabled else 0.), 1. - exp(-d * 2.)); lantern.visible = lantern.light_energy > .02
	if not cam_free: _camera(d)
	_wake(fl and velocity.length() > 27.)

func _friend(d: float, hv: float, s: Dictionary, bs_: Beasts) -> void: # on the back of one that came of its own accord
	var S: Array = Beasts.STEEDS[steed]; var K: Dictionary = bs_.kinds[steed]; var w1: float = Beasts.WALK[steed]; var run := clampf((hv - w1) / maxf(Beasts.RUN[steed] - w1, 1.), 0., 1.); sride[1] = lerpf(sride[1], minf(hv / w1, 1.) + run, 1. - exp(-d * 8.)); sride[0] = fposmod(sride[0] + minf(hv, 16.) * d * TAU / (K.legs * S[2] * lerpf(1.5, 3.7, run)), TAU)
	horse.phase = sride[0]; horse.spd = hv; var bob: float = K.legs * (sin(sride[0] * 2. + .6) * .012 * minf(sride[1], 1.) * (1. - run) + .07 * maxf(sin(sride[0] + .3), -.2) * run); hero.position = Vector3(0, S[0] * S[2] + bob - .94, S[1]); hero.rotation = Vector3(cos(sride[0] + .3) * .06 * run, 0, 0)
	s.bob = sin(sride[0] + .6) * run; s.lean = run * .5; bs_.mine = [steed, body.global_transform.scaled_local(Vector3.ONE * S[2]), sride[0], sride[1], Letters.friends.get(steed, 0.), S[2]]
func _aloft(d: float, mv: Vector2, dir: Vector3) -> void: # walking about on something that is walking
	var b: Beasts = get_parent().beasts; var tf := b.walker(perch[0], perch[1]); var a := wrapf(tf.basis.get_euler().y - perch[4], -PI, PI); perch[4] += a; yaw += a; cyaw += a
	var go := tf.basis.inverse() * dir * WALK * .6 * d; if b.back(perch[2] + go.x, perch[3] + go.z) > 0.: perch[2] += go.x; perch[3] += go.z
	else: go = Vector3.ZERO
	velocity = Vector3.ZERO; global_position = tf * Vector3(perch[2], b.back(perch[2], perch[3]), perch[3]); on_g = true; swim = false; jumps = 0; var hv := go.length() / maxf(d, .001)
	if hv > .5:
		step_acc += hv * d; body.rotation.y = lerp_angle(body.rotation.y, atan2(-dir.x, -dir.z), 1. - exp(-d * 10.))
		if step_acc > 2.2: step_acc = 0.; Fx.sound(self, "step", -19)
	else: body.rotation.y += a
	body.rotation.x = 0.; body.rotation.z = 0.; hero.position = Vector3.ZERO; hero.hero(d, {speed = hv, vel = Vector3(0, 0, -hv), vy = 0., ground = true, mount = "", glide = false, swim = false, dive = 0., turn = 0., tool = "", tp = 0.})
	eye.y = global_position.y + 1.62; if not cam_free: _camera(d)

func _carry() -> void: # standing on a sky-whale or a ship, or just above one: go where it goes. Our own speed is then speed across its back.
	var mo: Motion = get_parent().motion; var sh: Ships = get_parent().ships; if mo == null or mo.whales.is_empty() or sh == null: return
	if deck >= 100 and not sh.carries(deck): deck = -1; haul = []; rode = false
	if deck >= 0:
		var now: Transform3D = mo.carrier(deck) if deck < 100 else sh.carrier(deck); var to := now * (deck_tf.affine_inverse() * global_position); var by := to - global_position
		if by.length() < 12.: var a := wrapf(now.basis.get_euler().y - deck_tf.basis.get_euler().y, -PI, PI); global_position = to; eye += by; yaw += a; cyaw += a
		deck_tf = now
	if haul.size(): return
	var q := mo.deck(global_position); var k: int = q[0] if q.size() else sh.deck(global_position, mount == "griffin", on_g, deck)
	if k == deck: return
	if deck >= 0: velocity += mo.drift(deck) if deck < 100 else sh.drift(deck)
	if k >= 0: velocity -= mo.drift(k) if k < 100 else sh.drift(k); deck_tf = mo.carrier(k) if k < 100 else sh.carrier(k)
	else: rode = false
	deck = k
func board(no: int) -> void: # up the side of a boat
	var sh: Ships = get_parent().ships; var way := sh.aboard(no, global_position); set_mount(""); deck = no; deck_tf = sh.carrier(no); haul = [no] + way + [0., maxf(1.1, (way[0].distance_to(way[1])) / 4.5) + .5]; velocity = Vector3.ZERO; Fx.sound(self, "whoosh", -14., .8)
func _hauled(d: float) -> void:
	haul[4] += d; var t: float = haul[4]; var up_: float = haul[5] - .5; var l: Vector3 = (haul[1] as Vector3).lerp(haul[2], smoothstep(0., up_, t)) if t < up_ else (haul[2] as Vector3).lerp(haul[3], smoothstep(up_, haul[5], t))
	if t < up_: var s: float = smoothstep(0., up_, t); l.x = lerpf(haul[1].x, haul[2].x, minf(s * 2.2, 1.)); l.z = lerpf(haul[1].z, haul[2].z, minf(s * 2.2, 1.)) # to the ladder first, then up it
	global_position = deck_tf * l; velocity = Vector3.ZERO; swim = false; on_g = t >= up_; jumps = 0; var to: Vector3 = deck_tf.basis * Vector3(-signf(haul[2].x), 0, 0); body.rotation.y = lerp_angle(body.rotation.y, atan2(-to.x, -to.z), 1. - exp(-d * 12.)); body.rotation.x = 0.; body.rotation.z = 0.; step_acc += d
	if step_acc > .28: step_acc = 0.; Fx.sound(self, "step", -16., randf_range(.7, .9))
	hero.position = Vector3.ZERO; hero.hero(d, {speed = 2.6, vel = Vector3(0, 0, -2.6), vy = 0., ground = true, mount = "", glide = false, swim = false, dive = 0., turn = 0., tool = "", tp = 0.}); eye.y = global_position.y + 1.62; if not cam_free: _camera(d)
	if t >= haul[5]: haul = []; on_g = true

func _wake(on: bool) -> void: # vapour drawn off the wingtips at speed
	if not on and tips[0].is_empty(): return
	if not wake:
		wake = MeshInstance3D.new(); wake.mesh = ImmediateMesh.new(); wake.top_level = true; wake.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; var mt := StandardMaterial3D.new(); mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; mt.vertex_color_use_as_albedo = true; mt.cull_mode = BaseMaterial3D.CULL_DISABLED; mt.disable_fog = true; wake.material_override = mt; add_child(wake); wake.global_transform = Transform3D()
	var im: ImmediateMesh = wake.mesh; im.clear_surfaces(); var a := clampf((velocity.length() - 27.) / 25., 0., 1.) * .30 * lerpf(1., .35, world.night)
	for i in 2:
		var q: Array = tips[i]
		if on: var bn: int = grif.b["w3" + ["l", "r"][i]]; q.push_front(grif.sk.global_transform * sk_tip(bn, -1. if i == 0 else 1.))
		if q.size() > (34 if on else 0): q.pop_back(); if not on and not q.is_empty(): q.pop_back()
		if q.size() < 3: if not on: q.clear(); continue
		im.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
		for k in q.size():
			var t := float(k) / (q.size() - 1); var dv: Vector3 = (q[maxi(k - 1, 0)] - q[mini(k + 1, q.size() - 1)]).normalized(); var sd := dv.cross((cam.global_position - q[k]).normalized()).normalized() * lerpf(.03, .20, t); var c := Color(.92, .95, 1., a * (1. - t) * minf(k * .4, 1.))
			im.surface_set_color(c); im.surface_add_vertex(q[k] - sd); im.surface_set_color(c); im.surface_add_vertex(q[k] + sd)
		im.surface_end()
func sk_tip(bn: int, sg: float) -> Vector3: return grif.sk.get_bone_global_pose(bn) * Vector3(sg * .9, 0, .25)

func _step(d: float) -> void: # climb kerbs and stairs: probe up, forward, then down
	var m := Vector3(velocity.x, 0, velocity.z); if m.length() < .3: return
	var a := m * d + m.normalized() * .06; var tf := global_transform; var up := Vector3.UP * (.48 if mount == "" else .7)
	if not test_move(tf, a) or test_move(tf, up): return
	tf.origin += up; a = m * d + m.normalized() * .14
	if test_move(tf, a): return
	tf.origin += a; var c := KinematicCollision3D.new()
	if test_move(tf, -up, c) and c.get_normal().y > .6:
		var y := tf.origin.y + c.get_travel().y - global_position.y
		if y > .02: global_position.y += y + .005; step_off -= y

func _seat(r: Rig, d: float, s: Dictionary) -> void:
	if stable and stable.visible and stable.id != "": stable.pose(d, r, s)
	else: _ride(r)
func _ride(r: Rig) -> void:
	var i: int = r.b["chest"]; var t := r.sk.get_bone_global_pose(i) * r.sk.get_bone_global_rest(i).affine_inverse(); hero.position = t * r.seat - Vector3(0, 1.0, 0) * 1.0 + Vector3(0, .06, 0); hero.rotation = t.basis.get_euler() * .5

func _footfall(gy: float) -> void:
	if global_position.y - gy > .5 or gy < 0: return
	var wet: float = get_parent().env.wet
	if wet > .5: Fx.burst(get_parent(), global_position + Vector3.UP * .04, {n = 8, col = Color(.75, .85, .95, .6), size = .07, speed = 2., spread = 55., life = .35, kind = "hard"})
	elif mount == "horse": Fx.burst(get_parent(), global_position + Vector3.UP * .1, {n = 5, col = Color(.60, .52, .40, .30), size = .8, speed = 1., spread = 80., grav = Vector3(0, .4, 0), life = .9, grow = 1.7})

func mv_free() -> bool: return tuck <= 0.
func reach() -> float: return (220. if deck < 100 else 140.) if deck >= 0 else (70. if mount == "griffin" else 45.) # how far back the eye may go: far enough to see all of what carries us
func _clear_of(back: Vector3) -> float: # how far back from here the eye is out of the ship we stand on
	var u: Array = get_parent().ships.by_no[deck & ~1]; var n: Node3D = u[0]; var b: AABB = (n.get_child(0) as MeshInstance3D).mesh.get_aabb().grow(1.5); var tf := n.global_transform.affine_inverse(); var o := tf * eye; var v := tf.basis * back
	if not b.has_point(o): return 0.
	var far_ := 1e9; for i in 3: if absf(v[i]) > 1e-4: far_ = minf(far_, ((b.end[i] if v[i] > 0. else b.position[i]) - o[i]) / v[i])
	return far_
func _camera(d: float) -> void:
	if zoom_t > reach(): zoom_t = lerpf(zoom_t, reach(), 1. - exp(-d * 1.2)) # stepped off: come closer again, without a jerk
	loom = lerpf(loom, loom_t, 1. - exp(-d * 1.6)); zoom = lerpf(zoom, zoom_t + loom * 5.5, 1. - exp(-d * 9.)); var hgt: float = {"": 1.62, "horse": 2.5, "griffin": 2.6}[mount] + loom * 1.1; var piv := global_position + Vector3.UP * hgt
	eye.x = piv.x; eye.z = piv.z; eye.y = lerpf(eye.y, piv.y, 1. - exp(-d * 16.)) if absf(eye.y - piv.y) < 3 else piv.y
	var bs := Basis.from_euler(Vector3(cpitch, cyaw, 0)); var back := bs.z; var sph := SphereShape3D.new(); sph.radius = .22; var q := PhysicsShapeQueryParameters3D.new(); q.shape = sph; q.transform = Transform3D(Basis(), eye); var out_ := zoom; var skip: Array[RID] = [get_rid()]
	if deck >= 100 and zoom_t > 20. and get_parent().ships.carries(deck): # looked at from outside: nothing of the ship itself is in the way
		var u: Array = get_parent().ships.by_no[deck & ~1]; skip.append((u[4] as StaticBody3D).get_rid()); if u[5].size(): skip.append((u[5][1] as StaticBody3D).get_rid())
		out_ = maxf(zoom, _clear_of(back))
	q.motion = back * out_; q.exclude = skip; q.collision_mask = 1
	var r := get_world_3d().direct_space_state.cast_motion(q); var dd := out_ * r[0]; cdist = dd if dd < cdist else lerpf(cdist, dd, 1. - exp(-d * 6.)); var p := eye + back * cdist + bs.x * (.35 if mount == "" else 0.) * clampf(cdist / 4., 0, 1); var cv: Caves = get_parent().caves
	if cv == null or cv.at < 0 and not cv.open_(p, 2.): p.y = maxf(p.y, world.height(p.x, p.z) + .28)
	var hm: Home = get_parent().home; if hm and hm.at != "" and hm.room: p = hm.keep(p)
	if deck >= 0 and deck < 100: var dq: Array = get_parent().motion.deck(p); if dq.size(): p.y = maxf(p.y, dq[1] + .5)
	shake = maxf(0., shake - d * 2.2); var sv := Vector3(randf() - .5, randf() - .5, 0) * shake * .12
	var hs := velocity.length() if mount == "griffin" else Vector2(velocity.x, velocity.z).length(); cam.global_transform = Transform3D(bs, p + bs * sv); cam.fov = lerpf(cam.fov, 58. + clampf(hs - 7., 0, 10) * .9 + clampf((hs - 17.) / 43., 0, 1) * 13. + clampf(hs / 900., 0., 1.) * 14., 1. - exp(-d * 3.)); hero.visible = cdist > .9

func moved(by: Vector3) -> void: # the whole world has just been moved by this much; nothing may show
	eye -= by; deck_tf.origin -= by
	for t in tips: for i in t.size(): t[i] -= by
