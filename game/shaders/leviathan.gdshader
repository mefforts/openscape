shader_type spatial;
// The great swimmers (tools/leviathan.py): a hundred units from nose (-z) to tail. One slow wave runs down the body, the wings beat behind it, and the whole back curves into a turn.
render_mode cull_back,diffuse_burley;
#include "res://shaders/common.gdshaderinc"
uniform float clock=0.;uniform float beat=.55;uniform float turn=0.;uniform float wet=0.;uniform float seed=0.;
varying flat float layer;varying vec3 lp;varying vec3 wn;varying vec3 wp;
vec3 swim(vec3 p){float t=clock*beat+seed;float z=p.z;float a=mix(.5,8.5,pow(clamp((z+50.)/100.,0.,1.),2.2));vec3 q=p;q.y+=a*sin(t-z*.045)-.5*sin(t+2.2);
 float x=abs(p.x);float w=max(x-9.5,0.)*step(z,12.)+max(x-5.5,0.)*step(12.,z)*step(z,40.)*.8;float f=sin(t*.5-w*.045+.6);q.y+=w*(.42*f+.05)+w*w*.0035*sin(t*.5-w*.05-.5);q.x-=sign(p.x)*w*w*.0034*f*f;q.z+=w*.10*cos(t*.5-w*.04);
 float k=max(x-2.,0.)*step(42.,z);q.y+=k*.22*sin(t-2.9);
 q.x+=turn*z*z*.5;return q;}
void vertex(){layer=floor(UV2.x+.5);lp=VERTEX;vec3 n=NORMAL;vec3 a=normalize(abs(n.y)<.8?cross(n,vec3(0.,1.,0.)):cross(n,vec3(1.,0.,0.)));vec3 b=cross(n,a);vec3 q=swim(VERTEX);vec3 u=swim(VERTEX+a*.2)-q,v=swim(VERTEX+b*.2)-q;vec3 m=normalize(cross(u,v));NORMAL=dot(m,n)<0.?-m:m;VERTEX=q;wn=normalize(mat3(MODEL_MATRIX)*NORMAL);wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){vec4 a=texture(atlas_alb,vec3(UV,layer));vec4 n=texture(atlas_nra,vec3(UV,layer));a.rgb=mix(a.rgb,textureLod(atlas_alb,vec3(UV,layer),7.).rgb,.45);
 vec3 alb=a.rgb*COLOR.rgb*1.25*(.84+.32*texture(noise_tex,lp.zx*.021+lp.y*.013).r);float ao=COLOR.a;vec2 nx=(n.xy*2.-1.)*.7;
 vec3 dp1=dFdx(VERTEX),dp2=dFdy(VERTEX);vec2 d1=dFdx(UV),d2=dFdy(UV);vec3 p2=cross(dp2,NORMAL),p1=cross(NORMAL,dp1);vec3 T=p2*d1.x+p1*d2.x,Bt=p2*d1.y+p1*d2.y;float im=inversesqrt(max(max(dot(T,T),dot(Bt,Bt)),1e-12));NORMAL=normalize(NORMAL+(T*nx.x-Bt*nx.y)*im);
 float pulse=.55+.65*pow(.5+.5*sin(clock*.7-lp.z*.16+seed),3.);
 ALBEDO=alb;ROUGHNESS=mix(n.b*.85,.16,wet);SPECULAR=mix(.45,.6,wet);AO=ao*n.a;AO_LIGHT_AFFECT=.35;RIM=.35;RIM_TINT=.5;
 float thin=smoothstep(12.,40.,abs(lp.x));BACKLIGHT=vec3(.10,.22,.24)*(.4+thin);
 EMISSION=COLOR.rgb*max(UV2.y,0.)*(1.1+1.5*night)*pulse+alb*cityglow(wp,wn)*ao;}
