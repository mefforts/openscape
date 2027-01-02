shader_type spatial;
// slow lights going up in a spiral round something old: the Elder, the ward of ice. Quads that face the eye, drawn out along their way
render_mode unshaded,cull_disabled,blend_add,depth_draw_never,shadows_disabled,fog_disabled;
global uniform float night;uniform float clock=0.;uniform vec4 shape=vec4(4.,14.,30.,2.);// radius below, radius above, height, turns
uniform vec3 tint=vec3(1.,.7,.3);uniform float size=.12;uniform float life=16.;uniform float reach=260.;uniform float day=.45;varying float e;varying vec2 k_;
float h(float n){return fract(sin(n)*43758.5453);}
vec3 at(float u,float id){float r=mix(shape.x,shape.y,smoothstep(0.,1.,u))*(.55+.6*h(id*3.1));float a=h(id*1.7)*6.283+u*shape.w*6.283*(.7+.5*h(id*5.3));return vec3(cos(a)*r,shape.z*pow(u,.85)+sin(u*17.+id)*.5,sin(a)*r);}
void vertex(){float id=float(INSTANCE_ID)+1.;float u=fract(clock/(life*(.75+.6*h(id*7.7)))+h(id*2.3));vec3 o=MODEL_MATRIX[3].xyz;vec3 p=at(u,id),q=at(min(u+.006,1.),id);vec3 c=(VIEW_MATRIX*vec4(o+p,1.)).xyz;vec2 d=(VIEW_MATRIX*vec4(q-p,0.)).xy;float l=length(d);d=l>1e-4?d/l:vec2(0.,1.);
 float s=max(size*(.5+h(id*9.1)),-c.z*.0010);e=smoothstep(0.,.10,u)*(1.-smoothstep(.72,1.,u))*(.6+.4*sin(clock*2.3+id*4.))*mix(day,1.,night)*smoothstep(reach,reach*.6,-c.z)*smoothstep(.3,2.,-c.z);k_=VERTEX.xy;
 vec2 v=d*VERTEX.y*s*(VERTEX.y<0.?9.:1.)+vec2(-d.y,d.x)*VERTEX.x*s;POSITION=PROJECTION_MATRIX*vec4(c+vec3(v,0.),1.);if(e<.004)POSITION=vec4(0.,0.,-2.,1.);}
void fragment(){vec2 q=k_;float a=max(1.-length(vec2(q.x*(q.y<0.?1.+(-q.y)*1.6:1.),q.y)),0.);ALBEDO=mix(tint,vec3(1.),a*a*.35)*a*a*e*4.5;}
