shader_type spatial;
render_mode cull_disabled,diffuse_burley,alpha_to_coverage_and_one,depth_prepass_alpha;
#include "res://shaders/common.gdshaderinc"
global uniform sampler2D cards_tex : source_color,filter_linear_mipmap,repeat_disable;
varying vec3 wp; varying float ph; varying flat float var;
void vertex(){vec3 w=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;ph=UV2.x;float f=UV2.y;var=h12(floor(MODEL_MATRIX[3].xz*2.3));
 float t=TIME;float st=length(wind);float gust=texture(noise_tex,w.xz*.006-wind.xz*t*.012).r;gust=gust*gust*2.2;
 vec3 o=wind*(gust*.35+.06)*f+vec3(sin(t*2.6+ph*31.+w.x*.7),cos(t*2.1+ph*17.),sin(t*3.1+ph*23.+w.z*.6))*.045*f*(st+.35);
 vec2 dp=w.xz-player_pos.xz;float d=length(dp);o.xz+=dp/(d+.01)*smoothstep(1.1,.1,d)*.35*f*step(w.y-player_pos.y,1.6);
 VERTEX+=(inverse(mat3(MODEL_MATRIX))*o);wp=w;/*END*/}
void fragment(){float lod=min(textureQueryLod(cards_tex,UV).x,4.5);vec4 c=textureLod(cards_tex,UV,lod);vec2 cu=vec2(fract(UV.x*8.),UV.y);vec2 ce=smoothstep(vec2(.0),vec2(.03),cu)*smoothstep(vec2(1.),vec2(.97),cu);c.a*=ce.x*ce.y;vec3 fgn=normalize(cross(dFdx(VERTEX),dFdy(VERTEX)));c.a*=smoothstep(.02,.22,abs(dot(fgn,normalize(VERTEX))));ALPHA=clamp(c.a*(1.+lod*.22),0.,1.);ALPHA_SCISSOR_THRESHOLD=.42;ALPHA_ANTIALIASING_EDGE=.25;
 vec3 al=c.rgb*COLOR.rgb*vec3(.86+.28*var,.92+.14*ph,.86+.2*(1.-var));vec3 wn=normalize((INV_VIEW_MATRIX*vec4(NORMAL,0.)).xyz);
 float s=max(snowfall,snowline(wp));s*=smoothstep(.15,.65,wn.y+(ph-.5)*.4)*smoothstep(.45,.8,COLOR.a+c.r*.2);al=mix(al,vec3(.80,.87,.97),s*.92);al*=mix(1.,.72,wetness);
 if(!FRONT_FACING)NORMAL=normalize(NORMAL+VIEW*.2);
 ALBEDO=al;ROUGHNESS=mix(.72,.36,wetness);SPECULAR=.3;AO=COLOR.a;AO_LIGHT_AFFECT=.55;EMISSION=al*cityglow(wp,wn)*COLOR.a;BACKLIGHT=al*vec3(.95,1.05,.45)*.75*COLOR.a;}
