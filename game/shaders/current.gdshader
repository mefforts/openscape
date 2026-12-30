shader_type spatial;
// streams of light along the ring, and the sparks that leap its gaps. A strip whose two edges share one point: NORMAL is the way along, UV.x the side, UV.y metres along, UV2.x half width, UV2.y a phase; COLOR.a: 0 stream, 1 spark
render_mode unshaded,cull_disabled,blend_add,depth_draw_never,shadows_disabled,fog_disabled;
global uniform sampler2D noise_tex:repeat_enable,filter_linear_mipmap;global uniform float night;
uniform float whole=0.; // 1 once the ring is mended: no more sparks, twice the light
varying float e;varying float sd;
float n1(float x,float s){return textureLod(noise_tex,vec2(x,s),0.).r-.5;}
void vertex(){vec3 p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;vec3 T=normalize(mat3(MODEL_MATRIX)*NORMAL);float s=UV.y,ph=UV2.y;sd=UV.x;float w=UV2.x;vec3 U=normalize(cross(T,vec3(.31,.17,.93)));vec3 W=cross(T,U);
 if(COLOR.a>.5){float f=TIME*1.7+ph*9.;float k=floor(f*7.);float r=UV2.x;w=max(.9*r,.14);float a=UV.y;float env=sin(a*PI);p+=(U*n1(a*.23+k*.137,ph+.1)+W*n1(a*.23+k*.137,ph+.6))*150.*env*r+(U*n1(a*1.3+k*.371,ph+.3)+W*n1(a*1.3+k*.371,ph+.8))*46.*env*r;float b=fract(f*.31);e=step(b,.42)*(1.-b*1.6)*(.65+.7*fract(k*.618))*4.2*(1.-whole);}
 else{float t=TIME;p+=(U*sin(s*.011+t*.5+ph*7.)+W*cos(s*.013-t*.41+ph*5.))*5.;float g=0.;for(int i=0;i<4;i++){float d=fract((s/3034.-t*(.030+.007*float(i)))+float(i)*.27+ph);g+=exp(-(1.-d)*46.)+.55*exp(-(1.-d)*9.)*.5;}e=.20+g*2.4;e*=1.+whole*.9;w*=.55+min(g,1.4)+whole*.35;}
 vec3 v=(VIEW_MATRIX*vec4(p,1.)).xyz;vec3 tv=(VIEW_MATRIX*vec4(T,0.)).xyz;vec3 o=normalize(cross(tv,v)+1e-5);float px=-v.z*.0016;e*=min(1.,w/max(px,1e-3)*1.4);w=max(w,px);v+=o*sd*w;POSITION=PROJECTION_MATRIX*vec4(v,1.);e*=smoothstep(9000.,4200.,-v.z);if(e<.004)POSITION=vec4(0.,0.,-2.,1.);}
void fragment(){float q=1.-abs(sd);float core=smoothstep(.62,1.,q);ALBEDO=(COLOR.rgb*q*q*.55+mix(COLOR.rgb,vec3(1.),.6)*core*.9)*e*(.55+.75*night);}
