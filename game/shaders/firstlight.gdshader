shader_type spatial;
// what stands over the First Lamp: a soft pillar into the clouds and a glow round the heart, turned to the eye
render_mode unshaded,blend_add,cull_disabled,depth_draw_never,shadows_disabled,fog_disabled;
uniform float night=0.;uniform float fire=0.;varying float far_;
void vertex(){
	vec3 o=MODEL_MATRIX[3].xyz;vec3 to=CAMERA_POSITION_WORLD-o;far_=length(to.xz);vec3 side=normalize(vec3(to.z,0.,-to.x));float wide=max(46.,far_*.010);
	POSITION=PROJECTION_MATRIX*(VIEW_MATRIX*vec4(o+side*VERTEX.x*wide+vec3(0.,VERTEX.y*(2600.+far_*.05),0.),1.));
}
void fragment(){
	float a=clamp(1.-abs(UV.x*2.-1.),0.,1.);float y=clamp(1.-UV.y,0.,1.);float core=pow(a,7.)*.9+pow(a,2.2)*.16;
	float beat=.9+.07*sin(TIME*.9)+.08*sin(y*40.-TIME*2.3);
	ALBEDO=mix(vec3(1.,.66,.28),vec3(1.,.88,.62),core)*core*pow(1.-y,1.5)*smoothstep(0.,.012,y)*beat*fire*mix(.10,.95,night)*smoothstep(60000.,30000.,far_);
}
