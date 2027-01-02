shader_type spatial;
// The shade a tree throws where the shadow maps no longer reach: a flat piece laid on the ground away from the sun. Without it the woods in the distance float, and the ground between them stays as bright as a field (scripts/wilds.gd, world.gd)
render_mode unshaded,blend_mul,cull_disabled,depth_draw_never,shadows_disabled,fog_disabled,ambient_light_disabled;
#include "res://shaders/common.gdshaderinc"
#include "res://shaders/far.gdshaderinc"
#include "res://shaders/ground.gdshaderinc"
uniform float wide=3.;uniform float tall=9.; // the crown, in metres at its natural size
instance uniform float thin=1.; // where trees stand close, each gives less, or the shade of ten of them piles up to black
varying float deep;varying vec2 at_;
float floor_(vec2 p){return away(p)?lh(p):gh(p);}
void vertex(){vec3 eye=MAIN_CAM_INV_VIEW_MATRIX[3].xyz,o=MODEL_MATRIX[3].xyz;float s=length(MODEL_MATRIX[1].xyz),d=distance(o,eye);at_=UV*2.-1.;
 float on=far_mix(d)*(1.-smoothstep(1500.,2600.,d))*far_sun_.w*smoothstep(.04,.16,far_sun_.y)*(1.-wetness*.4);
 if(on<.01||s<.01)POSITION=vec4(0.,0.,-2.,1.);
 else{vec2 a=-normalize(far_sun_.xz+1e-4);float run=min(length(far_sun_.xz)/max(far_sun_.y,.12),2.6);vec2 b=vec2(-a.y,a.x);float r=wide*s;
  vec2 p=o.xz+b*at_.x*r+a*(at_.y*.5+.5)*(tall*s*run*.72+r)-a*r*.45;float lit=far_shadow(o.xz,0.);deep=on*lit*exp(-d*(far_amb.w*1.3+.00035))*thin;
  vec3 v=(VIEW_MATRIX*vec4(p.x,floor_(p)+.25,p.y,1.)).xyz;v*=1.-min(.0035+.6/d,.02);POSITION=PROJECTION_MATRIX*vec4(v,1.);if(deep<.02)POSITION=vec4(0.,0.,-2.,1.);}}
void fragment(){float r=length(at_*vec2(1.,.94));float n=texture(noise_tex,at_*.21+MODEL_MATRIX[3].xz*.013).r;float k=smoothstep(1.02,.62,r+(n-.5)*.7);ALBEDO=mix(vec3(1.),vec3(.28,.33,.44),k*deep);}
