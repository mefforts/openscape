shader_type spatial;
render_mode cull_back,diffuse_burley;
#include "res://shaders/common.gdshaderinc"
uniform float snow_ok=1.;uniform float gi_fill=0.;
varying flat float layer; varying vec3 wp; varying vec3 wn; varying flat float var;
const float METAL[32]={0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,.0,.92,.12,0.,.95,0.,0.,0.,0.,.15,.6,0.};
void vertex(){layer=floor(UV2.x+.5);wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;wn=normalize(mat3(MODEL_MATRIX)*NORMAL);var=h12(floor(MODEL_MATRIX[3].xz*3.7))*.22+.89;/*END*/}
void fragment(){
 vec4 a=texture(atlas_alb,vec3(UV,layer));if(layer==10.)a.rgb=mix(a.rgb,textureLod(atlas_alb,vec3(UV,10.),6.).rgb*1.04,.42);vec4 n=texture(atlas_nra,vec3(UV,layer));
 // macro variation breaks tiling at distance
 float mv=texture(noise_tex,(wp.xz+wp.y*.7)*.017).r;vec3 alb=a.rgb*COLOR.rgb*var*(.80+.4*mv);
 float ao=COLOR.a;float inside=step(UV2.y,-.5);float ex=(1.-inside)*snow_ok*smoothstep(.12,.45,ao);
 vec2 nx=n.xy*2.-1.;float rough=n.b;float metal=METAL[int(layer)];weather(wp,wn,ex,a.a,alb,rough,metal,nx,TIME);
 vec3 dp1=dFdx(VERTEX),dp2=dFdy(VERTEX);vec2 d1=dFdx(UV),d2=dFdy(UV);vec3 p2=cross(dp2,NORMAL),p1=cross(NORMAL,dp1);vec3 T=p2*d1.x+p1*d2.x,Bt=p2*d1.y+p1*d2.y;float im=inversesqrt(max(max(dot(T,T),dot(Bt,Bt)),1e-12));
 bool ice=layer==30.&&COLOR.b>.985; // tinted full blue: glacier ice
 float rim=0.;if(ice){vec3 V=normalize(CAMERA_POSITION_WORLD-wp);rim=pow(1.-abs(dot(wn,V)),2.);float cr=texture(noise_tex,wp.xz*.21+wp.y*vec2(.13,.17)).r;alb=mix(vec3(.05,.20,.34),vec3(.42,.70,.86),clamp(rim*.8+smoothstep(.45,.62,cr)*.35+COLOR.r*.25,0.,1.));rough=.12+.25*cr;metal=0.;nx+=(cr-.5)*.5;}
 NORMAL=normalize(NORMAL*max(sqrt(1.-min(dot(nx,nx),.96)),.2)+(T*nx.x-Bt*nx.y)*im);
 // grime gathers in occluded corners
 alb*=mix(vec3(.62,.58,.56),vec3(1.),smoothstep(.15,.75,ao));
 ALBEDO=alb;ROUGHNESS=rough;METALLIC=metal;SPECULAR=.45;AO=ao*n.a;AO_LIGHT_AFFECT=.35;
 float em=max(UV2.y,0.)*(ice?.45+rim:1.);EMISSION=COLOR.rgb*em*(1.35+1.25*night)*(.75+.25*a.a)+alb*cityglow(wp,wn)*ao*(1.-inside)+alb*ao*inside*gi_fill*vec3(1.,.90,.78)*(.8+.35*wn.y);
}
