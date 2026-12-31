shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
// paper lanterns let go round a landmark whose errand is done: each climbs, turning round it, and is let go again
uniform float night = 0.;
uniform float wide = 40.;
varying vec3 tint;
varying float up;
void vertex() {
	float u = fract(INSTANCE_CUSTOM.x + TIME * mix(.010, .017, INSTANCE_CUSTOM.y));
	float a = INSTANCE_CUSTOM.z * 6.2832 + u * 2.4 + TIME * .02;
	float r = wide * mix(.55, 1.25, INSTANCE_CUSTOM.w) + 14. * u;
	float s = smoothstep(0., .04, u) * (1. - smoothstep(.86, 1., u)) * mix(.8, 1.35, INSTANCE_CUSTOM.y);
	up = VERTEX.y / 1.3 + .5;
	vec3 v = VERTEX * vec3(mix(.72, 1.05, up), 1., mix(.72, 1.05, up)) * s;
	float w = sin(TIME * .9 + INSTANCE_CUSTOM.x * 40.) * .10;
	v.xy = mat2(vec2(cos(w), sin(w)), vec2(-sin(w), cos(w))) * v.xy;
	VERTEX = v + vec3(cos(a) * r, 1.5 + u * 150. + sin(TIME * .5 + a * 3.) * .8, sin(a) * r);
	tint = mix(vec3(1., .50, .16), vec3(1., .74, .36), INSTANCE_CUSTOM.w);
}
void fragment() {
	ALBEDO = tint * mix(1.5, .75, up) * mix(1.05, 2.6, night);
}
