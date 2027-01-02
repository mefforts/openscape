class_name Env extends Node3D
## Sky, sun, day cycle, blended weather, regional mood, lightning, ambience.
var world: World
var hour := 17.2
var realm := 0. # how far into one of the realms we are, and its air (scripts/realms.gd)
var realm_m := {}
var speed := .02        # game hours per real second
var sky_mat := ShaderMaterial.new()
var env := Environment.new()
var we := WorldEnvironment.new()
var sun := DirectionalLight3D.new()
var moonl := DirectionalLight3D.new()
var bolt_l := OmniLight3D.new()
var weather := "Clear"
var auto_weather := true
var next_w := 150.0
const W := { # cloud, storm, rain, snow, fog, dust, wind
	"Clear": [.34, 0., 0., 0., 0., 0., .7], "Clouds": [.62, .12, 0., 0., .15, 0., .9], "Soft rain": [.80, .30, .28, 0., .35, 0., .8], "Heavy rain": [.93, .62, .75, 0., .55, 0., 1.5],
	"Thunderstorm": [1., 1., 1., 0., .7, 0., 2.6], "Snow": [.86, .15, 0., .55, .6, 0., .7], "Blizzard": [1., .35, 0., 1., 1.5, 0., 2.6], "Mist": [.66, 0., 0., 0., 1.7, 0., .25], "Sandstorm": [.6, .1, 0., 0., 1.4, 1., 2.8]}
var cur := [.34, 0., 0., 0., 0., 0., .7]
var wet := 0.0
var snow := 0.0
var flash := 0.0
var bolt_t := 6.0
var hush := 0. # how far the light of the First Lamp has driven off the burning skies (lamp.gd)
var rain: MultiMeshInstance3D
var snowp: MultiMeshInstance3D
var eye := 1.25
var under := 0.
var lens: ColorRect
var dustp: MultiMeshInstance3D
var emberp: MultiMeshInstance3D
var leafp: MultiMeshInstance3D
## what falls through the air of a country in dry weather: two colours, how much, how long against how wide, how large
const FALL := {"Blossom Vale": ["ffb4d0", "fff0f4", .9, .62, 1.], "Amberwood": ["e8842c", "b8401c", .75, .55, 1.5], "Silverbirk": ["e8dc90", "f4f0c8", .34, .6, 1.], "Goldenmere Downs": ["fffbe8", "f4e8b0", .26, .35, .62], "Windmother Plateau": ["ffffff", "f0f4e0", .40, .35, .62],
	"Violet Steppe": ["d8a8f4", "f4d0f0", .45, .35, .9], "The Crownlands": ["fffbe8", "d8e0a0", .22, .4, .7], "Kingsfold": ["d8e8a0", "fff8e0", .22, .45, .8], "Suncradle": ["f0d890", "d8b060", .28, .14, 1.2], "Jadewater": ["7cc070", "e87ca0", .30, .5, 1.5], "Thornwick": ["6c8060", "98a070", .26, .10, 1.2],
	"Wraithwood": ["b0aca8", "78747c", .42, .5, 1.1], "The Hollow Hills": ["f0f0c0", "ffffff", .30, .35, .62], "Emberfall": ["48403e", "2c2628", .60, .7, .8], "Cinder Barrens": ["8c8480", "5c5450", .55, .7, .8], "Halcyon Shore": ["fff0f4", "ffc890", .18, .55, 1.], "Larkspur": ["c8b0f8", "fff0fa", .34, .55, .9], "The Verdance": ["80c060", "c8d870", .24, .5, 1.3]}
var fallen := {a = Color.WHITE, b = Color.WHITE, n = 0., w = .5, s = 1.}
func _fall(k: float, ct_: float) -> void:
	var q: Array = FALL.get(region, []); var want: float = q[2] * (1. - clampf(cur[2] * 3. + cur[3] * 3. + cur[5] * 2., 0., 1.)) * lerpf(1., .55, night) if q.size() else 0.
	if q.size() and fallen.n < .02: fallen.a = Color(q[0]); fallen.b = Color(q[1]); fallen.w = q[3]; fallen.s = q[4]
	elif q.size() and Color(q[0]) != fallen.a: want = 0. # the last country's settles before this one's begins
	fallen.n = lerpf(fallen.n, want, k); leafp.visible = fallen.n > .015 and quality > 0 and under < .5
	if not leafp.visible: return
	var mt: ShaderMaterial = leafp.multimesh.mesh.material; var br := lerpf(1., .62, night) * lerpf(1., .62, cur[1]); for x in [["amount", fallen.n], ["inside", indoor], ["clock", ct_ * .5], ["pace", .5], ["tint", Color(fallen.a.r * br, fallen.a.g * br, fallen.a.b * br, 1.)], ["tint2", Color(fallen.b.r * br, fallen.b.g * br, fallen.b.b * br, 1.)], ["wide", fallen.w], ["big", fallen.s]]: mt.set_shader_parameter(x[0], x[1])
var region := ""
var lock := false # benchmark is holding effects at fixed settings
var warm := 8 # reflections run for the first frames, behind the loading screen, so that their shaders are not built at the first doorway
var air := {low = Vector4.ZERO, high = Vector3.ZERO, sun = Color.WHITE, drift = Vector4.ZERO} # the sky of the country we are in (tools/zones.py SKY)
func gust() -> Vector3: return Vector3(.86, 0, .5) * cur[6] * (1. + .25 * sin(ct * .11))
func _air(k: float) -> void:
	var lo := Vector4(air.low.x, air.low.y, air.low.z, 0.); var hi: Vector3 = air.high; var su := Color.WHITE; var dr := Vector4(air.drift.x, air.drift.y, air.drift.z, 0.)
	if world.land and beyond.is_empty(): for z in world.land.zones: if z.name == region and z.hue.size():
		var a := Color(z.hue[0]).srgb_to_linear(); var b := Color(z.hue[1]).srgb_to_linear(); lo = Vector4(a.r, a.g, a.b, z.hue[2]); hi = Vector3(b.r, b.g, b.b); su = Color(z.hue[3])
		if z.hue[4] != "": var c := Color(z.hue[4]).srgb_to_linear(); dr = Vector4(c.r, c.g, c.b, z.hue[5])
	air.low = (air.low as Vector4).lerp(lo, k); air.high = (air.high as Vector3).lerp(hi, k); air.sun = (air.sun as Color).lerp(su, k); air.drift = (air.drift as Vector4).lerp(dr, k)
	sky_mat.set_shader_parameter("low", air.low); sky_mat.set_shader_parameter("high", air.high)
var mood := {fog = Color(.6, .7, .8), dens = .0, sat = 1.05, con = 1.04, bri = 1.0, vol = .0, tint = Color(1, 1, 1)}
var players := {}
var music := {}
var ct := 0.0
var gale := Vector4.ZERO # the wind added up: x and z by the second, and again by the sky's clock (ct)
var quality := 2
var night := 0.0
var indoor := 0.0
var eye_in := 2.1 # how far the eye opens there
var shut := false # in a place where no daylight comes at all: the sun need not be drawn
var gloom := 0. # how deep in a cave the eye is (caves.gd)
var beyond := {} # behind one of the lone doors (elsewhere.gd): its name, key light and fill
var city := 0.0
var scorch: Array = []
signal struck(p: Vector3)

func _ready() -> void:
	sky_mat.shader = load("res://shaders/sky.gdshader"); sky_mat.set_shader_parameter("nt", load("res://textures/noise.png"))
	var s := Sky.new(); s.sky_material = sky_mat; s.radiance_size = Sky.RADIANCE_SIZE_128; s.process_mode = Sky.PROCESS_MODE_INCREMENTAL
	env.sky = s; env.background_mode = Environment.BG_SKY; env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.tonemap_exposure = 1.25; env.tonemap_white = 8.
	env.glow_enabled = true; env.glow_intensity = .55; env.glow_strength = 1.05; env.glow_bloom = .03; env.glow_hdr_threshold = 1.15; env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN; env.set_glow_level(1, .4); env.set_glow_level(2, .8); env.set_glow_level(3, .8); env.set_glow_level(4, .6); env.set_glow_level(5, .4)
	env.fog_enabled = true; env.fog_mode = Environment.FOG_MODE_EXPONENTIAL; env.fog_aerial_perspective = .60; env.fog_sky_affect = 0.; env.fog_sun_scatter = .22
	env.adjustment_enabled = true; env.volumetric_fog_length = 150.; env.volumetric_fog_detail_spread = 1.6; env.volumetric_fog_ambient_inject = .25; env.volumetric_fog_anisotropy = .55; env.volumetric_fog_sky_affect = 0.
	we.environment = env; add_child(we); env.adjustment_color_correction = _grade()
	for l in [sun, moonl]:
		l.shadow_enabled = true; l.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS; l.directional_shadow_max_distance = 320.; l.directional_shadow_split_1 = .05; l.directional_shadow_split_2 = .15; l.directional_shadow_split_3 = .40; l.directional_shadow_blend_splits = true; l.shadow_bias = .04; l.shadow_normal_bias = 1.2; l.light_angular_distance = .5; l.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY; add_child(l)
	moonl.light_color = Color(.55, .68, 1.); bolt_l.omni_range = 260; bolt_l.light_color = Color(.75, .82, 1); bolt_l.light_energy = 0; add_child(bolt_l)
	var lp := AudioEffectLowPassFilter.new(); lp.cutoff_hz = 520.; AudioServer.add_bus_effect(0, lp); AudioServer.set_bus_effect_enabled(0, 0, false)
	var cl := CanvasLayer.new(); cl.layer = -1; add_child(cl); lens = ColorRect.new(); lens.set_anchors_preset(Control.PRESET_FULL_RECT); lens.mouse_filter = Control.MOUSE_FILTER_IGNORE; lens.visible = false; cl.add_child(lens); var ls := Shader.new(); ls.code = "shader_type canvas_item;uniform sampler2D s:hint_screen_texture,filter_linear;void fragment(){vec2 u=SCREEN_UV;vec2 e=smoothstep(vec2(0.),vec2(.08),u)*smoothstep(vec2(1.),vec2(.92),u);u+=vec2(sin(u.y*17.+TIME*1.3),cos(u.x*13.+TIME*1.1))*.0028*e.x*e.y;vec3 c=texture(s,u).rgb;float v=length(SCREEN_UV-.5);COLOR=vec4(c*vec3(.86,1.02,1.04)*(1.-v*v*.75),1.);}"; var lm := ShaderMaterial.new(); lm.shader = ls; lens.material = lm
	rain = _precip("rain", 5200, Vector2(.012, .85)); snowp = _precip("snow", 9000, Vector2(.06, .06)); dustp = _precip("dust", 1500, Vector2(.5, .16)); emberp = _precip("ember", 1400, Vector2(.055, .055)); leafp = _precip("leaf", 520, Vector2(.17, .17))
	for n in ["wind", "rain", "water", "falls", "forest", "jungle", "night", "city", "music_wild", "music_city", "music_castle", "music_fight", "music_keeper", "music_deep", "fel", "fire", "holy", "music_fel", "music_fire", "crowd", "music_north", "music_sand", "music_lamp", "music_glow", "music_steppe", "music_town", "music_else"]:
		if not ResourceLoader.exists("res://audio/%s.wav" % n): continue
		var p := AudioStreamPlayer.new(); var st: AudioStreamWAV = load("res://audio/%s.wav" % n); st.loop_mode = AudioStreamWAV.LOOP_FORWARD; st.loop_end = st.data.size() / 2; p.stream = st; p.volume_db = -80; add_child(p); p.play(); players[n] = p

func _grade() -> GradientTexture1D: # split toning: teal in the shadows, straw in the highlights, a soft toe so black never clips
	var g := Gradient.new(); g.offsets = PackedFloat32Array([0., .12, .35, .65, 1.]); g.colors = PackedColorArray([Color(.012, .018, .024), Color(.112, .124, .130), Color(.345, .350, .340), Color(.668, .650, .612), Color(1., .985, .935)]); var t := GradientTexture1D.new(); t.gradient = g; t.width = 256; return t

func _precip(kind: String, n: int, sz: Vector2) -> MultiMeshInstance3D:
	var q := QuadMesh.new(); q.size = sz; var sh := Shader.new()
	sh.code = """shader_type spatial;render_mode unshaded,cull_disabled,depth_draw_never,shadows_disabled,fog_disabled,blend_%s;
global uniform vec3 wind;global uniform vec4 gale;uniform float pace=.55;uniform float amount=0.;uniform vec4 tint:source_color=vec4(1.);uniform float inside=0.;uniform float clock=0.;uniform vec4 tint2:source_color=vec4(1.);uniform float wide=1.;uniform float big=1.;varying float f;varying float g;varying float e;
float h(float n){return fract(sin(n)*43758.5453);}
void vertex(){float id=float(INSTANCE_ID);vec3 r=vec3(h(id*1.31),h(id*2.17+3.),h(id*3.71+7.));vec3 B=vec3(%s);vec3 v=vec3(wind.x*%s,-%s*(.8+.4*r.x),wind.z*%s);vec3 p=r*B+vec3(gale.z*%s*pace,v.y*clock,gale.w*%s*pace)%s;vec3 c=CAMERA_POSITION_WORLD;p=mod(p-c,B)-B*.5;
 vec3 up=%s;vec3 vd=normalize(p);vec3 sd=normalize(cross(up,vd));e=r.y;g=%s;vec3 w=c+p+(sd*VERTEX.x+up*VERTEX.y)*big*(.7+.6*r.z);f=step(h(id*5.3),amount)*smoothstep(B.x*.5,B.x*.3,length(p))*smoothstep(1.1,3.2,length(p))*(1.-inside);if(f<.01)w=vec3(0.,-9999.,0.);VERTEX=(inverse(MODEL_MATRIX)*vec4(w,1.)).xyz;}
float leaf_(vec2 q,float id){ // broad and notched like a petal, or long and pointed like a leaf, by how wide the country wants them; seen edge on it is narrow
 float t=q.y+.5;float petal=smoothstep(.56,.62,wide);float w=mix(pow(max(sin(3.14159*pow(clamp(t,0.,1.),.78)),0.),1.25)*.62,pow(max(sin(3.14159*pow(clamp(t,0.,1.),1.35)),0.),.62)*.56,petal)*wide;
 float x=abs(q.x+.10*(id-.5)*sin(t*3.14));float n=petal*(1.-smoothstep(0.,.10,x))*.10;w=max(w*g,.015);return smoothstep(w,w*.86,x)*step(0.,t)*smoothstep(1.-n,.985-n,t);}
void fragment(){vec2 q=UV-.5;float a=%s;ALBEDO=mix(tint.rgb,tint2.rgb,%s);if(wide<.99){float t=UV.y;float x=q.x/max(wide*g,.05);ALBEDO*=(.66+.44*g)*(1.-.30*smoothstep(.075,.0,abs(x))*(1.-t*.6))*(1.+.28*clamp(x*1.6,-1.,1.)*sin(e*40.))*mix(.80,1.08,t);}ALPHA=a*f*tint.a;}""" % ({
	"rain": ["mix", "34.,22.,34.", "3.2", "17.", "3.2", "3.2", "3.2", "", "normalize(v)", "1.", "smoothstep(.5,.1,abs(q.x))*smoothstep(.5,.2,abs(q.y))", "0."],
	"snow": ["mix", "26.,16.,26.", "3.4", "1.7", "3.4", "3.4", "3.4", "+vec3(sin(clock*1.3+r.x*40.),0.,cos(clock*1.1+r.z*40.))*.45", "normalize(cross(vd_(p),vec3(1.,0.,.2)))", "1.", "smoothstep(.5,.15,length(q))", "0."],
	"leaf": ["mix", "38.,18.,38.", "3.", ".85", "3.", "3.", "3.", "+vec3(sin(clock*1.7+r.x*40.),.5*sin(clock*2.3+r.y*30.),cos(clock*1.4+r.z*40.))*.8", "normalize(vec3(sin(clock*2.1+r.x*50.),.35+cos(clock*1.6+r.y*50.),sin(clock*1.8+r.z*50.)))", ".22+.78*abs(sin(clock*(2.2+r.x*2.)+r.z*40.))", "leaf_(q,e)", "clamp(e+(g-.6)*.5,0.,1.)"],
	"ember": ["add", "44.,20.,44.", "1.5", "(-1.5)", "1.5", "1.5", "1.5", "+vec3(sin(clock*1.9+r.x*40.),0.,cos(clock*1.6+r.z*40.))*.9", "normalize(cross(vd_(p),vec3(1.,0.,.2)))", "length(p)", "(exp(-dot(q,q)*90.)+.30*smoothstep(.5,.0,length(q))*smoothstep(.5,.0,length(q)))*(.62+.38*sin(clock*9.+e*50.))*smoothstep(2.5,8.,g)", "0."],
	"dust": ["mix", "46.,14.,46.", "9.", ".2", "9.", "9.", "9.", "+vec3(0.,sin(clock+r.x*30.)*.6,0.)", "normalize(cross(vd_(p),normalize(vec3(wind.x,0.,wind.z)+1e-3)))", "1.", "smoothstep(.5,.0,abs(q.x))*smoothstep(.5,.0,abs(q.y))", "0."]}[kind] as Array)
	sh.code = sh.code.replace("float h(float n)", "vec3 vd_(vec3 p){return normalize(p);}\nfloat h(float n)")
	var m := ShaderMaterial.new(); m.shader = sh; m.set_shader_parameter("tint", {"rain": Color(.72, .80, .90, .34), "snow": Color(1, 1, 1, .9), "dust": Color(.86, .62, .38, .22), "ember": Color(1., .4, .1, 1.), "leaf": Color.WHITE}[kind]); q.material = m
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = q; mm.instance_count = n; for i in n: mm.set_instance_transform(i, Transform3D())
	var g := MultiMeshInstance3D.new(); g.multimesh = mm; g.custom_aabb = AABB(Vector3(-9999, -9999, -9999), Vector3(19998, 19998, 19998)); g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; g.visible = false; add_child(g); return g

func set_quality(q: int) -> void: # 0 performance, 1 balanced, 2 high, 3 ultra
	quality = q; env.ssao_enabled = q >= 3; env.ssao_radius = 1.6; env.ssao_intensity = 2.0; env.ssao_power = 1.4; RenderingServer.environment_set_ssao_quality(RenderingServer.ENV_SSAO_QUALITY_MEDIUM, true, .5, 2, 50., 300.); RenderingServer.environment_set_ssil_quality(RenderingServer.ENV_SSIL_QUALITY_MEDIUM if q == 3 else RenderingServer.ENV_SSIL_QUALITY_LOW, true, .5, 4, 50., 300.); env.ssil_enabled = q >= 3; env.ssil_intensity = .8
	env.ssr_enabled = q >= 2; env.ssr_max_steps = 40 if q == 2 else 72; env.ssr_fade_out = 1.6; env.volumetric_fog_enabled = q >= 2; env.sdfgi_enabled = q >= 3; env.sdfgi_use_occlusion = true; env.sdfgi_cascades = 5; env.sdfgi_min_cell_size = .25; env.sdfgi_energy = 1.35; env.sdfgi_y_scale = Environment.SDFGI_Y_SCALE_75_PERCENT
	RenderingServer.directional_shadow_atlas_set_size([2048, 3072, 4096, 6144][q], true); RenderingServer.directional_soft_shadow_filter_set_quality([1, 2, 3, 3][q])
	for l in [sun, moonl]: l.light_angular_distance = .5 if q == 3 else 0.; l.directional_shadow_blend_splits = false # penumbrae that widen with distance. Blending the seams, one step finer a filter and 420 m of it made this 45 of 80 ms among the wagons
	for l in [sun, moonl]: l.directional_shadow_max_distance = [110., 170., 220., 300.][q] # the baked far light carries on from here
	var vp := get_viewport(); vp.msaa_3d = [Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_2X, Viewport.MSAA_4X][q]; vp.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA if q == 0 else Viewport.SCREEN_SPACE_AA_SMAA
	vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR if q <= 1 else Viewport.SCALING_3D_MODE_BILINEAR; vp.scaling_3d_scale = [.75, .80, 1., 1.][q]; vp.mesh_lod_threshold = [3., 1.6, 1., .7][q]
	world.mat("surface").set_shader_parameter("gi_fill", .30 if q == 3 else 0.); env.sdfgi_read_sky_light = true; env.sdfgi_bounce_feedback = .5
	rates([.12, .09, .065, 0.][q]); world.set_grass([1, 2, 2, 2][q]); world.mat("water").set_shader_parameter("ssr", 0. if q == 0 else 1.)

var wetroad: MeshInstance3D ## the mirror in the city's streets, see wetroad.gdshader
func _streets() -> void:
	wetroad = MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(1520, 1520); wetroad.mesh = pm; wetroad.material_override = world.mat("wetroad"); wetroad.material_override.render_priority = -20; wetroad.position = Vector3(1180, 6.5, 330)
	wetroad.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; wetroad.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; wetroad.sorting_offset = -400; wetroad.add_to_group("wetroad"); add_child(wetroad)

var fine: Rates
var touch: Contact ## High only: Ultra has the engine's own, and has to draw the slopes for its other light anyway
func rates(lim: float, deep := .30) -> void: ## 0 shades every pixel; otherwise see rates.gd
	var vp := get_viewport()
	if lim <= 0.:
		vp.vrs_mode = Viewport.VRS_DISABLED; we.compositor = null
		return
	if not fine: fine = Rates.new()
	fine.lim = lim; fine.deep = deep; var c := Compositor.new(); if not touch: touch = Contact.new()
	touch.enabled = quality == 2; c.compositor_effects = [touch, fine]; we.compositor = c
	vp.vrs_texture = fine.tex; vp.vrs_mode = Viewport.VRS_TEXTURE; vp.vrs_update_mode = Viewport.VRS_UPDATE_ALWAYS

func sm(a: float, b: float, x: float) -> float: return smoothstep(a, b, x)

func region_at(p: Vector3) -> String:
	if beyond.size(): return beyond.name
	if Hold.within: return "The Stillwatch"
	if world.land and world.land.away(p.x, p.z):
		var z: int = world.land.zone_at(p.x, p.z); return "The Inner Sea" if z < 0 else world.land.zones[z].name
	var c := Vector2(p.x, p.z)
	if p.x < -604. and p.x > -4618. and absf(p.z + 800.) < 150. and p.y > world.height(p.x, p.z) + 7.: return "The Forsworn Span"
	if p.x < -3072.: return "The Shallow Sea" if world.height(p.x, p.z) < -8 else ("The Everkiln" if p.x + 6144. + .22 * p.z < -300. else "The Vilemarch")
	if maxf(absf(c.x + 480), absf(c.y + 800)) < 150: return "Hollowcrown Keep"
	if c.distance_to(Vector2(520, 560)) < 185: return "Larkspur"
	if c.distance_to(Vector2(1180, 330)) < 660: return "Vantage City"
	if c.distance_to(Vector2(1050, -960)) < 560: return "Embermesa"
	if p.z < -760: return "The Frostspine"
	if c.distance_to(Vector2(-1130, 560)) < 640: return "The Verdance"
	if c.distance_to(Vector2(-90, -390)) < 260: return "Mirrormere"
	if absf(c.x) > 1900 or absf(c.y) > 1880 or world.height(p.x, p.z) < -8: return "The Shallow Sea"
	return "Hearthwood"
const EYE := {"The Frostspine": 1.02, "Saltglass Flats": .84, "Frostmarch": 1.04, "Bonewhite": 1.02}
func mood_of(r: String) -> Array:
	if MOOD.has(r): return MOOD[r]
	for z in (world.land.zones if world.land else []): if z.name == r: return [Color(z.fog), z.dens, z.sat, 1.10, 1., .012]
	return [Color(.62, .70, .76), .00018, .94, 1.08, .99, .008]
const MOOD := { # fog colour, fog density, saturation, contrast, brightness, volumetric density
	"Hearthwood": [Color(.70, .67, .56), .00046, .92, 1.10, .98, .016], "Hollowcrown Keep": [Color(.50, .52, .56), .00070, .82, 1.14, .95, .024], "Larkspur": [Color(.74, .68, .58), .00040, .94, 1.08, 1.0, .012], "Vantage City": [Color(.48, .47, .62), .00072, 1.08, 1.14, .97, .024],
	"The Stillwatch": [Color(.40, .43, .45), .00100, .86, 1.07, 1.02, .030],
	"Embermesa": [Color(.86, .62, .42), .00066, .96, 1.10, 1.0, .014], "The Frostspine": [Color(.66, .72, .80), .00056, .80, 1.10, .99, .016], "The Verdance": [Color(.44, .54, .42), .00105, .94, 1.12, .95, .036], "Mirrormere": [Color(.62, .66, .64), .00054, .88, 1.10, .97, .022], "The Shallow Sea": [Color(.62, .70, .74), .00036, .94, 1.08, .99, .010],
	"The Forsworn Span": [Color(.66, .66, .60), .00042, .98, 1.10, 1.0, .016], "The Vilemarch": [Color(.24, .31, .19), .00044, 1.10, 1.20, 1.0, .010], "The Everkiln": [Color(.44, .22, .15), .00048, 1.12, 1.20, 1.0, .010]}

func update(delta: float, cam: Camera3D, p: Vector3) -> void:
	hour = fposmod(hour + delta * speed, 24.); ct += delta * (1. + cur[6]); var wd := gust(); gale += Vector4(wd.x, wd.z, wd.x * (1. + cur[6]), wd.z * (1. + cur[6])) * delta; var k := 1. - exp(-delta * .45)
	region = region_at(p)
	if auto_weather:
		next_w -= delta
		if next_w < 0: next_w = randf_range(110, 220); var opts: Array = {"The Stillwatch": ["Clouds", "Mist", "Clouds", "Thunderstorm"], "The Vilemarch": ["Clear", "Clouds", "Clouds", "Mist"], "The Everkiln": ["Clear", "Clear", "Clouds"], "The Frostspine": ["Clear", "Snow", "Blizzard", "Mist"], "Embermesa": ["Clear", "Clear", "Sandstorm", "Clouds"], "The Verdance": ["Clear", "Mist", "Heavy rain", "Thunderstorm"], "Vantage City": ["Clouds", "Heavy rain", "Soft rain", "Clear", "Thunderstorm"]}.get(region, world.land.zone.get("sky", ["Clear", "Clear", "Clouds", "Soft rain", "Thunderstorm", "Mist"])); weather = opts.pick_random()
	for i in 7: cur[i] = lerpf(cur[i], W[weather][i], k)
	apply(delta, cam, p, k)

func snap(cam: Camera3D, p: Vector3) -> void:
	for i in 7: cur[i] = W[weather][i]
	wet = 1. if cur[2] > .3 else cur[2] * 1.5; snow = cur[3]; region = region_at(p); apply(.0001, cam, p, 1.)

func apply(delta: float, cam: Camera3D, p: Vector3, k: float) -> void:
	var hr := hour; if realm > 0. and realm_m.has("hour"): hr += wrapf(realm_m.hour - hour, -12., 12.) * smoothstep(0., 1., realm) # there are places that keep to an hour of their own
	var a := (hr - 6.) / 24. * TAU; var sd := Vector3(cos(a) * .86, sin(a), .32 + .22 * cos(a)).normalized(); var md := Vector3(-cos(a) * .8, -sin(a) * .8 + .12, .55).normalized()
	night = sm(.10, -.12, sd.y); world.night = night; world.indoor = 1. if beyond.size() else maxf(indoor, under); var gold := sm(.36, .03, absf(sd.y - .02)); var occ: float = 1. - cur[0] * .30 - cur[1] * .52 - cur[5] * .3
	if sd.y > -.09: sun.look_at_from_position(sd * 10., Vector3.ZERO)
	if md.y > -.05: moonl.look_at_from_position(md * 10., Vector3.ZERO)
	sun.visible = sd.y > -.07; moonl.visible = sd.y <= -.07 and md.y > 0
	sun.light_color = Color(1., .905, .755).lerp(Color(1., .69, .43), gold); sun.light_energy = 3.1 * sm(-.07, .12, sd.y) * maxf(occ, .10); moonl.light_energy = .85 * sm(0, .2, md.y) * maxf(occ, .2) * sm(-.07, -.16, sd.y)
	var vl := (1. - hush) * sm(-2050., -3700., p.x) * (0. if world.land and world.land.away(p.x, p.z) else 1.); var fi := sm(-6204., -6704., p.x + .22 * p.z) * vl; var fe := vl - fi # under the fel sky, and under the burning one
	sun.light_color = sun.light_color.lerp(Color(1., .97, .78), fe * .65).lerp(Color(1., .66, .40), fi * .7); sun.light_energy *= 1. - .22 * fe - .16 * fi; moonl.light_color = Color(.55, .68, 1.).lerp(Color(.62, 1., .50), fe * .8).lerp(Color(1., .60, .42), fi * .8)
	var ec := cam.global_position; var og: Vector2 = world.land.org if world.land else Vector2.ZERO; var rf := Vector3(-5844. - ec.x - og.x, 1650. - ec.y, 150. - ec.z - og.y) # the storm stays over its own island
	sky_mat.set_shader_parameter("vile", Vector4(fe, fi, 1. - sm(16000., 30000., Vector2(rf.x, rf.z).length()), 0.)); sky_mat.set_shader_parameter("rift", rf)
	# blue hour and moonlight: the sky keeps lighting the land, with a cool fill under it
	city = lerpf(city, 1. if region == "Vantage City" else 0., k if delta > .001 else 1.); var blue := sm(.17, .0, sd.y) * lerpf(1., .35, sm(-.10, -.30, sd.y)); env.ambient_light_energy = lerpf(1.18 + gold * .45, 2.9 + city * .3, night) + blue * 2.6 * (1. - vl) + 1.1 * vl; env.ambient_light_sky_contribution = lerpf(lerpf(1., .66, maxf(night, blue * .9)), .45, vl); env.ambient_light_color = Color(.24, .33, .52).lerp(Color(.40, .36, .52), blue * .6).lerp(Color(.42, .30, .62), city).lerp(Color(.30, .34, .40), fe).lerp(Color(.40, .32, .36), fi)
	# on dark soil under a low sun next to nothing is thrown back up, and a wood in the morning was black: the eye opens up to the sky between the trunks
	var dim := sm(.17, .05, soil.r * .3 + soil.g * .55 + soil.b * .15) * sm(.80, .35, sd.y) * (1. - night) * (1. - indoor) * (1. - vl); env.ambient_light_energy *= 1. + 2.6 * dim
	var m: Array = mood_of(region)
	if realm > 0.:
		m = [m[0].lerp(realm_m.fog, realm), lerpf(m[1], realm_m.dens, realm), lerpf(m[2], realm_m.sat, realm), lerpf(m[3], realm_m.con, realm), m[4], lerpf(m[5], realm_m.vol, realm)]; var dk_: float = realm * maxf(night, blue * .8); env.ambient_light_energy *= 1. + realm_m.boost * dk_; env.ambient_light_color = env.ambient_light_color.lerp(realm_m.amb, dk_ * .7); env.ambient_light_sky_contribution = lerpf(env.ambient_light_sky_contribution, .48, dk_)
	var fk := k if delta > .001 else 1.; _air(fk); sun.light_color = sun.light_color * air.sun
	mood.fog = mood.fog.lerp(m[0], fk); mood.dens = lerpf(mood.dens, m[1], fk); mood.sat = lerpf(mood.sat, m[2], fk); mood.con = lerpf(mood.con, m[3], fk); mood.bri = lerpf(mood.bri, m[4], fk); mood.vol = lerpf(mood.vol, m[5], fk)
	# with the sun high the air is thinner and bluer, so far things keep their shape
	var day: float = (1. - gold) * (1. - night) * (1. - cur[1]); var fc: Color = mood.fog.lerp(Color(.55, .66, .80), .42 * day * (1. - vl)) * lerpf(1., .055 + .10 * vl, night); fc = fc.lerp(Color(1., .70, .50) * .78, gold * .30 * (1. - night) * (1. - vl)); fc = fc.lerp(Color(.80, .52, .28) * lerpf(1., .15, night), cur[5] * .85); fc = fc * lerpf(1., .55, cur[1])
	eye = lerpf(eye, EYE.get(region, 1.25) if night < .5 else 1.25, k if delta > .001 else 1.); env.tonemap_exposure = eye # eyes adapt to glare
	env.fog_sky_affect = clampf(cur[5] * .94 + smoothstep(.6, 1.5, cur[4]) * (.35 + .55 * cur[3]), 0., .95)
	env.fog_light_color = fc; RenderingServer.set_default_clear_color(fc.linear_to_srgb()); env.fog_density = mood.dens * lerpf(1., .62, day) * lerpf(1., .42, smoothstep(110., 430., cam.global_position.y)) * lerpf(1., .5, smoothstep(430., 1100., cam.global_position.y)) + cur[4] * .0022 + cur[5] * .006 + cur[2] * .0010; env.fog_light_energy = .9 + flash * .8; env.fog_height = 14.; env.fog_height_density = .0015 + cur[4] * .012 if p.y < 60 else 0.
	env.volumetric_fog_density = mood.vol * (.05 + gold * .11 + night * .12) + cur[4] * .012 + cur[2] * .008; env.volumetric_fog_albedo = fc.lerp(Color(1, 1, 1), .55)
	var up: Vector3 = sd if sun.visible else md; var az := clampf((rad_to_deg(atan2(up.z, up.x)) - 30.) / 145. * 7., 0., 6.999); var wt := [0., 0., 0., 0., 0., 0., 0., 0.]; wt[int(az)] = 1. - fposmod(az, 1.); wt[int(az) + 1] = fposmod(az, 1.) # which baked horizons the light stands between
	var lc: Color = sun.light_color.srgb_to_linear() * sun.light_energy if sun.visible else moonl.light_color.srgb_to_linear() * moonl.light_energy; var fl: Color = fc.srgb_to_linear(); var sk := Color(.40, .47, .58).lerp(Color(.62, .47, .42), gold * .6) * lerpf(1., .045, night) * lerpf(1., .5, cur[1]); var gs := RenderingServer
	gs.global_shader_parameter_set("far_wa", Vector4(wt[0], wt[1], wt[2], wt[3])); gs.global_shader_parameter_set("far_wb", Vector4(wt[4], wt[5], wt[6], wt[7])); gs.global_shader_parameter_set("far_sun_", Vector4(up.x, up.y, up.z, lerpf(1., .35, night)))
	gs.global_shader_parameter_set("far_col", Vector4(lc.r, lc.g, lc.b, sun.directional_shadow_max_distance)); gs.global_shader_parameter_set("far_amb", Vector4(sk.r, sk.g, sk.b, env.fog_density)); gs.global_shader_parameter_set("far_fog", Vector4(fl.r, fl.g, fl.b, 1.) * env.fog_light_energy)
	env.adjustment_saturation = mood.sat * lerpf(1., .82, cur[1]); env.adjustment_contrast = mood.con; env.adjustment_brightness = mood.bri
	if not plain: # a stronger key and a thinner fill, so that sun and shade part company; cleaner colour; less of a veil on a clear day
		var clear: float = (1. - night) * (1. - cur[1]) * (1. - cur[4]); sun.light_energy *= 1. + .20 * clear * (1. - .4 * gold); env.ambient_light_energy *= 1. - .22 * clear * (1. - gold) * (1. - vl); env.fog_density *= 1. - .22 * clear
		env.adjustment_saturation *= 1.12; env.adjustment_contrast += .055 * (1. - night * .6) - .09 * vl; env.ambient_light_energy *= 1. + .9 * fi + 1.1 * fe
	if shut: sun.visible = false; moonl.visible = false
	if gloom > .002: # under the land the sky lights nothing; the eye opens up, and the air is still
		env.ambient_light_energy *= lerpf(1., .10, gloom); env.fog_density *= 1. - .85 * gloom; env.fog_height_density *= 1. - gloom; env.tonemap_exposure = lerpf(eye, eye_in, gloom); env.volumetric_fog_density = lerpf(env.volumetric_fog_density, .012, gloom); env.fog_light_energy *= 1. - .8 * gloom
	env.adjustment_contrast -= .09 * dim # more contrast than this cuts the shade off at black
	wet = move_toward(wet, 1. if cur[2] > .2 else 0., delta * (.05 if cur[2] > .2 else .015)); snow = move_toward(snow, cur[3], delta * .035)
	if not lock: # mirror-like surfaces only exist on wet ground, in the city and under a roof; dry countryside does not pay for a full-screen reflection pass
		warm = maxi(warm - 1, 0); env.ssr_enabled = quality >= 2 and under < .5 and (warm > 0 or wet > .12 or indoor > .3 or region in ["The Frostspine", "Saltglass Flats", "Frostmarch"]) and (region != "Vantage City" or indoor > .3 or warm > 0) # the city has a mirror of its own
		if not wetroad: _streets()
		wetroad.visible = quality >= 1 and world.land.org == Vector2.ZERO and maxf(night, wet) > .03 and snow < .5 and Vector2(cam.global_position.x - 1180., cam.global_position.z - 330.).length() < 940. and cam.global_position.y > 6.6
	var sp := RenderingServer; var wd := gust()
	sp.global_shader_parameter_set("wetness", wet); sp.global_shader_parameter_set("raining", cur[2]); sp.global_shader_parameter_set("snowfall", snow); sp.global_shader_parameter_set("night", night); sp.global_shader_parameter_set("wind", wd); sp.global_shader_parameter_set("gale", gale); sp.global_shader_parameter_set("player_pos", p)
	for q in [["sun", sd], ["moon", md], ["cover", maxf(cur[0], .60 * vl)], ["storm", cur[1]], ["nightf", night], ["flash", flash], ["ct", ct], ["dust", cur[5]]]: sky_mat.set_shader_parameter(q[0], q[1])
	for q in [[rain, cur[2]], [snowp, cur[3]], [dustp, cur[5]]]:
		q[0].visible = q[1] > .02
		if q[0].visible: var mt: ShaderMaterial = q[0].multimesh.mesh.material; mt.set_shader_parameter("amount", q[1]); mt.set_shader_parameter("inside", indoor); mt.set_shader_parameter("clock", ct * .55); var c0: Color = mt.get_shader_parameter("tint"); var br := lerpf(1., .30, night); mt.set_shader_parameter("tint", Color({rain: Color(.72, .80, .90), snowp: Color(1, 1, 1), dustp: Color(.86, .62, .38)}[q[0]] * br, c0.a))
	_fall(k if delta > .001 else 1., ct)
	emberp.visible = vl > .05 or air.drift.w > .02
	if emberp.visible and vl <= .05: var em: ShaderMaterial = emberp.multimesh.mesh.material; em.set_shader_parameter("amount", air.drift.w); em.set_shader_parameter("inside", indoor); em.set_shader_parameter("clock", ct * .30); em.set_shader_parameter("pace", .30); var dc := Vector3(air.drift.x, air.drift.y, air.drift.z) * lerpf(2.2, 3.4, night); em.set_shader_parameter("tint", Color(dc.x, dc.y, dc.z))
	elif emberp.visible: var em: ShaderMaterial = emberp.multimesh.mesh.material; em.set_shader_parameter("amount", vl * lerpf(.40, .85, fi)); em.set_shader_parameter("inside", indoor); em.set_shader_parameter("clock", ct * .55); em.set_shader_parameter("pace", .55); em.set_shader_parameter("tint", Color(1.6, 3.4, .5).lerp(Color(5., 1.7, .35), fi / maxf(vl, .01)))
	# below the surface: thick teal water, light that dies with depth, a slow lens wobble and muffled sound
	var cp := cam.global_position; under = 1. if cp.y < -.10 and cp.y > world.height(cp.x, cp.z) else 0.; lens.visible = under > 0.; AudioServer.set_bus_effect_enabled(0, 0, under > 0.)
	if under > 0.:
		var dk := exp(cp.y * .055) * lerpf(1., .07, night) * lerpf(1., .5, cur[1]); var wc := (Color(.10, .52, .58) if cp.x > -900 else Color(.10, .56, .48)) * dk; env.fog_light_color = wc; sky_mat.set_shader_parameter("murk", Vector4(wc.r, wc.g, wc.b, 1.) * Vector4(.9, .9, .9, 1.)); env.fog_density = .025; env.fog_sky_affect = 1.; env.fog_light_energy = 1.; env.fog_sun_scatter = .5; env.fog_height_density = 0.; env.volumetric_fog_density = .02; env.volumetric_fog_albedo = Color(.3, .8, .85); for q in [rain, snowp, dustp]: q.visible = false
	else: env.fog_sun_scatter = .22; sky_mat.set_shader_parameter("murk", Vector4.ZERO)
	flash = maxf(0., flash - delta * 3.4); bolt_l.light_energy = flash * 26.
	if cur[1] > .8 and delta > .001:
		bolt_t -= delta
		if bolt_t < 0: bolt_t = randf_range(3.5, 11.); strike(p)
	_ground(p, lc)
	if beyond.size(): _beyond()
	elif rich: rich = false; env.ssil_enabled = quality >= 3
	_audio(delta, p)

var rich := false # indoors, where there is little to draw, High can have what Ultra has
var plain := false # pictures only: without the lighting of 2026-12-31, to compare
var soil := Color(.10, .105, .05)
const SOIL := {"Embermesa": Color(.34, .15, .07), "The Frostspine": Color(.52, .58, .66), "The Vilemarch": Color(.15, .16, .135), "The Everkiln": Color(.09, .05, .04), "Vantage City": Color(.10, .10, .11), "Hollowcrown Keep": Color(.40, .355, .28), "The Verdance": Color(.05, .085, .03)}
func _ground(p: Vector3, light: Color) -> void: # light that comes back up from what lies about us
	var g: Color = SOIL.get(region, Color(.115, .115, .055))
	if world.land and world.land.away(p.x, p.z): var x: float = p.x + world.land.org.x; var z: float = p.z + world.land.org.y; var a: Color = world.land.look(0, x, z); var b: Color = world.land.look(1, x, z); g = Color(b.r * b.r, b.g * b.g, b.b * b.b).lerp(Color(a.r * a.r, a.g * a.g, a.b * a.b), a.a)
	g = g.lerp(Color(.55, .60, .68), snow * .8); soil = soil.lerp(g, .06) if absf(soil.r - g.r) < .9 and not lock else g; var up: float = (sun if sun.visible else moonl).global_basis.z.y
	var e: Color = soil * light * maxf(up, 0.) * (0. if plain or quality < 1 else .85); RenderingServer.global_shader_parameter_set("bounce_c", Vector3(e.r, e.g, e.b))
func _beyond() -> void: # neither hour nor weather gets in there
	sun.visible = true; moonl.visible = false; sun.look_at_from_position(Vector3(4.6, 7.4, 5.2), Vector3.ZERO); sun.light_color = beyond.key; sun.light_energy = beyond.e; if beyond.has("deep"): sun.shadow_enabled = false # under the ground there is a roof on everything
	env.ambient_light_sky_contribution = 0.; env.ambient_light_color = beyond.fill; env.ambient_light_energy = 2.3; env.glow_intensity = .34; env.glow_bloom = 0.; env.fog_density = 0.; env.fog_height_density = 0.; env.volumetric_fog_density = 0.; env.fog_sky_affect = 0.; env.adjustment_saturation = 1.10; env.adjustment_contrast = 1.10; env.adjustment_brightness = 1.; env.tonemap_exposure = 1.25; env.ssr_enabled = false; world.night = 1.; flash = 0.; bolt_t = 6.
	for q in [rain, snowp, dustp, emberp, leafp]: q.visible = false
	if quality >= 2 and not plain and not rich: rich = true; env.ssil_enabled = true; env.ssil_intensity = 1.1
	for q in [["wetness", 0.], ["raining", 0.], ["snowfall", 0.], ["night", 1.], ["wind", Vector3(.2, 0, .1)], ["far_amb", Vector4(.05, .05, .07, 0.)], ["bounce_c", Vector3.ZERO]]: RenderingServer.global_shader_parameter_set(q[0], q[1])
func strike(p: Vector3, at := Vector3.INF) -> void:
	var q := at
	if at == Vector3.INF: var a := randf() * TAU; var d := randf_range(28, 190); q = Vector3(p.x + cos(a) * d, 0, p.z + sin(a) * d); q.y = maxf(world.height(q.x, q.z), 0.)
	flash = 1.; bolt_l.position = q + Vector3.UP * 26; var im := ImmediateMesh.new(); var mt := StandardMaterial3D.new(); mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mt.albedo_color = Color(6, 7, 10); mt.cull_mode = BaseMaterial3D.CULL_DISABLED
	im.surface_begin(Mesh.PRIMITIVE_TRIANGLES, mt); _bolt(im, q, q + Vector3(randf_range(-40, 40), 190, randf_range(-40, 40)), .34, 3); im.surface_end()
	var mi := MeshInstance3D.new(); mi.mesh = im; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi); var tw := create_tween(); tw.tween_interval(.09); tw.tween_property(mi, "visible", false, 0); tw.tween_interval(.05); tw.tween_property(mi, "visible", true, 0); tw.tween_interval(.08); tw.tween_callback(mi.queue_free)
	struck.emit(q)
	get_tree().create_timer(clampf(p.distance_to(q) / 120., .05, 2.5)).timeout.connect(func(): Fx.sound(self, "thunder", clampf(4. - p.distance_to(q) * .05, -14, 4), randf_range(.8, 1.1)))

func _bolt(im: ImmediateMesh, a: Vector3, b: Vector3, w: float, depth: int) -> void:
	var n := clampi(int(a.distance_to(b) / 13.), 7, 44) if w > .4 else 14; var pr := a; var L := a.distance_to(b)
	for i in range(1, n + 1):
		var c := a.lerp(b, float(i) / n) + (Vector3(randf() - .5, (randf() - .5) * .4, randf() - .5) * L * (.09 if n <= 14 else 1.5 / n) if i < n else Vector3.ZERO)
		for s in [Vector3(w, 0, 0), Vector3(0, 0, w)]: for v in [pr - s, pr + s, c + s, pr - s, c + s, c - s]: im.surface_add_vertex(v)
		if depth > 0 and randf() < (.22 if n <= 14 else 5. / n): _bolt(im, c, c + Vector3(randf() - .5, -.45, randf() - .5) * L * .32, w * .45, depth - 1)
		pr = c

const BIRDS := ["Goldenmere Downs", "Bellwether Coast", "The Crownlands", "Kingsfold", "Amberwood", "Blossom Vale", "Silverbirk", "Jadewater", "Thornwick", "The Hollow Hills", "Greywater", "Suncradle"]
var OWN_TUNE: Array = []
var din := 0. # voices nearby, from the townsfolk
func _vol(n: String, v: float, d: float) -> void:
	if n.begins_with("music") and n != "music_fight" and n != "music_keeper" and maxf(strife[0], strife[1]) > .5: v = 0.; d *= 2.5 # everything else falls silent for a fight
	var p: AudioStreamPlayer = players[n]; p.volume_db = linear_to_db(clampf(lerpf(db_to_linear(p.volume_db), v, 1. - exp(-d * 1.2)), .0001, 1.)); p.stream_paused = p.volume_db < -76. # nobody hears it, nobody mixes it
var strife := [0., 0.] # how much of a fight there is, and whether it is with him (fray.gd)
func _audio(d: float, p: Vector3) -> void:
	_vol("music_fight", .30 * strife[0] * (1. - strife[1]), d * 1.4); _vol("music_keeper", .34 * strife[1], d * .8)
	_vol("music_else", .26 if beyond.size() and not beyond.has("deep") and not beyond.has("home") else 0., d)
	_vol("music_deep", .30 if beyond.has("deep") else 0., d)
	if beyond.size():
		for q in players: if q not in ["music_else", "music_deep", "music_fight", "music_keeper"]: _vol(q, {music_town = .11, fire = .07}.get(q, 0.) if beyond.has("home") else 0., d)
		return
	if OWN_TUNE.is_empty() and world.land and world.land.ways: for i in world.land.zones.size(): if world.land.ways.styles[i] != "down": OWN_TUNE.append(world.land.zones[i].name)
	var on_span := region == "The Forsworn Span"; var turn := sm(.44, .56, (-604. - p.x) / 3984.); var west := region in ["The Vilemarch", "The Everkiln"] or on_span # the bridge changes key as you cross it
	var vile := 1. if region == "The Vilemarch" else (turn if on_span else 0.); var kil := 1. if region == "The Everkiln" else 0.
	_vol("holy", .26 * (1. - turn) if on_span else 0., d); _vol("fel", .34 * vile * (1. - indoor * .3), d); _vol("fire", .36 * kil, d); _vol("music_fel", .24 * vile, d * .4); _vol("music_fire", .24 * kil if kil > 0. else (.17 if region in ["Emberfall", "Cinder Barrens"] else 0.), d * .4)
	var out := 1. - indoor * .75; var g := world.height(p.x, p.z); var nw := 0.
	for o in [Vector2(9, 0), Vector2(-9, 0), Vector2(0, 9), Vector2(0, -9), Vector2.ZERO]: if world.height(p.x + o.x, p.z + o.y) < 0: nw += .2
	_vol("wind", clampf(.05 + cur[6] * .10 + maxf(p.y - g - 10, 0) * .003 + maxf(p.y - 120, 0) * .0008, 0, .5) * out, d); _vol("rain", cur[2] * .5 * (1. - indoor * .6), d); _vol("water", nw * .3 if p.y < 14 else 0., d)
	_vol("falls", clampf(1.3 - p.distance_to(Vector3(-1180, 10, 520)) / 130., 0, .6), d); var wild := region in ["Hearthwood", "Larkspur", "Mirrormere"]
	_vol("forest", (.28 if wild else (.24 if region in BIRDS else 0.)) * (1. - night) * (1. - cur[2]) * out, d); _vol("jungle", (.34 if region == "The Verdance" else 0.) * out, d); _vol("night", (.12 if region != "Vantage City" and region != "The Frostspine" and not west else 0.) * night * (1. - cur[2]) * out, d); _vol("city", (.4 if region == "Vantage City" else 0.) * out, d)
	var land: Land = world.land; var style := ""; var near_town := 0.
	if land and land.away(p.x, p.z):
		var z := land.zone_at(p.x, p.z); style = land.ways.styles[z] if z >= 0 else ""; var t: Dictionary = land.town
		if not t.is_empty(): near_town = clampf(1.3 - (Vector2(t.x - land.org.x - p.x, t.q - land.org.y - p.z).length() - t.r * .4) / t.r, 0., 1.)
	for q in ["north", "sand", "lamp", "glow", "steppe"]: _vol("music_" + q, .21 * (1. - near_town) if style == q else 0., d * .4)
	_vol("music_town", .19 * near_town * (1. - .6 * night), d * .5)
	_vol("crowd", .42 * din * (1. - cur[2] * .5), d)
	_vol("music_city", .20 if region == "Vantage City" else 0., d * .4); _vol("music_castle", .20 if region in ["Hollowcrown Keep", "The Frostspine"] else 0., d * .4); _vol("music_wild", .18 if not (region in OWN_TUNE or west or region in ["Vantage City", "Hollowcrown Keep", "The Frostspine"]) else 0., d * .4)
