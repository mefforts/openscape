shader_type spatial;
render_mode cull_disabled,diffuse_burley;
#include "res://shaders/common.gdshaderinc"
#include "res://shaders/ground.gdshaderinc"
uniform float reach=60.; uniform float inner=0.; uniform float tall=1.;
varying vec3 col; varying float k; varying float fa; varying vec3 em;
void vertex(){em=vec3(0.);vec3 o=MODEL_MATRIX[3].xyz;vec2 p=o.xz;float d=distance(p,CAMERA_POSITION_WORLD.xz);vec2 r=h22(p*7.13);float sr=smoothstep(reach,reach*.72,d)*smoothstep(inner*.8,inner,d+.01);bool live=sr>.01;
 // dead instances leave before the expensive part: most of the ring is path, wood floor or out of range
 if(live&&away(p)){vec2 cu=lcu(p);vec4 c0=textureLod(land_c,vec3(cu,0.),0.),c1=textureLod(land_c,vec3(cu,1.),0.);c0.rgb*=c0.rgb*.55;c1.rgb*=c1.rgb*.5;const float K=1./8192.;float hy=gh(p);float n3=textureLod(noise_tex,p*254.*K+.4,0.).r,n4=textureLod(noise_tex,p*19.*K+.2,0.).r,n1=textureLod(noise_tex,p*75.*K,0.).r;float woods=c1.a*smoothstep(.62-c1.a*.55,.80-c1.a*.55,n1*.55+n4*.45);
  float veg=c0.a*mix(smoothstep(.72-c0.a*.75,.92-c0.a*.75,n3*.45+n4*.55),1.,smoothstep(.85,1.,c0.a));live=r.x<veg*(1.-woods*.55)*1.05&&hy>3.5+r.y*3.;if(live){vec3 wy=lway(p);if(wy.x<3.4){float ed=wy.x+r.y*1.1;live=ed>2.7||(wy.x>.02&&abs(wy.y)<.3&&r.x<.25)||(wy.x<.02&&land_v.w>0.&&n3*.6+n4*.4<.40&&length(p-land_v.xy)>21.&&abs(dot(p-land_v.xy,vec2(cos(land_v.z),-sin(land_v.z))))>5.);}}
  if(live){vec3 n=normalize(vec3((hy-gh(p+vec2(2.,0.))),2.,(hy-gh(p+vec2(0.,2.)))));float s=sr*step(.84,n.y);float wild=smoothstep(.40,.66,n1);s*=(.50+.80*r.y)*mix(.75,1.75,wild)*mix(1.,.7,woods)*tall*(1.-.75*max(snowfall,snowline(vec3(p.x,hy,p.y))));
   float y=UV.y;vec3 v=VERTEX*vec3(1.,s,1.);float an=r.y*6.283;v.xz=mat2(vec2(cos(an),sin(an)),vec2(-sin(an),cos(an)))*v.xz;float fb=smoothstep(14.,75.,d);float gu=textureLod(noise_tex,p*.0075-wind.xz*TIME*.02,0.).r;float gg=gu*gu*1.9;vec2 bend=wind.xz*(gg*.42+.05)*y*y*s+vec2(sin(TIME*3.+p.x*1.7),cos(TIME*2.6+p.y*1.9))*.025*y*s;
   vec2 dp=p-player_pos.xz;float pd=length(dp);bend+=dp/(pd+.05)*smoothstep(.95,.15,pd)*.5*y*step(abs(player_pos.y-hy),1.5);dp=p-pet_pos.xz;pd=length(dp);if(pd<1.7&&abs(pet_pos.y-hy)<2.){float pk=smoothstep(1.7,.4,pd)*step(.5,pet_pos.w);bend+=dp/(pd+.05)*pk*.45*y;v.y-=y*pk*.62;}v.xz+=bend;v.y-=dot(bend,bend)*.5;
   VERTEX=(inverse(MODEL_MATRIX)*vec4(vec3(p.x,hy-.03,p.y)+v,1.)).xyz;NORMAL=normalize(mat3(inverse(MODEL_MATRIX))*normalize(n+vec3(v.x,0.,v.z)*.25));
   vec3 hi=c0.rgb*mix(vec3(.80,.92,.80),vec3(1.45,1.30,1.05),clamp(wild*.6+(r.y-.5)*.6,0.,1.));vec3 lo=c0.rgb*.36;lo=mix(lo,hi*.62,fb);col=mix(lo,hi*(.76+.5*r.x),y*(.55+.45*y));col=mix(col,vec3(.72,.77,.84),clamp(max(snowfall,snowline(vec3(p.x,hy,p.y)))*y*1.2,0.,1.));col+=gg*c0.rgb*.22*y;k=y;fa=fb;}
 }else if(live&&p.x<-3072.){ // the second island: ash straw, red tendrils where the ground is alive, and in the burning country charred stubble with the fire still in its tips
  vec2 uv=muv(p);vec4 a=textureLod(cover_a,uv,0.),b=textureLod(cover_b,uv,0.);float hy=gh(p);float kn=vglow(p).a;float pn=textureLod(noise_tex,p*.0171,0.).r;float cl=smoothstep(.44,.62,pn);float sin_=smoothstep(.25,.6,a.b);
  float den=max(a.r*mix(.03,.62,cl),sin_*.95)*mix(1.,.55,kn)*(1.-min(1.,max(b.r+b.a,max(b.g,b.b))*2.2));live=r.x<den&&hy>1.;
  if(live){vec3 n=gn(p,2.);float s=sr*step(.80,n.y)*(.45+.75*r.y)*tall*mix(.85,.62,sin_)*(.7+.6*cl);float y=UV.y;vec3 v=VERTEX*vec3(mix(1.25,2.3,sin_),s,mix(1.25,2.3,sin_));float an=r.y*6.283;v.xz=mat2(vec2(cos(an),sin(an)),vec2(-sin(an),cos(an)))*v.xz;
   float wv=mix(textureLod(noise_tex,p*.0075-wind.xz*TIME*.02,0.).r,.5+.5*sin(TIME*1.1+p.x*.8+p.y*.6),sin_);vec2 bend=wind.xz*(wv*wv*.5+.05)*y*y*s+vec2(sin(TIME*1.7+p.x*2.1),cos(TIME*1.4+p.y*2.3))*mix(.02,.10,sin_)*y*y*s;vec2 dp=p-player_pos.xz;float pd=length(dp);bend+=dp/(pd+.05)*smoothstep(.95,.15,pd)*.5*y*step(abs(player_pos.y-hy),1.5);dp=p-pet_pos.xz;pd=length(dp);if(pd<1.7&&abs(pet_pos.y-hy)<2.){float pk=smoothstep(1.7,.4,pd)*step(.5,pet_pos.w);bend+=dp/(pd+.05)*pk*.45*y;v.y-=y*pk*.62;}v.xz+=bend;v.y-=dot(bend,bend)*.5;
   VERTEX=(inverse(MODEL_MATRIX)*vec4(vec3(p.x,hy-.03,p.y)+v,1.)).xyz;NORMAL=normalize(mat3(inverse(MODEL_MATRIX))*normalize(n+vec3(v.x,0.,v.z)*.25));
   vec3 hi=mix(mix(vec3(.165,.160,.115),vec3(.250,.235,.180),r.x),vec3(.060,.045,.040),kn);vec3 lo=mix(vec3(.040,.040,.032),vec3(.022,.017,.016),kn);hi=mix(hi,mix(vec3(.215,.030,.034),vec3(.32,.066,.062),r.x),sin_*(1.-kn*.5));lo=mix(lo,vec3(.060,.012,.014),sin_);col=mix(lo,hi,y);
   em=mix(vec3(.30,1.,.07)*sin_*step(.90,r.y),vec3(1.,.30,.03)*step(.62,r.y),kn)*smoothstep(.72,1.,y)*(.55+.45*sin(TIME*1.3+r.x*40.))*1.1;k=y;fa=smoothstep(14.,75.,d);}
 }else if(live){vec2 uv=muv(p);vec4 a=textureLod(cover_a,uv,0.),b=textureLod(cover_b,uv,0.);float sb=lawn(p);a.r=mix(a.r,max(a.r,a.g),sb);a.g*=1.-sb;b.g=mix(b.g,smoothstep(.3,.45,b.g),sb);float hy=gh(p);
  vec4 nz=textureLod(noise_tex,p*.0131,0.);float pn=nz.r;float bare=smoothstep(.60,.74,textureLod(noise_tex,p*.031+.4,0.).r)*(1.-sb)*a.r; // trampled, stony patches break the lawn up
  float den=(a.r*(1.-bare*.8)+a.g*.42+a.b*.80+a.a*.10)*(1.-.55*smoothstep(.12,.6,a.a))*(1.-max(b.r,max(b.g*1.15,max(b.b*2.,b.a*1.6))));live=r.x<den*1.1&&hy>.9;
  if(live){vec3 n=normalize(vec3((hy-gh(p+vec2(2.,0.))),2.,(hy-gh(p+vec2(0.,2.)))));float s=sr*step(.84,n.y);
   float wild=smoothstep(.40,.66,pn);s*=(.50+.80*r.y)*mix(mix(.75,1.95,wild),.40,sb)*mix(1.,.8,a.b)*tall*(1.-.75*snowfall);
   float y=UV.y;vec3 v=VERTEX*vec3(1.,s,1.);float an=r.y*6.283;v.xz=mat2(vec2(cos(an),sin(an)),vec2(-sin(an),cos(an)))*v.xz;
   float fb=smoothstep(14.,75.,d);float g=textureLod(noise_tex,p*.0075-wind.xz*TIME*.02,0.).r;float gg=g*g*1.9;vec2 bend=wind.xz*(gg*.42+.05)*y*y*s+vec2(sin(TIME*3.+p.x*1.7),cos(TIME*2.6+p.y*1.9))*.025*y*s;
   vec2 dp=p-player_pos.xz;float pd=length(dp);bend+=dp/(pd+.05)*smoothstep(.95,.15,pd)*.5*y*step(abs(player_pos.y-hy),1.5);dp=p-pet_pos.xz;pd=length(dp);if(pd<1.7&&abs(pet_pos.y-hy)<2.){float pk=smoothstep(1.7,.4,pd)*step(.5,pet_pos.w);bend+=dp/(pd+.05)*pk*.45*y;v.y-=y*pk*.62;}v.xz+=bend;v.y-=dot(bend,bend)*.5;
   VERTEX=(inverse(MODEL_MATRIX)*vec4(vec3(p.x,hy-.03,p.y)+v,1.)).xyz;NORMAL=normalize(mat3(inverse(MODEL_MATRIX))*normalize(n+vec3(v.x,0.,v.z)*.25));
   vec3 lo=mix(vec3(.040,.042,.018),vec3(.016,.030,.014),a.b);vec3 green=mix(vec3(.150,.165,.058),vec3(.105,.125,.050),nz.g);vec3 straw=mix(vec3(.400,.325,.150),vec3(.470,.400,.235),r.x);
   vec3 hi=mix(green,straw,clamp(wild*.80+(r.y-.5)*.5,0.,1.)*(1.-sb*.8));hi=mix(hi,vec3(.085,.150,.055),a.b);hi=mix(hi,vec3(.150,.145,.055),a.g*.6);float ds=smoothstep(.12,.55,a.a);hi=mix(hi,mix(vec3(.46,.33,.17),vec3(.60,.47,.28),r.x),ds);lo=mix(lo,vec3(.17,.09,.045),ds);
   hi=mix(hi,mix(vec3(.075,.135,.036),vec3(.115,.175,.050),r.x),sb);lo=mix(lo,hi*.60,fb);col=mix(lo,hi*(.72+.5*r.x),y*(.55+.45*y));col=mix(col,vec3(.72,.77,.84),clamp(snowfall*y*1.2+b.a*y,0.,1.));col+=gg*vec3(.040,.036,.016)*y;k=y;fa=fb;}}
 if(!live)VERTEX=vec3(0.,-9999.,0.);}
void fragment(){if(!FRONT_FACING)NORMAL=-NORMAL;EMISSION=em;ALBEDO=col*mix(1.,.70,wetness);ROUGHNESS=mix(.75,.35,wetness);SPECULAR=.2;AO=mix(.35+.65*k,1.,fa);AO_LIGHT_AFFECT=.7;BACKLIGHT=col*vec3(1.,.95,.45)*.85*k;}
