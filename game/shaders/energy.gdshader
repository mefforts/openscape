shader_type spatial;
// running light: gold on the hallowed side, green past the middle of the span, orange in the burning country. UV.y runs along the flow, COLOR tints, UV2.y is strength
render_mode unshaded,cull_disabled,blend_add,depth_draw_never,shadows_disabled;
global uniform sampler2D noise_tex:repeat_enable,filter_linear_mipmap;global uniform float night;
#include "res://shaders/drift.gdshaderinc"
uniform float drift=0.;varying vec3 wp;varying float st;varying float dd;
void vertex(){if(drift>0.)drift_(VERTEX,NORMAL,MODEL_MATRIX,MAIN_CAM_INV_VIEW_MATRIX[3].xyz);wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;st=max(UV2.y,.3);}
void fragment(){float t=TIME;float a=texture(noise_tex,vec2(UV.x*.5+wp.x*.004,UV.y*.16-t*.16)).r;float b=texture(noise_tex,vec2(UV.x*1.1+.3,UV.y*.41-t*.37)).r;float n=a*.6+b*.4;float f=smoothstep(.36,.62,n);float ln=smoothstep(.07,.0,abs(n-.5));float rim=1.-abs(dot(NORMAL,VIEW));
 vec3 c=COLOR.rgb*COLOR.rgb;vec3 h=mix(COLOR.rgb,vec3(1.),.22);float d=length(wp-CAMERA_POSITION_WORLD);float hz=exp(-d*.00030);ALBEDO=(c*(.16+f*.62)*(.60+.55*rim)+h*ln*ln*.55)*st*(.75+.45*night)*hz*(.4+.6*COLOR.a);}
