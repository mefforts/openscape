shader_type spatial;
// dark still water in a stone basin, ringed where the streams land
render_mode depth_draw_opaque;
global uniform sampler2D noise_tex:repeat_enable,filter_linear_mipmap;global uniform float night;
uniform vec2 hits[4];uniform float pond=0.;varying vec2 lp;
float hgt(vec2 p){float h=(texture(noise_tex,p*.10+TIME*vec2(.012,.017)).r+texture(noise_tex,p*.21-TIME*vec2(.021,.011)).g)*.055;for(int i=0;i<4;i++){float d=length(p-hits[i]);h+=sin(d*13.-TIME*9.)*.020*exp(-d*1.15)*smoothstep(0.,.12,d);}return pond>.5?h*.35:h;}
void vertex(){lp=VERTEX.xz;}
void fragment(){vec2 a=abs(lp);if(pond>.5){float an=atan(lp.y,lp.x);if(length(lp)>8.55+1.1*sin(an*2.+.6)+.6*sin(an*3.+2.))discard;}else if(max(max(a.x,a.y),(a.x+a.y)*.7071)>5.3)discard;float e=.04;float h=hgt(lp);vec3 n=normalize(vec3((h-hgt(lp+vec2(e,0.)))/e,1.,(h-hgt(lp+vec2(0.,e)))/e));NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz);
 float fo=0.;for(int i=0;i<4;i++){float d=length(lp-hits[i]);fo+=smoothstep(.75,.0,d+(texture(noise_tex,lp*.7+TIME*.12).r-.5)*.7);}
 ALBEDO=mix(vec3(.022,.050,.052),vec3(.75,.82,.84),clamp(fo,0.,.85));ROUGHNESS=mix(.05,.6,clamp(fo,0.,1.));SPECULAR=.55;METALLIC=0.;}
