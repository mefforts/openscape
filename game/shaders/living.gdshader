shader_type spatial;
// What breathes and has bones (scripts/rig.gd): the hero, horses, griffins, drakes. The same picture as surface.gdshader, without all that only stone and timber go through
render_mode cull_back,diffuse_burley;
#include "res://shaders/common.gdshaderinc"
#include "res://shaders/cel.gdshaderinc"
varying flat float layer;varying vec3 wp;varying vec3 wn;varying flat float edge;
const float METAL[72]={0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,.0,.92,.12,0.,.95,0.,0.,0.,0.,.15,.6,0.,0.,0.,0.,0.,0.,0.,.35,0.,0.,0.,0.,0.,0.,.70,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.};
void vertex(){layer=floor(UV2.x+.5);edge=step(.12,UV2.x-layer);wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;wn=normalize(mat3(MODEL_MATRIX)*NORMAL);}
void fragment(){
 vec4 a=texture(atlas_alb,vec3(UV,layer));vec4 n=texture(atlas_nra,vec3(UV,layer));float metal=METAL[int(layer)];a.rgb=mix(a.rgb,textureLod(atlas_alb,vec3(UV,layer),7.).rgb,.55*cel*(1.-metal));
 vec3 alb=a.rgb*COLOR.rgb;{float mx=max(alb.r,max(alb.g,alb.b));if(mx>.40)alb*=(.40+.18*(1.-exp(-(mx-.40)/.18)))/mx;}
 float ao=COLOR.a;vec2 nx=(n.xy*2.-1.)*mix(1.,.5,cel);float rough=n.b;weather(vec3(wp.x,-900.,wp.z),wn,smoothstep(.12,.45,ao),a.a,alb,rough,metal,nx,TIME);
 if(edge>.5){float en=texture(noise_tex,UV*.83).r;float ew=smoothstep(.30,.62,en)*smoothstep(.25,.6,ao);alb=mix(alb,alb*(1.5-.3*metal)+vec3(.02)*(1.-metal),ew*.6);rough=mix(rough,rough*mix(.92,.55,metal),ew);}
 vec2 d1=dFdx(UV),d2=dFdy(UV);vec3 dp1=dFdx(VERTEX),dp2=dFdy(VERTEX);vec3 p2=cross(dp2,NORMAL),p1=cross(NORMAL,dp1);vec3 T=p2*d1.x+p1*d2.x,Bt=p2*d1.y+p1*d2.y;float im=inversesqrt(max(max(dot(T,T),dot(Bt,Bt)),1e-12));NORMAL=normalize(NORMAL+(T*nx.x-Bt*nx.y)*im);
 alb*=mix(vec3(.62,.58,.56),vec3(1.),smoothstep(.15,.75,ao));ALBEDO=alb;ROUGHNESS=rough;METALLIC=metal;SPECULAR=.45;AO=ao*n.a;AO_LIGHT_AFFECT=.35;
 EMISSION=COLOR.rgb*max(UV2.y,0.)*(.72+1.88*night)*(.75+.25*a.a)+alb*cityglow(wp,wn)*ao;
}
