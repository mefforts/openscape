shader_type spatial;
render_mode cull_disabled,diffuse_burley;
// The leaves of the woods in the distance, hundreds of metres off and more: leaf.gdshader without what nobody can see from there (the wind, sprays fading as they turn edge on, clumps of snow). Tens of thousands of trees are drawn with it
#include "res://shaders/common.gdshaderinc"
#include "res://shaders/far.gdshaderinc"
global uniform sampler2D cards_tex : source_color,filter_linear_mipmap,repeat_disable;
varying flat vec3 tone;varying flat float fsh;varying flat vec3 glow_;varying flat float sn;varying flat float dim_; // where no shadow map reaches, a crown keeps its own inside dark
void vertex(){vec3 eye=MAIN_CAM_INV_VIEW_MATRIX[3].xyz,at=MODEL_MATRIX[3].xyz;float lf=lod_fade(INSTANCE_CUSTOM,at,eye);if(lod_out(INSTANCE_CUSTOM,at,eye)||lod_card(lf,UV2.x))VERTEX=vec3(0.);
 else{dim_=far_mix(distance(at,eye));fsh=mix(1.,far_shadow(at.xz,2.),dim_);float var=h12(floor(at.xz*2.3));vec3 n=normalize(mat3(MODEL_MATRIX)*NORMAL);sn=max(snowfall,snowline(at))*smoothstep(.25,.75,n.y);tone=COLOR.rgb*vec3(.86+.28*var,.92+.14*UV2.x,.86+.2*(1.-var))*mix(1.,.72,wetness);glow_=cityglow(at+vec3(0.,VERTEX.y,0.),n);}}
void fragment(){float lod=min(textureQueryLod(cards_tex,UV).x,4.5);vec4 c=textureLod(cards_tex,UV,lod);vec2 cu=vec2(fract(UV.x*8.),UV.y);vec2 ce=smoothstep(vec2(.0),vec2(.03),cu)*smoothstep(vec2(1.),vec2(.97),cu);float ca=c.a*ce.x*ce.y*(1.+lod*.22);if(max(abs(dFdx(FRAGCOORD.x)),abs(dFdy(FRAGCOORD.y)))>1.5)ca=lod>1.2?1.:ca+fwidth(ca)*.75+.10; /* shaded by blocks: cover every pixel the depth pass kept, or it stays black */ ALPHA=ca<.42?0.:.9;ALPHA_SCISSOR_THRESHOLD=.42; // small pictures of leaves are thinner than large ones: without this the hills go bare
 vec3 al=c.rgb*tone;al=mix(al,vec3(.50,.58,.68),sn*.38*step(.45,c.g+c.r+.25));if(!FRONT_FACING)NORMAL=-NORMAL;NORMAL=normalize(mix(NORMAL,VIEW,.55*dim_)); // a crown seen from afar is round, whatever few flat pieces it is made of

 al*=mix(1.,mix(.50,1.06,smoothstep(.25,.95,COLOR.a)),dim_);ALBEDO=al;ROUGHNESS=.72;SPECULAR=.3;AO=COLOR.a;AO_LIGHT_AFFECT=mix(.55,.85,dim_);EMISSION=al*glow_*COLOR.a;BACKLIGHT=al*vec3(.95,1.05,.45)*mix(.75,.40,dim_)*COLOR.a;}
void light(){float a=ATTENUATION*(LIGHT_IS_DIRECTIONAL?fsh:1.)/PI;float nl=clamp(dot(NORMAL,LIGHT),0.,1.);DIFFUSE_LIGHT+=LIGHT_COLOR*a*(vec3(nl)+(1.-nl)*BACKLIGHT);}
