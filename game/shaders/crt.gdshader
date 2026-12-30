shader_type spatial;
render_mode unshaded,cull_back,shadows_disabled;
uniform sampler2D pic : source_color,filter_linear;
uniform float on=1.;
void fragment(){vec2 c=UV*2.-1.;vec2 u=(c*(1.+dot(c,c)*.018))*.5+.5;float in_=step(0.,u.x)*step(u.x,1.)*step(0.,u.y)*step(u.y,1.);
 float near=1.-smoothstep(.0006,.003,fwidth(u.y));vec3 a=vec3(texture(pic,u+vec2(.0011,0.)*near).r,texture(pic,u).g,texture(pic,u-vec2(.0011,0.)*near).b);
 float line=.86+.14*sin(u.y*196.*6.2831)*near;a*=line*(1.-dot(c,c)*.16);a+=vec3(.006,.008,.016);ALBEDO=a*in_*2.5*on;}
