shader_type spatial;
// a small river in the open: clear at the edges, dark in the middle, drawn out along its run, white where it lands and where it goes over
render_mode cull_disabled,depth_draw_always;
global uniform sampler2D noise_tex:repeat_enable,filter_linear_mipmap;global uniform float night;
uniform sampler2D scr:hint_screen_texture,filter_linear_mipmap,repeat_disable;uniform sampler2D dep:hint_depth_texture,filter_nearest,repeat_disable;
uniform vec2 spring;uniform float lip;
varying vec3 wp;
float ld(vec2 uv,mat4 ip){vec4 v=ip*vec4(uv*2.-1.,textureLod(dep,uv,0.).r,1.);return -v.z/v.w;}
void vertex(){wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){vec2 p=wp.xz;float run=smoothstep(spring.y+14.,lip,p.y);float sp=mix(.10,1.5,run);vec2 st=vec2(1.,mix(1.,.38,run));
 float f0=fract(TIME*.25),f1=fract(TIME*.25+.5),m=1.-abs(f0*2.-1.);vec2 v=vec2(0.,-sp*4.);
 vec2 a=texture(noise_tex,(p+v*f0)*st*.11).ba-.5,b=texture(noise_tex,(p+v*f1)*st*.11+.37).ba-.5,c=texture(noise_tex,(p+v*f0)*st*.37).ba-.5,d=texture(noise_tex,(p+v*f1)*st*.37+.61).ba-.5;
 vec2 n=(mix(b,a,m)+.7*mix(d,c,m))*mix(.16,.42,run);float ds=length(p-spring);n+=(p-spring)/max(ds,.3)*sin(ds*3.1-TIME*5.)*.09*exp(-ds*.16);
 vec3 wn=normalize(vec3(n.x,1.,n.y));vec3 V=normalize(CAMERA_POSITION_WORLD-wp);float fr=mix(.03,1.,pow(1.-clamp(dot(V,wn),0.,1.),5.));
 float me=-VERTEX.z,bed=ld(SCREEN_UV,INV_PROJECTION_MATRIX);vec2 ru=clamp(SCREEN_UV+wn.xz*.10*clamp(bed-me,0.,2.)/(1.+me*.1),.002,.998);float rb=ld(ru,INV_PROJECTION_MATRIX);if(rb<me){ru=SCREEN_UV;rb=bed;}
 float th=max(rb-me,0.);vec3 tr=exp(-th*vec3(.62,.24,.26));vec3 bg=textureLod(scr,ru,0.).rgb*tr;
 vec2 ft=vec2(1.,mix(.9,.30,run));float w=mix(texture(noise_tex,(p+v*f1)*ft*.071+.8).r*.6+texture(noise_tex,(p+v*f1)*ft*.19+.3).g*.4,texture(noise_tex,(p+v*f0)*ft*.071+.2).r*.6+texture(noise_tex,(p+v*f0)*ft*.19+.55).g*.4,m);
 float foam=smoothstep(.60,.86,w+.30*smoothstep(.72,1.,run)+.55*exp(-ds*.50)+.10*exp(-max(bed-me,0.)*6.))*.8;
 ALBEDO=mix(vec3(.010,.045,.040)*(1.-tr.g),vec3(.74,.80,.80),foam*.85);EMISSION=bg*(1.-fr)*(1.-foam*.85);ROUGHNESS=mix(.07,.6,foam);SPECULAR=.5;NORMAL=normalize((VIEW_MATRIX*vec4(wn,0.)).xyz);ALPHA=smoothstep(0.,.10,bed-me);}
