shader_type spatial;
render_mode unshaded,cull_disabled,shadows_disabled,depth_draw_opaque;
// The far country, seen through a gate: a picture taken from the other side (fov 96 degrees), looked up by the direction one looks in, so that it lies as far off as it ought to
uniform sampler2D far:source_color,filter_linear,repeat_disable;
global uniform sampler2D noise_tex:filter_linear_mipmap,repeat_enable;
uniform float top=7.;uniform float lit=1.;uniform vec3 edge:source_color=vec3(.55,.85,1.);
uniform float ready=0.;
varying vec3 lp;varying vec3 le;
void vertex(){lp=VERTEX;le=(inverse(MODEL_MATRIX)*vec4(CAMERA_POSITION_WORLD,1.)).xyz;}
void fragment(){
 float ax=abs(lp.x)/3.75,y=lp.y/top;float in_=min(1.-ax,(1.-ax*ax*ax*.62)-y); // how far inside the arch
 vec2 q=lp.xy*.06;float n=texture(noise_tex,q+vec2(TIME*.013,-TIME*.02)).r,m=texture(noise_tex,q*2.3-vec2(TIME*.021,TIME*.011)).r;float e=in_+(n-.5)*.10;if(e<0.)discard;
 vec3 d=lp-le;float s=le.z>0.?1.:-1.;d.x*=-s;d.z=abs(d.z);d+=vec3(n-.5,m-.5,0.)*length(d)*.05*smoothstep(.34,.0,e); // from behind one sees the same country the same way round
 vec2 uv=vec2(-d.x/d.z/2.2212,-d.y/d.z/1.2494)+.5;vec3 c=texture(far,clamp(uv,.004,.996)).rgb;
 vec3 mist=mix(edge*.35,edge,n*m*2.);c=mix(mist,c*c*(3.-2.*c)*.25+c*.85,ready);
 float rim=smoothstep(.16,.0,e);ALBEDO=(c+edge*rim*rim*2.2+edge*.10*pow(m,4.))*lit;ALPHA=smoothstep(0.,.03,e);}
