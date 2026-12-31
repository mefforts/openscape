shader_type spatial;
// the sky behind the lone doors: stars that breathe, and two slow veils of colour
render_mode unshaded,cull_front,depth_draw_opaque,fog_disabled,shadows_disabled;
uniform float st=1.;uniform sampler2D nt:repeat_enable,filter_linear_mipmap;uniform vec3 low:source_color=vec3(.02,.02,.07);uniform vec3 high:source_color=vec3(.01,.01,.03);uniform vec3 veil:source_color=vec3(.3,.2,.6);uniform vec3 veil2:source_color=vec3(.1,.5,.5);
varying vec3 d;
void vertex(){d=VERTEX;}
float h3(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.x+p.y)*p.z);}
vec3 stars(vec3 v,float s,float dens){vec3 q=v*s;vec3 c=floor(q);float r=h3(c);if(r>dens)return vec3(0.);vec3 o=vec3(h3(c+7.),h3(c+13.),h3(c+29.))*.6+.2;float l=length(q-c-o);float b=pow(h3(c+3.),3.)*1.8+.25;return mix(vec3(1.,.82,.62),vec3(.66,.82,1.),h3(c+41.))*b*smoothstep(.11,.0,l)*(.75+.25*sin(TIME*(.6+2.*h3(c+5.))+r*900.));}
float fb(vec2 u){return texture(nt,u).r*.55+texture(nt,u*2.7+.3).r*.3+texture(nt,u*7.1+.7).r*.15;}
void fragment(){vec3 v=normalize(d);float a=atan(v.x,v.z)/6.28318;vec2 w=v.xz/(1.2+abs(v.y));float n=fb(w*.34+TIME*.0006+vec2(0.,v.y*.07)),m=fb(w*.27+vec2(.4+v.y*.09,.1)-TIME*.0004);
 vec3 c=mix(low,high,smoothstep(-.35,.75,v.y));float band=exp(-pow((v.y-.22-.20*sin(v.x*2.1+v.z*1.4))*2.6,2.));c+=veil*smoothstep(.46,.80,n)*(.18+.9*band)+veil2*smoothstep(.50,.84,m)*(.10+.65*band);
 c+=(stars(v,46.,.30)+stars(v,88.,.22)*.6+stars(v,17.,.10)*1.6)*st*(1.-.5*smoothstep(.5,.8,n)*band);ALBEDO=c;}
