shader_type spatial;
render_mode cull_disabled,diffuse_burley;
#include "res://shaders/common.gdshaderinc"
#include "res://shaders/ground.gdshaderinc"
uniform float reach=60.; uniform float inner=0.; uniform float tall=1.;
varying vec3 col; varying float k; varying float fa;
void vertex(){vec3 o=MODEL_MATRIX[3].xyz;vec2 r=h22(o.xz*7.13);vec2 p=o.xz;float hy=gh(p);vec2 uv=p/4096.+.5;vec4 a=textureLod(cover_a,uv,0.),b=textureLod(cover_b,uv,0.);vec3 n=gn(p,2.);float sb=lawn(p);a.r=mix(a.r,max(a.r,a.g),sb);a.g*=1.-sb;b.g=mix(b.g,smoothstep(.3,.45,b.g),sb);float pn=textureLod(noise_tex,p*.013,0.).r;
 float d=distance(p,CAMERA_POSITION_WORLD.xz);float den=(a.r+a.g*.45+a.b*.85+a.a*.06)*(1.-max(b.r,max(b.g*1.15,max(b.b*2.,b.a*1.6))))*smoothstep(.80,.9,n.y)*step(.9,hy);
 float s=step(r.x,den*1.1)*smoothstep(reach,reach*.72,d)*smoothstep(inner*.8,inner,d+.01);s*=(.55+.75*r.y)*mix(mix(.7,1.45,smoothstep(.35,.7,pn)),.42,sb)*tall;s*=1.-.75*snowfall;
 float y=UV.y;vec3 v=VERTEX*vec3(1.,s,1.)*step(.01,s);float an=r.y*6.283;v.xz=mat2(vec2(cos(an),sin(an)),vec2(-sin(an),cos(an)))*v.xz;
 float fb=smoothstep(14.,75.,d);float g=textureLod(noise_tex,p*.0075-wind.xz*TIME*.02,0.).r;float gg=g*g*1.9;vec2 bend=wind.xz*(gg*.42+.05)*y*y*s+vec2(sin(TIME*3.+p.x*1.7),cos(TIME*2.6+p.y*1.9))*.025*y*s;
 vec2 dp=p-player_pos.xz;float pd=length(dp);bend+=dp/(pd+.05)*smoothstep(.95,.15,pd)*.5*y*step(abs(player_pos.y-hy),1.5);v.xz+=bend;v.y-=dot(bend,bend)*.5;
 vec3 w=vec3(p.x,hy-.03,p.y)+v;VERTEX=(inverse(MODEL_MATRIX)*vec4(w,1.)).xyz;NORMAL=normalize(mat3(inverse(MODEL_MATRIX))*normalize(n+vec3(v.x,0.,v.z)*.25));
 vec3 lo=mix(vec3(.030,.055,.014),vec3(.012,.045,.018),a.b);vec3 hi=mix(mix(vec3(.17,.25,.055),vec3(.40,.34,.11),smoothstep(.42,.72,pn)),vec3(.07,.21,.06),a.b);hi=mix(hi,vec3(.16,.19,.05),a.g*.6);hi=mix(hi,vec3(.45,.30,.14),a.a);lo=mix(lo,hi*.62,fb);col=mix(lo,hi*(.75+.5*r.x),y)+gg*vec3(.05,.055,.02)*y;col=mix(col,vec3(.8,.87,.97),clamp(snowfall*y*1.2+b.a*y,0.,1.));k=y;fa=fb;}
void fragment(){if(!FRONT_FACING)NORMAL=-NORMAL;ALBEDO=col*mix(1.,.75,wetness);ROUGHNESS=mix(.7,.32,wetness);SPECULAR=.25;AO=mix(.35+.65*k,1.,fa);AO_LIGHT_AFFECT=.7;BACKLIGHT=col*vec3(.9,1.,.4)*.8*k;}
