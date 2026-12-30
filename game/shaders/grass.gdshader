shader_type spatial;
render_mode cull_disabled,diffuse_burley;
#include "res://shaders/common.gdshaderinc"
#include "res://shaders/ground.gdshaderinc"
uniform float reach=60.; uniform float inner=0.; uniform float tall=1.;
varying vec3 col; varying float k; varying float fa;
void vertex(){vec3 o=MODEL_MATRIX[3].xyz;vec2 p=o.xz;float d=distance(p,CAMERA_POSITION_WORLD.xz);vec2 r=h22(p*7.13);float sr=smoothstep(reach,reach*.72,d)*smoothstep(inner*.8,inner,d+.01);bool live=sr>.01;
 // dead instances leave before the expensive part: most of the ring is path, wood floor or out of range
 if(live){vec2 uv=p/4096.+.5;vec4 a=textureLod(cover_a,uv,0.),b=textureLod(cover_b,uv,0.);float sb=lawn(p);a.r=mix(a.r,max(a.r,a.g),sb);a.g*=1.-sb;b.g=mix(b.g,smoothstep(.3,.45,b.g),sb);float hy=gh(p);
  vec4 nz=textureLod(noise_tex,p*.0131,0.);float pn=nz.r;float bare=smoothstep(.60,.74,textureLod(noise_tex,p*.031+.4,0.).r)*(1.-sb)*a.r; // trampled, stony patches break the lawn up
  float den=(a.r*(1.-bare*.8)+a.g*.42+a.b*.80+a.a*.10)*(1.-.55*smoothstep(.12,.6,a.a))*(1.-max(b.r,max(b.g*1.15,max(b.b*2.,b.a*1.6))));live=r.x<den*1.1&&hy>.9;
  if(live){vec3 n=normalize(vec3((hy-gh(p+vec2(2.,0.))),2.,(hy-gh(p+vec2(0.,2.)))));float s=sr*step(.84,n.y);
   float wild=smoothstep(.40,.66,pn);s*=(.50+.80*r.y)*mix(mix(.75,1.95,wild),.40,sb)*mix(1.,.8,a.b)*tall*(1.-.75*snowfall);
   float y=UV.y;vec3 v=VERTEX*vec3(1.,s,1.);float an=r.y*6.283;v.xz=mat2(vec2(cos(an),sin(an)),vec2(-sin(an),cos(an)))*v.xz;
   float fb=smoothstep(14.,75.,d);float g=textureLod(noise_tex,p*.0075-wind.xz*TIME*.02,0.).r;float gg=g*g*1.9;vec2 bend=wind.xz*(gg*.42+.05)*y*y*s+vec2(sin(TIME*3.+p.x*1.7),cos(TIME*2.6+p.y*1.9))*.025*y*s;
   vec2 dp=p-player_pos.xz;float pd=length(dp);bend+=dp/(pd+.05)*smoothstep(.95,.15,pd)*.5*y*step(abs(player_pos.y-hy),1.5);v.xz+=bend;v.y-=dot(bend,bend)*.5;
   VERTEX=(inverse(MODEL_MATRIX)*vec4(vec3(p.x,hy-.03,p.y)+v,1.)).xyz;NORMAL=normalize(mat3(inverse(MODEL_MATRIX))*normalize(n+vec3(v.x,0.,v.z)*.25));
   vec3 lo=mix(vec3(.040,.042,.018),vec3(.016,.030,.014),a.b);vec3 green=mix(vec3(.150,.165,.058),vec3(.105,.125,.050),nz.g);vec3 straw=mix(vec3(.400,.325,.150),vec3(.470,.400,.235),r.x);
   vec3 hi=mix(green,straw,clamp(wild*.80+(r.y-.5)*.5,0.,1.)*(1.-sb*.8));hi=mix(hi,vec3(.085,.150,.055),a.b);hi=mix(hi,vec3(.150,.145,.055),a.g*.6);float ds=smoothstep(.12,.55,a.a);hi=mix(hi,mix(vec3(.46,.33,.17),vec3(.60,.47,.28),r.x),ds);lo=mix(lo,vec3(.17,.09,.045),ds);
   hi=mix(hi,mix(vec3(.075,.135,.036),vec3(.115,.175,.050),r.x),sb);lo=mix(lo,hi*.60,fb);col=mix(lo,hi*(.72+.5*r.x),y*(.55+.45*y));col=mix(col,vec3(.72,.77,.84),clamp(snowfall*y*1.2+b.a*y,0.,1.));col+=gg*vec3(.040,.036,.016)*y;k=y;fa=fb;}}
 if(!live)VERTEX=vec3(0.,-9999.,0.);}
void fragment(){if(!FRONT_FACING)NORMAL=-NORMAL;ALBEDO=col*mix(1.,.70,wetness);ROUGHNESS=mix(.75,.35,wetness);SPECULAR=.2;AO=mix(.35+.65*k,1.,fa);AO_LIGHT_AFFECT=.7;BACKLIGHT=col*vec3(1.,.95,.45)*.85*k;}
