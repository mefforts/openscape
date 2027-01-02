shader_type spatial;
// what the two sides of the Forsworn Span send to the middle: rivers of light that run in along the bridge, with a great wave in each of them every fourteen seconds.
// A strip whose two edges share one point: NORMAL is the way along, UV.x the side, UV.y the metres still to go, UV2.x half width, UV2.y a phase; COLOR.a: 1 on the last stretch, which reaches as far as the other side lets it
render_mode unshaded,cull_disabled,blend_add,depth_draw_never,shadows_disabled,fog_disabled;
global uniform sampler2D noise_tex:repeat_enable,filter_linear_mipmap;global uniform float night;
uniform float clock=0.;uniform float late=0.;uniform float front=0.;uniform vec3 hub=vec3(0.);
const float V=260.;
varying float e;varying float sd;varying float along;varying float hot;
void vertex(){vec3 p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;vec3 T=normalize(mat3(MODEL_MATRIX)*NORMAL);float r=UV.y,ph=UV2.y;sd=UV.x;float w=UV2.x;along=r;vec3 c0=(MODEL_MATRIX*vec4(hub,1.)).xyz;
 if(COLOR.a>.5){float s=p.z-c0.z;float side=sign(s);{float k=abs(s)/34.;p.z=c0.z+front+side*max(abs(s)*(1.-side*front/34.),0.);p.xy+=vec2(sin(r*.31-clock*9.+ph*9.),cos(r*.27-clock*8.+ph*7.))*(1.2+1.6*(1.-k));}}
 vec3 U=normalize(cross(T,vec3(.31,.93,.17)));vec3 W=cross(T,U);float calm=smoothstep(0.,160.,r);if(COLOR.a>.2&&COLOR.a<.5)p.z+=front*smoothstep(60.,0.,abs(p.y-c0.y));p+=(U*sin(r*.043+clock*1.9+ph*17.)+W*cos(r*.051+clock*1.6+ph*11.))*1.5*calm;
 float x=mod(clock+r/V-late,14.);float wave=exp(-x*1.25)*smoothstep(0.,.07,x)+.55*smoothstep(13.4,14.,x);float g=0.;for(int i=0;i<2;i++){float y=mod(clock+r/(V*.62)+ph*3.+float(i)*.9,1.7+float(i)*.6);g+=exp(-y*5.5);}
 hot=clamp(wave*1.2,0.,1.);e=.26+g*.75+wave*3.1;w*=.62+min(g,1.)*.35+wave*1.5;
 vec3 v=(VIEW_MATRIX*vec4(p,1.)).xyz;vec3 tv=(VIEW_MATRIX*vec4(T,0.)).xyz;vec3 o=normalize(cross(tv,v)+1e-5);float px=-v.z*.0011;e*=min(1.,w/max(px,1e-3));w=max(w,px);v+=o*sd*w;POSITION=PROJECTION_MATRIX*vec4(v,1.);
 e*=smoothstep(7600.,5200.,-v.z)*smoothstep(2.5,9.,length(v));if(e<.004)POSITION=vec4(0.,0.,-2.,1.);}
void fragment(){float q=clamp(1.-abs(sd),0.,1.);float n=texture(noise_tex,vec2(sd*.10+along*.0021,along*.006+clock*.9)).r;float core=smoothstep(.55,1.,q+(n-.5)*.35);float a=q*q*smoothstep(.22,.66,n+q*.28);
 ALBEDO=(COLOR.rgb*a*.62+mix(COLOR.rgb,vec3(1.),.45+.4*hot)*core*.72)*e*(1.05+.25*night);}
