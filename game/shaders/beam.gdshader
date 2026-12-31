shader_type spatial;
render_mode unshaded,blend_add,cull_disabled,depth_draw_never,shadows_disabled,fog_disabled;
// a lighthouse beam: a hollow cone that is brightest where you look along its skin, and dies away with distance
varying float along;
void vertex(){along=abs(VERTEX.x)/150.;}
void fragment(){float f=pow(abs(dot(normalize(NORMAL),normalize(VIEW))),1.6);ALBEDO=vec3(1.,.86,.60)*.42*pow(1.-clamp(along,0.,1.),2.2)*f*smoothstep(0.,.02,along);}
