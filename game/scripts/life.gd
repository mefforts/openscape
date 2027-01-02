class_name Life extends Node3D
## Small living things and ground splashes. Positions are computed on the GPU from an instance id, so there is no per-frame script cost.
var env: Env
var flies: MultiMeshInstance3D
var splash: MultiMeshInstance3D
var fish: MultiMeshInstance3D
var steam: MultiMeshInstance3D
var meteor: MultiMeshInstance3D
var flocks: Array = []
const HEAD := """shader_type spatial;
render_mode %s;
global uniform vec3 wind;global uniform vec4 gale;global uniform sampler2D height_tex:filter_linear,repeat_disable;global uniform float night;
uniform float amount=0.;varying float f;varying vec3 tint;
float h(float n){return fract(sin(n)*43758.5453);}
float gh(vec2 p){return textureLod(height_tex,vec2((p.x+8192.)/10240.,p.y/4096.+.5),0.).r;}
"""
func _mm(code: String, mesh: Mesh, n: int) -> MultiMeshInstance3D:
	var sh := Shader.new(); sh.code = code; var m := ShaderMaterial.new(); m.shader = sh; mesh.surface_set_material(0, m) if mesh is ArrayMesh else mesh.set("material", m)
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = mesh; mm.instance_count = n
	for i in n: mm.set_instance_transform(i, Transform3D())
	var g := MultiMeshInstance3D.new(); g.multimesh = mm; g.custom_aabb = AABB(Vector3(-9999, -9999, -9999), Vector3(19998, 19998, 19998)); g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; g.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; g.set_meta("m", m); g.visible = false; add_child(g); return g

func _ready() -> void:
	var q := QuadMesh.new(); q.size = Vector2(.30, .30)
	flies = _mm(HEAD % "unshaded,blend_add,cull_disabled,depth_draw_never,shadows_disabled,fog_disabled" + """void vertex(){float id=float(INSTANCE_ID);vec3 r=vec3(h(id*1.31),h(id*2.17+3.),h(id*3.71+7.));vec2 B=vec2(56.);vec2 p=r.xz*B+vec2(sin(TIME*.31+id),cos(TIME*.27+id*1.7))*2.2+gale.xy*.05;vec3 c=CAMERA_POSITION_WORLD;p=mod(p-c.xz,B)-B*.5+c.xz;float g=gh(p);
 vec3 w=vec3(p.x,g+.35+r.y*2.6+sin(TIME*.9+id*2.3)*.35,p.y);float bl=smoothstep(.1,1.,sin(TIME*(1.1+r.x)+id*5.1));f=bl*step(h(id*5.3),amount)*smoothstep(28.,18.,length(p-c.xz))*step(.8,g);tint=mix(vec3(1.,.85,.25),vec3(.45,1.,.45),step(.6,r.z));
 mat4 iv=INV_VIEW_MATRIX;w+=(iv[0].xyz*VERTEX.x+iv[1].xyz*VERTEX.y)*(.5+f);if(f<.01)w=vec3(0.,-9999.,0.);VERTEX=(inverse(MODEL_MATRIX)*vec4(w,1.)).xyz;}
void fragment(){float d=length(UV-.5)*2.;ALBEDO=tint*(smoothstep(.28,.05,d)*7.+pow(max(1.-d,0.),3.)*1.1)*f;}""", q, 620)
	var s := QuadMesh.new(); s.size = Vector2(.055, .045)
	splash = _mm(HEAD % "unshaded,cull_disabled,depth_draw_never,shadows_disabled,fog_disabled" + """void vertex(){float id=float(INSTANCE_ID);float t=TIME*2.6+h(id*9.1);float k=floor(t);float u=fract(t);vec2 B=vec2(30.);vec3 c=CAMERA_POSITION_WORLD;vec2 p=vec2(h(id*1.31+k*.37),h(id*3.7+k*.71))*B;p=mod(p-c.xz,B)-B*.5+c.xz;float g=max(gh(p),0.);f=(1.-u)*step(h(id*5.3),amount)*smoothstep(15.,9.,length(p-c.xz));
 vec3 rt=normalize(cross(vec3(0.,1.,0.),c-vec3(p.x,g,p.y)));vec3 w=vec3(p.x,g+.01,p.y)+rt*VERTEX.x*(.5+u*1.6)+vec3(0.,1.,0.)*(VERTEX.y+.0225)*(sin(u*3.14)*1.5+.2);if(f<.01)w=vec3(0.,-9999.,0.);VERTEX=(inverse(MODEL_MATRIX)*vec4(w,1.)).xyz;}
void fragment(){vec2 q=(UV-vec2(.5,1.))*vec2(2.,1.);float r=length(q);float a=smoothstep(.16,.05,abs(r-.72))*step(.35,abs(sin(atan(q.x,-q.y)*5.)))+smoothstep(.12,.0,abs(q.x))*step(q.y,-.2)*.4;ALBEDO=vec3(.80,.88,.96)*mix(1.,.35,night);ALPHA=clamp(a,0.,1.)*f*.34;}""", s, 1800)
	var vents: Array[Vector3] = []; var w: World = env.world
	for g in w.groups: if w.assets[int(g[0])].name == "vent": for k in int(g[2]): vents.append(w.xform(int(g[1]) + k).origin)
	var sq := QuadMesh.new(); sq.size = Vector2(1, 1); steam = _mm(HEAD % "unshaded,cull_disabled,depth_draw_never,shadows_disabled" + """void vertex(){float id=float(INSTANCE_ID);vec3 o=MODEL_MATRIX[3].xyz;float d=distance(o,CAMERA_POSITION_WORLD);float u=fract(TIME*.16+h(id*3.7));vec3 w=o+vec3(0.,1.1,0.)+vec3(sin(id*2.4+u*3.)*.35*u,u*5.2,cos(id*1.7+u*2.)*.35*u)+wind*u*u*2.6;float s=(.35+u*2.1);f=smoothstep(0.,.12,u)*pow(1.-u,1.6)*smoothstep(100.,70.,d)*smoothstep(1.2,3.5,d);float a=id*1.3+TIME*.12;vec2 q=mat2(vec2(cos(a),sin(a)),vec2(-sin(a),cos(a)))*VERTEX.xy*s;
 mat4 iv=INV_VIEW_MATRIX;w+=iv[0].xyz*q.x+iv[1].xyz*q.y;if(f<.004)w=vec3(0.,-9999.,0.);tint=mix(vec3(.80,.84,.90),mix(vec3(.62,.34,.66),vec3(.34,.56,.74),h(floor(id/9.))),night);VERTEX=(inverse(MODEL_MATRIX)*vec4(w,1.)).xyz;}
void fragment(){vec2 q=UV-.5;float r=length(q)*2.;float an=atan(q.y,q.x);float e=r*(1.+.13*sin(an*3.+f*9.)+.08*sin(an*7.));ALBEDO=tint*mix(1.05,1.0,night);ALPHA=smoothstep(1.,.15,e)*min(f*1.5,.62);}""", sq, vents.size() * 9)
	for i in vents.size() * 9: steam.multimesh.set_instance_transform(i, Transform3D(Basis(), vents[i / 9]))
	fish = _mm(HEAD % "cull_disabled" + """varying vec3 fp;varying float fin;varying vec3 base;void vertex(){fp=VERTEX;fin=UV.x;float id=float(INSTANCE_ID);float sc=floor(id/22.);vec3 s=vec3(h(sc*1.7),h(sc*3.1+2.),h(sc*5.3+4.));vec3 r=vec3(h(id*1.31),h(id*2.17+3.),h(id*3.71+7.))-.5;vec2 B=vec2(76.);vec3 c=CAMERA_POSITION_WORLD;float t=TIME*(.10+.08*s.x)+s.y*40.;
 vec2 o=vec2(sin(t)+.5*sin(t*2.3+s.x*9.),cos(t*.9)+.5*sin(t*1.7))*9.;vec2 v2=vec2(cos(t)+1.15*cos(t*2.3+s.x*9.),-.9*sin(t*.9)+.85*cos(t*1.7));vec3 fw=normalize(vec3(v2.x,.15*sin(TIME*.6+id),v2.y));vec2 cc=mod(s.xz*B+o-c.xz,B)-B*.5+c.xz;vec3 rt=normalize(cross(vec3(0.,1.,0.),fw));vec3 up=cross(fw,rt);
 vec3 p=vec3(cc.x,0.,cc.y)+rt*r.x*(2.2+2.*s.y)+fw*r.z*5.;float g=gh(p.xz);p.y=mix(g+.7,-1.,.05+.45*s.x+.22*r.y)+sin(TIME*.8+id)*.15;vec3 aw=p-c;float al=max(length(aw),.01);p=c+aw/al*sqrt(al*al+7.);/* they part around whoever is looking */float sz=(.6+1.3*s.y*s.y)*(.8+.4*h(id*9.));f=step(g,-2.4)*smoothstep(44.,36.,distance(p.xz,c.xz));
 vec3 v=VERTEX*sz;v.x+=sin(TIME*(9.+4.*s.z)+id*2.-VERTEX.z*5.)*.10*sz*(.5-VERTEX.z);vec3 w=p+rt*v.x+up*v.y+fw*v.z;if(f<.01)w=vec3(0.,-9999.,0.);float k=s.z*5.;vec3 a=k<1.?vec3(.95,.62,.10):k<2.?vec3(.20,.55,.95):k<3.?vec3(.85,.90,.95):k<4.?vec3(.95,.30,.25):vec3(.35,.85,.75);
 base=a;tint=vec3(step(.5,s.x),0.,0.);VERTEX=(inverse(MODEL_MATRIX)*vec4(w,1.)).xyz;NORMAL=normalize(mat3(inverse(MODEL_MATRIX))*(rt*NORMAL.x+up*NORMAL.y+fw*NORMAL.z));}
void fragment(){vec3 c=mix(base*.55,base,smoothstep(.16,.02,fp.y));c=mix(c,vec3(.80,.82,.80),smoothstep(.0,-.11,fp.y)*.75);c=mix(c,base*.16,tint.x*smoothstep(.35,.6,sin(fp.z*24.+sin(fp.y*18.)*.5)));
 float near=smoothstep(14.,3.,-VERTEX.z);vec2 g=vec2(fp.z*30.,fp.y*34.);g.x+=.5*mod(floor(g.y),2.);vec2 q=fract(g)-.5;c*=1.-.28*near*(1.-fin)*smoothstep(.30,.52,length(q+vec2(.12,0.)))*smoothstep(.36,.26,fp.z);
 c*=1.-.45*(1.-fin)*smoothstep(.016,.0,abs(fp.z-.29+fp.y*fp.y*4.));float e=length(vec2(fp.z-.385,fp.y-.025));c=mix(c,vec3(.75,.66,.35),(1.-fin)*smoothstep(.030,.026,e));c=mix(c,vec3(.01),(1.-fin)*smoothstep(.019,.015,e));
 if(fin>.5)c=base*(.35+.35*smoothstep(.2,.8,sin(atan(fp.y,-fp.z-.2)*60.)*.5+.5));ALBEDO=c*.8;ROUGHNESS=mix(.32,.6,fin);SPECULAR=.45;if(!FRONT_FACING)NORMAL=-NORMAL;}""", _fish(), 660)
	# burning stones out of the hole in the sky: green over the Vilemarch, orange over the Everkiln
	var mq := QuadMesh.new(); mq.size = Vector2(1, 1); meteor = _mm(HEAD % "unshaded,blend_add,cull_disabled,depth_draw_never,shadows_disabled,fog_disabled" + """varying float kind;void vertex(){float id=float(INSTANCE_ID);float per=7.+9.*h(id*1.3);float ck=TIME/per+h(id*7.1);float k=floor(ck);float u=fract(ck)*per/3.4;float who=floor(id/2.);kind=mod(id,2.);
 per=7.+9.*h(who*2.6+.7);ck=TIME/per+h(who*7.1);k=floor(ck);u=fract(ck)*per/3.4;vec2 g2=vec2(h(who*3.3+k*.71),h(who*5.9+k*.37));vec3 to=vec3(mix(-7698.,-4548.,g2.x),0.,mix(-1500.,1500.,g2.y));to.y=max(gh(to.xz),0.);vec3 dir=normalize(vec3(.45*(h(who+k)-.5),-1.,.30+.3*h(who*2.+k)));
 vec3 c=CAMERA_POSITION_WORLD;vec3 w;float land=step(1.,gh(to.xz));if(kind<.5){float tt=min(u,1.);vec3 hd=to-dir*(1.-tt)*900.;vec3 sd=normalize(cross(dir,c-hd));float len=150.*min(1.,(1.-tt)*8.+.02);w=hd-dir*(.5-VERTEX.y)*len+dir*8.+sd*VERTEX.x*16.;f=step(u,1.)*smoothstep(0.,.15,u)*land*smoothstep(3400.,2200.,distance(c,hd));}
 else{float v=(u-1.)/.42;float s=mix(20.,95.,sqrt(clamp(v,0.,1.)));w=to+vec3(0.,6.,0.)+(INV_VIEW_MATRIX[0].xyz*VERTEX.x+INV_VIEW_MATRIX[1].xyz*VERTEX.y)*s;f=step(0.,v)*step(v,1.)*(1.-v)*(1.-v)*land*smoothstep(3400.,2200.,distance(c,to));}
 tint=to.x+6144.+.22*to.z<-300.?vec3(1.,.42,.10):vec3(.36,1.,.16);if(f<.004)w=vec3(0.,-9999.,0.);VERTEX=(inverse(MODEL_MATRIX)*vec4(w,1.)).xyz;}
void fragment(){float a;if(kind<.5){float y=1.-UV.y;float x=abs(UV.x-.5)*2.;float wd=mix(.75,.05,y);a=smoothstep(wd,0.,x)*pow(1.-y,2.2)*smoothstep(0.,.05,1.-UV.y+.02)+exp(-(x*x*9.+pow((y-.06)*16.,2.)))*2.4;}else{float d=length(UV-.5)*2.;a=pow(max(1.-d,0.),2.)*2.;}ALBEDO=mix(tint,vec3(1.),clamp(a-.9,0.,.45)*step(kind,.5))*min(a,1.5)*f*mix(1.7,1.6,step(.5,kind));}""", mq, 36)
	for d in [["gull", Color(.93, .95, .97), 26, Vector3(-60, 62, 1420), 210., 1.25], ["gull", Color(.93, .95, .97), 22, Vector3(1330, 52, 1010), 170., 1.25], ["crow", Color(.05, .05, .07), 34, Vector3(-480, 214, -800), 95., 1.0], ["dove", Color(.95, .93, .90), 24, Vector3(-190, 44, 40), 130., .8], ["parrot", Color(.90, .16, .10), 26, Vector3(-1150, 52, 560), 110., 1.1], ["drone", Color(.2, 1.2, 1.6), 20, Vector3(1180, 96, 330), 260., .9], ["imp", Color(.07, .04, .05), 34, Vector3(-5844, 176, 150), 150., 2.3], ["imp", Color(.10, .05, .04), 18, Vector3(-5384, 96, 960), 95., 2.0], ["imp", Color(.07, .05, .06), 16, Vector3(-4668, 128, -800), 90., 2.0], ["cinder", Color(1., .42, .06), 30, Vector3(-7004, 74, 690), 130., 1.1], ["cinder", Color(1., .50, .10), 24, Vector3(-6704, 46, 1090), 120., .9]]:
		var g := _mm(HEAD % "cull_disabled" + """uniform vec3 ctr;uniform float rad;uniform vec3 col;uniform float size;
void vertex(){float id=float(INSTANCE_ID);float sp=.055*(120./rad)*(.9+.2*h(id));float a=TIME*sp*1.6+h(id*2.1)*.9+floor(h(id*7.7)*3.)*2.1;float R=rad*(.72+.4*h(id*4.3)+.12*sin(TIME*.13+id));vec3 p=ctr+vec3(cos(a)*R,(h(id*6.1)-.5)*22.+sin(TIME*.21+id*1.9)*6.,sin(a)*R);vec3 fw=vec3(-sin(a),.12*cos(TIME*.21+id*1.9),cos(a));fw=normalize(fw);vec3 rt=normalize(cross(vec3(0.,1.,0.),fw));vec3 up=cross(fw,rt);
 float gl=smoothstep(-.2,.6,sin(TIME*.7+id*3.));float fl=sin(TIME*(9.+3.*h(id))+id)*mix(.75,.10,gl)+.12;vec3 v=VERTEX*size;float x=abs(v.x);float th=fl*smoothstep(0.,.3,x);v.y+=x*th;v.x*=1.-.25*abs(th);vec3 w=p+rt*v.x+up*v.y+fw*v.z;tint=col*(.8+.4*h(id*8.))*mix(1.,.45,smoothstep(.45,.9,x)*step(.5,col.r));VERTEX=(inverse(MODEL_MATRIX)*vec4(w,1.)).xyz;NORMAL=normalize(mat3(inverse(MODEL_MATRIX))*(up-rt*sign(VERTEX.x)*th));}
void fragment(){ALBEDO=tint;ROUGHNESS=.8;BACKLIGHT=tint*.4;}""", _bird(), d[2]); var m: ShaderMaterial = g.get_meta("m"); m.set_shader_parameter("ctr", d[3]); m.set_shader_parameter("rad", d[4]); m.set_shader_parameter("col", Vector3(d[1].r, d[1].g, d[1].b)); m.set_shader_parameter("size", d[5]); flocks.append([g, d[3], d[0]])

func _fish() -> ArrayMesh: # nose towards +z, a metre long; uv.x = 1 on fins
	var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); var R := [[.50, .008, .012], [.455, .045, .060], [.36, .078, .110], [.22, .100, .160], [.05, .095, .172], [-.12, .066, .130], [-.27, .034, .075], [-.37, .016, .046]]
	for i in 7:
		for j in 10:
			var q := []
			for e in [[i, j], [i, j + 1], [i + 1, j + 1], [i + 1, j]]:
				var a: float = e[1] * TAU / 10.; var k: int = e[0]; var sl: float = (R[mini(k + 1, 7)][2] - R[maxi(k - 1, 0)][2]) / (R[maxi(k - 1, 0)][0] - R[mini(k + 1, 7)][0]); q.append([Vector3(sin(a) * R[k][1], cos(a) * R[k][2], R[k][0]), Vector3(sin(a) * R[k][2], cos(a) * R[k][1], sl * R[k][1]).normalized()])
			for k in [0, 1, 2, 0, 2, 3]: s.set_uv(Vector2.ZERO); s.set_normal(q[k][1]); s.add_vertex(q[k][0])
	var strip := func(A: Array, B: Array, n: Vector3): for i in A.size() - 1: for v in [A[i], B[i], B[i + 1], A[i], B[i + 1], A[i + 1]]: s.set_uv(Vector2(1, 0)); s.set_normal(n); s.add_vertex(v)
	for q in [1., -1.]:
		strip.call([Vector3(0, 0, -.34), Vector3(0, .035 * q, -.40), Vector3(0, .09 * q, -.47), Vector3(0, .20 * q, -.60)], [Vector3(0, .0, -.44), Vector3(0, .0, -.47), Vector3(0, .04 * q, -.51), Vector3(0, .20 * q, -.60)], Vector3.RIGHT)
		strip.call([Vector3(.092 * q, -.03, .16), Vector3(.13 * q, -.06, .10), Vector3(.17 * q, -.10, .01)], [Vector3(.088 * q, -.08, .13), Vector3(.12 * q, -.12, .05), Vector3(.17 * q, -.12, -.02)], Vector3(q * .5, .8, 0).normalized())
	strip.call([Vector3(0, .160, .20), Vector3(0, .165, .05), Vector3(0, .125, -.12), Vector3(0, .08, -.24)], [Vector3(0, .165, .19), Vector3(0, .245, .06), Vector3(0, .185, -.12), Vector3(0, .12, -.27)], Vector3.RIGHT)
	strip.call([Vector3(0, -.13, -.10), Vector3(0, -.09, -.20), Vector3(0, -.06, -.28)], [Vector3(0, -.14, -.11), Vector3(0, -.17, -.22), Vector3(0, -.08, -.30)], Vector3.RIGHT)
	return s.commit()

func _bird() -> ArrayMesh:
	var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); var tri := func(a: Vector3, b: Vector3, c: Vector3): for v in [a, b, c]: s.set_normal(Vector3.UP); s.add_vertex(v)
	for k in [-1., 1.]:
		var W := [Vector3(0, 0, .16), Vector3(0, 0, -.12), Vector3(.34 * k, 0, .20), Vector3(.34 * k, 0, -.06), Vector3(.62 * k, 0, .08), Vector3(.60 * k, 0, -.10), Vector3(.86 * k, 0, -.16)]
		for t in [[0, 1, 2], [2, 1, 3], [2, 3, 4], [4, 3, 5], [4, 5, 6]]: tri.call(W[t[0]], W[t[1]], W[t[2]])
		tri.call(Vector3(0, .06, .05), Vector3(0, 0, .40), Vector3(.07 * k, 0, .04)); tri.call(Vector3(0, .06, .05), Vector3(.07 * k, 0, .04), Vector3(0, .01, -.28)); tri.call(Vector3(0, -.05, .05), Vector3(0, 0, .40), Vector3(.07 * k, 0, .04)); tri.call(Vector3(0, -.05, .05), Vector3(.07 * k, 0, .04), Vector3(0, .01, -.28))
		tri.call(Vector3(0, .01, -.24), Vector3(.11 * k, 0, -.46), Vector3(0, 0, -.42))
	return s.commit()

func update(p: Vector3) -> void:
	var wild: bool = env.region in ["Hearthwood", "The Verdance", "Mirrormere", "Larkspur", "Hollowcrown Keep"]; var a: float = (env.night * (1. - env.cur[2]) * (1. if wild else 0.) * (1. - env.snow)) * (1. if env.region == "The Verdance" else .6)
	flies.visible = a > .02; if flies.visible: (flies.get_meta("m") as ShaderMaterial).set_shader_parameter("amount", a)
	var r: float = env.cur[2] * (1. - env.indoor); splash.visible = r > .05; if splash.visible: (splash.get_meta("m") as ShaderMaterial).set_shader_parameter("amount", r)
	steam.visible = p.distance_squared_to(Vector3(1180, 0, 330)) < 700. * 700.
	fish.visible = p.y < 30. and env.world.height(p.x, p.z) < 3.
	for f in flocks: f[0].visible = p.distance_squared_to(f[1]) < 900. * 900. and (env.cur[1] < .5 and env.night < .7 or f[2] in ["drone", "imp", "cinder"])
	meteor.visible = p.x < -1500.
