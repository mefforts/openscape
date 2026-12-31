shader_type spatial;
render_mode cull_disabled,depth_draw_opaque,specular_schlick_ggx;
#include "res://shaders/common.gdshaderinc"
uniform sampler2D scr : hint_screen_texture,filter_linear_mipmap,repeat_disable;
varying float wy;
void vertex(){wy=(MODEL_MATRIX*vec4(VERTEX,1.)).y;}
void fragment(){vec2 dr=ripples(UV*2.,TIME*.5)*raining*.4;vec2 o=NORMAL.xy*.012+dr*.02;float f=.04+.6*pow(clamp(1.-abs(dot(NORMAL,VIEW)),0.,1.),4.);vec3 b=textureLod(scr,SCREEN_UV+o,.6+wetness).rgb;vec3 t=mix(vec3(1.),COLOR.rgb,.72);
 float ld=0.;ALBEDO=vec3(.0);EMISSION=b*t*(1.-f)+COLOR.rgb*max(UV2.y,0.)*(wy>3150.&&COLOR.b>=COLOR.r*.92?mix(1.,.05,night):1.+2.*night);ROUGHNESS=.04;SPECULAR=.8;}
