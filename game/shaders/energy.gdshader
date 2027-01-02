shader_type spatial;
// running light: gold on the hallowed side, green past the middle of the span, orange in the burning country. UV.y runs along the flow, COLOR tints, UV2.y is strength
render_mode unshaded,cull_disabled,blend_add,depth_draw_never,shadows_disabled,fog_disabled;
global uniform sampler2D noise_tex:repeat_enable,filter_linear_mipmap;global uniform float night;global uniform vec4 land_f;global uniform float war; // the clock of the quarrel on the Forsworn Span (scripts/quarrel.gd)
#include "res://shaders/drift.gdshaderinc"
uniform float drift=0.;varying vec3 wp;varying float st;varying float dd;
void vertex(){if(drift>0.)drift_(VERTEX,NORMAL,MODEL_MATRIX,MAIN_CAM_INV_VIEW_MATRIX[3].xyz);wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;st=max(UV2.y,.3);}
void fragment(){float t=TIME;vec2 w=vec2(texture(noise_tex,UV*vec2(.7,.11)+vec2(wp.x*.003,-t*.09)).r,texture(noise_tex,UV*vec2(.7,.11)+vec2(.41,-t*.12)).r)-.5; // the flow is pulled about by a slower one under it, so that it licks and curls
 float a=texture(noise_tex,vec2(UV.x*.5+wp.x*.004,UV.y*.16-t*.19)+w*.16).r;float b=texture(noise_tex,vec2(UV.x*1.1+.3,UV.y*.41-t*.44)+w*.30).r;float n=a*.6+b*.4;float f=smoothstep(.36,.62,n);float ln=smoothstep(.055,.0,abs(n-.5))+.6*smoothstep(.03,.0,abs(b-.47));float rim=1.-abs(dot(NORMAL,VIEW));
 float s=pow(.5+.5*sin(UV.y*.55-t*2.6+wp.x*.021+wp.z*.017),10.); // something goes through it, now and again
 if(land_f.x==0.&&land_f.y==0.&&abs(wp.z+800.)<190.&&wp.x<-560.&&wp.x>-6150.){float r=max(distance(wp.xz,vec2(-2588.,-800.))-20.,0.);float x=mod(war+r/260.-(COLOR.r>COLOR.g?0.:7.),14.);s=s*.35+2.1*exp(-x*1.25)*smoothstep(0.,.07,x);} // on the bridge it is the same wave that runs above it
 vec3 c=COLOR.rgb*COLOR.rgb;vec3 h=mix(COLOR.rgb,vec3(1.),.22+.25*min(s,1.));float d=length(wp-CAMERA_POSITION_WORLD);float hz=exp(-d*.00030);ALBEDO=(c*(.16+f*.62)*(.60+.55*rim)+h*ln*ln*.55)*(1.+1.3*s)*st*(.75+.45*night)*hz*(.4+.6*COLOR.a);}
