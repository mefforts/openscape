shader_type spatial;
// the light that stands over a lamp somebody has lit: turned to the eye, never thinner than a pixel or two, faint by day
render_mode unshaded,blend_add,cull_disabled,depth_draw_never,shadows_disabled,fog_disabled;
uniform float night=0.;
varying float far_;varying float seed;
void vertex(){
	vec3 o=MODEL_MATRIX[3].xyz;vec3 to=CAMERA_POSITION_WORLD-o;float d=length(to.xz);far_=d;seed=INSTANCE_CUSTOM.x;
	vec3 side=normalize(vec3(to.z,0.,-to.x));float wide=max(1.5,d*.0021);float tall=(170.+d*.030)*INSTANCE_CUSTOM.y;
	vec3 p=o+side*VERTEX.x*wide+vec3(0.,VERTEX.y*tall,0.);
	POSITION=PROJECTION_MATRIX*(VIEW_MATRIX*vec4(p,1.));
}
void fragment(){
	float a=clamp(1.-abs(UV.x*2.-1.),0.,1.);a=a*a*(.35+.65*a);float y=clamp(1.-UV.y,0.,1.); // the edge can fall a hair outside, and a power of less than nothing is a hole in the picture
	float up=pow(1.-y,1.7)*smoothstep(0.,.02,y);
	float beat=.88+.12*sin(TIME*.7+seed*40.)+.10*sin(y*26.-TIME*1.9+seed*9.)*(1.-y);
	float near_=smoothstep(14.,90.,far_);
	ALBEDO=mix(vec3(1.,.62,.24),vec3(1.,.86,.58),pow(1.-y,3.))*a*up*beat*mix(.10,1.15,night)*mix(.25,1.,near_)*smoothstep(46000.,24000.,far_);
}
