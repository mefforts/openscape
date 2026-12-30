shader_type spatial;
// a dust devil: grit wound up a leaning column, tight at the foot, frayed at the top. `life` 0..1 fades it in and out, the node moves
render_mode unshaded,cull_disabled,blend_mix,depth_draw_never,shadows_disabled;
global uniform sampler2D noise_tex:repeat_enable,filter_linear_mipmap;global uniform float night;global uniform vec4 far_sun_;
uniform float clock=0.;uniform float life=1.;uniform float tall=30.;uniform vec2 lean=vec2(0.);
varying float al;varying float sd;varying float lit;
float h(float n){return fract(sin(n)*43758.5453);}
void vertex(){float id=float(INSTANCE_ID);float r0=h(id*1.71+.3),r1=h(id*2.93+1.7),r2=h(id*4.37+2.1);float foot=step(id,37.5);float L=mix(5.,9.,r0);float u=fract(clock/L+r1);sd=r2*9.;
 float y=mix(pow(u,.8)*tall,u*tall*.10,foot);float t=y/tall;float R=mix(.45,.16*tall,pow(t,1.5))*(.75+.5*r2)+foot*(.6+u*tall*.13);float a=r2*6.283+clock*mix(7.5,2.1,sqrt(t))*(.85+.3*r0)+t*5.;
 vec3 c=MODEL_MATRIX[3].xyz+vec3(cos(a)*R+lean.x*t*t+sin(clock*.9+t*4.)*t*tall*.05,y+.2,sin(a)*R+lean.y*t*t+cos(clock*.7+t*3.)*t*tall*.05);
 float g=mix(.55,.115*tall,pow(t,.9))*(.7+.7*r0)+foot*(.5+u*1.8);vec3 v=(VIEW_MATRIX*vec4(c,1.)).xyz;vec3 tn=(VIEW_MATRIX*vec4(-sin(a),.35,cos(a),0.)).xyz;vec2 d=normalize(tn.xy+1e-3);float st=1.+.9*length(tn.xy);
 al=smoothstep(0.,.12,u)*(1.-smoothstep(.55,1.,u))*life*mix(.52,.17,sqrt(t))*(1.-.35*foot)*smoothstep(g,g*3.,length(v))*smoothstep(900.,600.,length(v));lit=.72+.28*dot(vec3(cos(a),.3,sin(a)),normalize(far_sun_.xyz));
 v.xy+=d*VERTEX.x*g*st+vec2(-d.y,d.x)*VERTEX.y*g;POSITION=PROJECTION_MATRIX*vec4(v,1.);if(al<.004)POSITION=vec4(0.,0.,-2.,1.);}
void fragment(){vec2 q=UV*2.-1.;float r=length(q);if(r>1.)discard;float n=texture(noise_tex,q*vec2(.13,.30)+sd).r*.6+texture(noise_tex,q*vec2(.4,.9)+sd*1.7).r*.4;float a=smoothstep(.12,.75,(1.-r)+(n-.5)*1.3);
 ALBEDO=vec3(.80,.50,.30)*lit*mix(1.,.07,night);ALPHA=a*al;}
