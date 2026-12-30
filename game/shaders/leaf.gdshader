shader_type spatial;
render_mode cull_disabled,diffuse_burley;
#include "res://shaders/common.gdshaderinc"
#include "res://shaders/far.gdshaderinc"
global uniform sampler2D cards_tex : source_color,filter_linear_mipmap,repeat_disable;
varying vec3 wp; varying float ph; varying flat float var;varying flat float fsh;
void vertex(){vec3 eye=MAIN_CAM_INV_VIEW_MATRIX[3].xyz;float lf=lod_fade(INSTANCE_CUSTOM,MODEL_MATRIX[3].xyz,eye);bool gone=lod_out(INSTANCE_CUSTOM,MODEL_MATRIX[3].xyz,eye)||lod_card(lf,UV2.x);fsh=mix(1.,far_shadow(MODEL_MATRIX[3].xz,2.),far_mix(distance(MODEL_MATRIX[3].xyz,eye)));vec3 w=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;ph=UV2.x;float f=UV2.y;var=h12(floor(MODEL_MATRIX[3].xz*2.3));
 float t=TIME;float st=length(wind);float gust=texture(noise_tex,w.xz*.006-wind.xz*t*.012).r;gust=gust*gust*2.2;
 vec3 o=wind*(gust*.35+.06)*f+vec3(sin(t*2.6+ph*31.+w.x*.7),cos(t*2.1+ph*17.),sin(t*3.1+ph*23.+w.z*.6))*.045*f*(st+.35);
 vec2 dp=w.xz-player_pos.xz;float d=length(dp);o.xz+=dp/(d+.01)*smoothstep(1.1,.1,d)*.35*f*step(w.y-player_pos.y,1.6);
 VERTEX+=(inverse(mat3(MODEL_MATRIX))*o);wp=w;if(gone)VERTEX=vec3(0.);}
void fragment(){if(IN_SHADOW_PASS){ALPHA=texture(cards_tex,UV,.6).a*1.1;ALPHA_SCISSOR_THRESHOLD=.42;}else{ // the shadow maps need only the outline: big crowns overlap many times over in them
 float lod=min(textureQueryLod(cards_tex,UV).x,4.5);vec4 c=textureLod(cards_tex,UV,lod);vec2 cu=vec2(fract(UV.x*8.),UV.y);vec2 ce=smoothstep(vec2(.0),vec2(.03),cu)*smoothstep(vec2(1.),vec2(.97),cu);c.a*=ce.x*ce.y;vec3 fgn=normalize(cross(dFdx(VERTEX),dFdy(VERTEX)));c.a*=smoothstep(.10,.38,abs(dot(fgn,normalize(VERTEX))));float ca=c.a*(1.+lod*.22);if(max(abs(dFdx(FRAGCOORD.x)),abs(dFdy(FRAGCOORD.y)))>1.5)ca=lod>1.2?1.:ca+fwidth(ca)*.75+.10; // shaded by blocks: cover every pixel the depth pass kept, or it stays black
 ALPHA=ca<.42?0.:.9;ALPHA_SCISSOR_THRESHOLD=.42; // .9 in the picture's alpha tells rates.glsl that something is cut out here
 vec3 al=c.rgb*COLOR.rgb*vec3(.86+.28*var,.92+.14*ph,.86+.2*(1.-var));if(!FRONT_FACING)NORMAL=-NORMAL;vec3 wn=normalize((INV_VIEW_MATRIX*vec4(NORMAL,0.)).xyz); // the engine turns normals over on a back face; leaves share one soft normal, so turn it back
 float s=max(snowfall,snowline(wp));s*=smoothstep(.15,.65,wn.y+(ph-.5)*.4)*smoothstep(.45,.8,COLOR.a+c.r*.2);if(s>.02){float sk=texture(noise_tex,wp.xz*.13+wp.y*.09).r*.55+texture(noise_tex,wp.xz*.61+ph*3.).g*.45+(wn.y-.75)*.35+(c.g-c.a*.35)*.25;s*=smoothstep(.43,.60,sk);al=mix(al*mix(1.,.62,s),vec3(.50,.58,.68),s*mix(.86,.34,smoothstep(50.,190.,length(VERTEX))));} // snow lodges in clumps; dark needles show between
 al*=mix(1.,.72,wetness);

 ALBEDO=al;ROUGHNESS=mix(.72,.36,wetness);SPECULAR=.3;AO=COLOR.a;AO_LIGHT_AFFECT=.55;EMISSION=al*cityglow(wp,wn)*COLOR.a;BACKLIGHT=al*vec3(.95,1.05,.45)*.75*COLOR.a;}}
void light(){float a=ATTENUATION*(LIGHT_IS_DIRECTIONAL?fsh:1.)/PI;float nl=clamp(dot(NORMAL,LIGHT),0.,1.);DIFFUSE_LIGHT+=LIGHT_COLOR*a*(vec3(nl)+(1.-nl)*BACKLIGHT);if(ROUGHNESS<.6){float nh=clamp(dot(NORMAL,normalize(LIGHT+VIEW)),0.,1.);SPECULAR_LIGHT+=LIGHT_COLOR*(a*nl*pow(nh,24.)*.25*SPECULAR_AMOUNT);}}
