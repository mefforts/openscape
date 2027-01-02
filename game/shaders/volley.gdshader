shader_type spatial;
// what they throw at each other meanwhile: bolts from the towers of one side to the other's, and the burst where each comes down. INSTANCE_CUSTOM: which bolt, and 1 for its burst
render_mode unshaded,cull_disabled,blend_add,depth_draw_never,shadows_disabled,fog_disabled;
global uniform float night;global uniform sampler2D noise_tex:repeat_enable,filter_linear_mipmap;
uniform float clock=0.;uniform vec3 hub=vec3(0.);uniform float front=0.;uniform float flare=0.;
varying vec3 tint;varying float e;varying float burst;
float h(float n){return fract(sin(n*12.9898)*43758.5453);}
vec3 tower(float i){float a=i<.5?55.:(i<1.5?100.:150.);a=radians(a);return vec3(sin(a)*127.,0.,cos(a)*127.);}
void vertex(){float id=INSTANCE_CUSTOM.x;burst=INSTANCE_CUSTOM.y;float T=3.4+2.8*h(id);float k=clock/T+h(id+.3);float n=floor(k);float t=fract(k)*T;float s=id+n*7.13;bool gold=mod(id,2.)<.5;float g=gold?1.:-1.;tint=gold?vec3(1.,.62,.20):vec3(.36,1.,.10);
 vec3 A=tower(floor(h(s)*3.))*g+vec3(0.,40.+90.*h(s+.1),0.);vec3 B=-tower(floor(h(s+.2)*3.))*g+vec3(h(s+.5)*30.-15.,30.+105.*h(s+.4),h(s+.6)*30.-15.);float D=length(B-A);float fl=D/(gold?150.:118.);float lift=D*(gold?.10:.20)*(.5+h(s+.7));
 float u=clamp(t/fl,0.,1.);vec3 p=mix(A,B,u)+vec3(0.,lift*4.*u*(1.-u),0.);vec3 dir=normalize(B-A+vec3(0.,lift*4.*(1.-2.*u),0.));vec3 c=(MODEL_MATRIX*vec4(p+vec3(hub.x,0.,hub.z),1.)).xyz;vec3 v=(VIEW_MATRIX*vec4(c,1.)).xyz;
 if(burst<.5){vec3 dv=(VIEW_MATRIX*vec4(dir,0.)).xyz;vec3 o=normalize(cross(dv,v)+1e-5);float w=max(gold?.55:.95,-v.z*.0012);float L=gold?15.:10.;v+=o*VERTEX.x*w+dv*(VERTEX.y-1.)*.5*L*smoothstep(0.,.1,u);e=step(t,fl)*smoothstep(0.,.03,u);}
 else{float a=t-fl;float R=(4.+13.*(1.-exp(-a*5.)))*(.7+.6*h(s+.8));v+=vec3(VERTEX.xy*R,0.);e=step(0.,a)*exp(-a*4.2)*1.4;}
 e*=smoothstep(3200.,1800.,-v.z);
 if(burst>1.5){vec3 o=(VIEW_MATRIX*MODEL_MATRIX*vec4(hub+vec3(0.,0.,front+(id>.5?-7.:7.)),1.)).xyz;v=o+vec3(VERTEX.xy*(id>.5?52.:46.)*(1.+.9*flare),0.)+normalize(-o)*min(30.,length(o)*.5);e=(.34+1.1*flare)*smoothstep(7600.,5000.,length(o))*smoothstep(20.,320.,length(o));tint=id>.5?vec3(.34,1.,.12):vec3(1.,.62,.22);}
 POSITION=PROJECTION_MATRIX*vec4(v,1.);if(e<.004)POSITION=vec4(0.,0.,-2.,1.);}
void fragment(){float a;if(burst>1.5){vec2 q=UV*2.-1.;float r=dot(q,q);float n=texture(noise_tex,vec2(atan(q.y,q.x)*.64,clock*.06+r*.1)).r;a=(exp(-r*7.)*.55+exp(-r*60.)*1.3+exp(-r*4.)*smoothstep(.45,.8,n)*.5)*smoothstep(1.,.5,r);}else if(burst<.5){float q=clamp(1.-abs(UV.x*2.-1.),0.,1.);float y=clamp(1.-UV.y,0.,1.);a=q*q*pow(y,2.2)+smoothstep(.5,1.,q)*smoothstep(.6,.95,y)*1.3;}else{vec2 q=UV*2.-1.;float r=length(q);float n=texture(noise_tex,vec2(atan(q.y,q.x)*.48,r*.25)).r;a=smoothstep(.95,0.,r+(n-.5)*.9)*.9+exp(-r*r*26.)*1.6;}
 ALBEDO=mix(tint,vec3(1.),clamp(a-.75,0.,.7))*a*e*(.8+.6*night);}
