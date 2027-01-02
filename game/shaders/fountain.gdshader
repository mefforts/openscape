shader_type spatial;
// molten rock thrown out of the crater: each quad is one clot on a ballistic arc, drawn out along the way it flies
render_mode unshaded,cull_disabled,blend_add,depth_draw_never,shadows_disabled,fog_disabled;
uniform float clock=0.;varying float hot;
float h(float n){return fract(sin(n)*43758.5453);}
float blast(float t){float c=floor(t/40.);float p=t-c*40.;return smoothstep(0.,.7,p)*exp(-p*.17)*(.65+.35*h(c*7.1));}
void vertex(){float id=float(INSTANCE_ID);float L=11.;float k=clock/L+h(id*1.37);float n=floor(k);float u=fract(k);float r0=h(id*2.11+n*.73),r1=h(id*3.17+n*1.31),r2=h(id*5.71+n*.37);float b=blast(clock-u*L);
 float up=mix(28.,46.,r0)+b*mix(26.,74.,r0*r1+.2);float a=r1*6.283;float out_=(3.+11.*r2)*(1.+1.6*b);vec3 v0=vec3(cos(a)*out_,up,sin(a)*out_);float t=u*L;vec3 p=MODEL_MATRIX[3].xyz+vec3(cos(a),0.,sin(a))*r2*16.+v0*t-vec3(0.,4.9*t*t,0.);vec3 vel=v0-vec3(0.,9.8*t,0.);
 vec3 c=(VIEW_MATRIX*vec4(p,1.)).xyz;vec3 w=(VIEW_MATRIX*vec4(vel,0.)).xyz;float s=mix(1.2,4.6,r2*r2*r2)*(1.+.5*b);s=max(s,-c.z*.0011);vec2 d=normalize(w.xy+1e-4);float len=s+length(w.xy)*.21;vec2 q=d*VERTEX.y*len+vec2(-d.y,d.x)*VERTEX.x*s;
 hot=exp(-t*.23)*(1.+b)*step(p.y,1e5)*smoothstep(3800.,2200.,-c.z);POSITION=PROJECTION_MATRIX*vec4(c+vec3(q,0.),1.);if(p.y<MODEL_MATRIX[3].y-30.||hot<.02)POSITION=vec4(0.,0.,-2.,1.);}
void fragment(){vec2 q=UV*2.-1.;float r=dot(q,q);if(r>1.)discard;float k=1.-r;ALBEDO=mix(vec3(1.,.16,.02),vec3(1.,.74,.28),k*clamp(hot,0.,1.))*k*k*hot*4.2;}
