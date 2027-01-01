shader_type spatial;
render_mode cull_back,diffuse_burley,specular_disabled;
// Trunks and boughs of the woods in the distance (see farleaf.gdshader): the mean colour of their bark, and light
#include "res://shaders/common.gdshaderinc"
#include "res://shaders/ground.gdshaderinc"
#include "res://shaders/far.gdshaderinc"
varying flat vec3 tone;varying flat float fsh;
void vertex(){vec3 eye=MAIN_CAM_INV_VIEW_MATRIX[3].xyz,at=MODEL_MATRIX[3].xyz;vec4 lc=INSTANCE_CUSTOM;float ed=distance(at,eye);if(lc.y+lc.w>0.&&(ed<lc.x*.5+lc.y*.5||(lc.w>0.&&ed>lc.w)))VERTEX=vec3(0.);
 else{fsh=mix(1.,far_shadow(at.xz,2.),far_mix(ed));vec3 n=normalize(mat3(MODEL_MATRIX)*NORMAL);float ao=COLOR.a;vec3 c=textureLod(atlas_alb,vec3(UV,floor(UV2.x+.5)),9.).rgb*COLOR.rgb*(h12(floor(at.xz*3.7))*.22+.89);c*=mix(vec3(.62,.58,.56),vec3(1.),smoothstep(.15,.75,ao))*mix(1.,.72,wetness);c=mix(c,vec3(.50,.58,.68),max(snowfall,snowline(at))*smoothstep(.45,.8,n.y)*.8);tone=c;}}
void fragment(){ALBEDO=tone;ROUGHNESS=.9;AO=COLOR.a;AO_LIGHT_AFFECT=.35;EMISSION=tone*bounce_c*.55*COLOR.a;}
void light(){DIFFUSE_LIGHT+=LIGHT_COLOR*ATTENUATION*(LIGHT_IS_DIRECTIONAL?fsh:1.)*clamp(dot(NORMAL,LIGHT),0.,1.)/PI;}
