shader_type spatial;
// snow torn off the high crests: sheets of it, born thin at the edge, drawn out along the wind, sinking and tearing as they go. Each instance sits on a crest; eight share one
render_mode unshaded,cull_disabled,blend_mix,depth_draw_never,shadows_disabled;
global uniform sampler2D noise_tex:repeat_enable,filter_linear_mipmap;global uniform float night;global uniform vec4 far_sun_;
uniform sampler2D depth_tex:hint_depth_texture,filter_nearest;
uniform float clock=0.;uniform float gale=1.;
varying float al;varying vec2 sd;varying float u_;varying float len_;varying float vd;varying float warm;
float h(float n){return fract(sin(n)*43758.5453);}
void vertex(){float id=float(INSTANCE_ID);float r0=h(id*1.71+.3),r1=h(id*2.93+1.7),r2=h(id*4.37+2.1);float cr=floor(id/8.);float L=mix(9.,15.,r0);float k=clock/L+r1;float u=fract(k);float n=floor(k);float r3=h(id*.77+n*1.9);
 float gust=smoothstep(.15,.75,.5+.5*sin(clock*.21+cr*1.7)*sin(clock*.083+cr*.6+1.));u_=u;sd=vec2(r2*9.+n*.37,r3*7.);
 vec3 o=MODEL_MATRIX[3].xyz;vec3 w=normalize(vec3(-.949,0.,.316));float run=mix(150.,290.,r2)*(.75+.5*gust);float g=mix(5.,44.,pow(u,.8))*(.8+.5*r0);
 vec3 c=o+w*(run*pow(u,.85)-6.)+vec3(w.z,0.,-w.x)*(r3-.5)*mix(26.,60.,u)+vec3(0.,g*.34+9.*sin(u*2.6)-26.*u*u,0.);
 vec3 v=(VIEW_MATRIX*vec4(c,1.)).xyz;vec3 d3=(VIEW_MATRIX*vec4(w,0.)).xyz;vec2 dl=length(d3.xy)>.02?normalize(d3.xy):vec2(1.,0.);float st=mix(1.,2.9,length(d3.xy));len_=st;
 vec2 q=dl*VERTEX.x*g*st+vec2(-dl.y,dl.x)*VERTEX.y*g;v.xy+=q;vd=-v.z;float D=length(v);
 al=smoothstep(0.,.10,u)*(1.-smoothstep(.40,1.,u))*mix(.20,.80,gust)*(1.-.45*u)*gale*smoothstep(g*.8,g*3.,D)*smoothstep(4200.,3000.,D);
 vec3 dir=normalize((INV_VIEW_MATRIX*vec4(v,0.)).xyz);warm=pow(max(dot(dir,normalize(far_sun_.xyz)),0.),6.);
 POSITION=PROJECTION_MATRIX*vec4(v,1.);if(al<.004)POSITION=vec4(0.,0.,-2.,1.);}
void fragment(){vec2 q=UV*2.-1.;float r=length(q);if(r>1.)discard;
 float n=texture(noise_tex,vec2(q.x*.16*len_*.5-u_*.30,q.y*.34)+sd).r*.6+texture(noise_tex,vec2(q.x*.42*len_*.5-u_*.7,q.y*1.05)+sd*1.7).r*.4;
 float a=smoothstep(.20,.85,(1.-r)*1.15+(n-.5)*1.7);float z=textureLod(depth_tex,SCREEN_UV,0.).r;vec4 p=INV_PROJECTION_MATRIX*vec4(SCREEN_UV*2.-1.,z,1.);float gap=-p.z/p.w-vd;a*=clamp(gap/16.,0.,1.);
 vec3 c=vec3(1.06,1.08,1.12)*mix(1.,.09,night);c+=vec3(1.,.86,.62)*warm*.55*(1.-night);ALBEDO=c;ALPHA=a*al;}
