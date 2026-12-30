shader_type spatial;
// the column of ash over the great cone: puffs born in the crater, rising, swelling and leaning with the wind. An eruption (blast, the same curve as in motion.gd) throws up bigger, brighter ones
render_mode unshaded,cull_disabled,blend_mix,depth_draw_never,shadows_disabled;
global uniform sampler2D noise_tex:repeat_enable,filter_linear_mipmap;global uniform float night;global uniform vec4 far_sun_;
uniform float clock=0.;
varying float al;varying float sd;varying float u_;varying float b_;varying vec3 sv;varying float vd;
float h(float n){return fract(sin(n)*43758.5453);}
float blast(float t){float c=floor(t/40.);float p=t-c*40.;return smoothstep(0.,.7,p)*exp(-p*.17)*(.65+.35*h(c*7.1));}
void vertex(){float id=float(INSTANCE_ID);float r0=h(id*1.71+.3),r1=h(id*2.93+1.7),r2=h(id*4.37+2.1);float L=30.;float u=fract(clock/L+(id+r0*.7)/84.);float b=blast(clock-u*L);u_=u;b_=b;sd=r1*7.;
 vec3 o=MODEL_MATRIX[3].xyz;float up=pow(u,.72)*(900.+320.*b);float g=mix(34.,265.,pow(u,.8))*(.75+.6*r2)*(1.+.40*b);float sp=mix(16.,105.,u);vec3 c=o+vec3((r1-.5)*2.*sp-720.*pow(u,1.8),up+g*.25,(r2-.5)*2.*sp+240.*pow(u,1.8));
 vec3 v=(VIEW_MATRIX*vec4(c,1.)).xyz;vd=-v.z;float ro=r0*6.28+clock*(.05+.06*(r2-.5));vec2 q=mat2(vec2(cos(ro),sin(ro)),vec2(-sin(ro),cos(ro)))*VERTEX.xy;al=smoothstep(0.,.05,u)*(1.-smoothstep(.45,1.,u))*(.66+.34*b)*smoothstep(g*.5,g*1.6,length(v));
 sv=(VIEW_MATRIX*vec4(far_sun_.xyz,0.)).xyz;sv=vec3(mat2(vec2(cos(ro),-sin(ro)),vec2(sin(ro),cos(ro)))*sv.xy,sv.z);v.xy+=q*g;POSITION=PROJECTION_MATRIX*vec4(v,1.);if(al<.004)POSITION=vec4(0.,0.,-2.,1.);}
void fragment(){vec2 q=UV*2.-1.;q.y=-q.y;float r=length(q);if(r>1.)discard;float n=texture(noise_tex,q*.23+sd).r*.65+texture(noise_tex,q*.71+sd*1.7+clock*.004).r*.35;float d=1.-r+(n-.5)*1.5;float a=smoothstep(.18,.62,d);
 vec3 N=normalize(vec3(q+(vec2(n,texture(noise_tex,q*.71+sd*1.7+.13).r)-.5)*1.3,sqrt(max(1.-r*r,.02))));float l=clamp(dot(N,normalize(sv))*.6+.45,0.,1.);
 vec3 c=mix(vec3(.034,.024,.024),vec3(.30,.195,.150),l*(1.-night*.93));float k=pow(1.-u_,4.2);c+=vec3(1.9,.46,.07)*k*(.55+2.6*b_)*smoothstep(.75,.25,n)*(.35+.65*smoothstep(.6,-.8,q.y));ALBEDO=c;ALPHA=a*al;}
