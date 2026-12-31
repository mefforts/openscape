shader_type spatial;
render_mode cull_disabled,depth_draw_opaque,specular_schlick_ggx,diffuse_burley;
#include "res://shaders/common.gdshaderinc"
#include "res://shaders/ground.gdshaderinc"
#include "res://shaders/far.gdshaderinc"
uniform sampler2D scr : hint_screen_texture,filter_linear_mipmap,repeat_disable;
uniform sampler2D dep : hint_depth_texture,filter_nearest,repeat_disable;
uniform float ssr=1.;uniform float wade=0.;uniform vec4 leg0;uniform vec4 leg1;uniform vec2 wade_dir; // the Sleepwalker's legs: x, z, how hard it is being pushed through, seconds since the foot came down
float churn(vec2 p,vec4 l,float cell){vec2 v=p-l.xy;float d=length(v);if(d>190.)return 0.;float f=smoothstep(24.,9.,d)*(.45+.55*l.z)*smoothstep(.1,.6,cell+.35*smoothstep(18.,10.,d));
 float b=dot(v,-wade_dir),s=abs(dot(v,vec2(-wade_dir.y,wade_dir.x)));f+=smoothstep(150.,10.,b)*smoothstep(-6.,8.,b)*smoothstep(9.+b*.16,4.+b*.05,s)*.55*smoothstep(.30,.85,cell);f+=l.z*smoothstep(7.,0.,abs(d-15.-s*.25))*smoothstep(4.,-8.,b)*.8;
 float r=12.+11.*l.w;f+=smoothstep(3.+l.w,0.,abs(d-r))*exp(-l.w*.42)*smoothstep(.1,.7,cell+.3)*.8;return f;}
varying vec3 wp; varying float crest; varying float sea;
void gw(vec2 d,float L,float A,float Q,vec2 p,float t,inout vec3 o,inout float j){float k=6.2831/L;float w=sqrt(9.8*k);float f=k*dot(d,p)-w*t;float s=sin(f),c=cos(f);o+=vec3(Q*A*d.x*c,A*s,Q*A*d.y*c);j+=Q*A*k*s;}
void vertex(){vec3 w=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;bool aw=away(w.xz);float dp=aw?max(-lh(w.xz),0.):-textureLod(height_tex,muv(w.xz),5.).r;float e=max(abs(w.x+3072.)-3072.,abs(w.z));sea=max(smoothstep(9.,24.,dp),(aw?0.:smoothstep(1980.,2040.,e)));float loc=max(clamp(-gh(w.xz)*.25,0.,1.),sea);
 float fd=1.-smoothstep(250.,1100.,distance(w,CAMERA_POSITION_WORLD));float a=(.10+sea*(.9+1.5*clamp(length(wind)-.7,0.,2.)))*loc*fd;vec3 o=vec3(0.);float j=0.;float t=TIME;
 gw(normalize(vec2(1.,.35)),47.,.62*a*sea,.75,w.xz,t,o,j);gw(normalize(vec2(.7,.9)),29.,.36*a*sea,.8,w.xz,t,o,j);gw(normalize(vec2(1.,-.4)),17.,.22*a,.8,w.xz,t,o,j);gw(normalize(vec2(-.3,1.)),9.3,.13*a,.9,w.xz,t,o,j);gw(normalize(vec2(.9,.6)),5.1,.08*a,.9,w.xz,t,o,j);
 crest=j;w+=o;VERTEX=(inverse(MODEL_MATRIX)*vec4(w,1.)).xyz;wp=w;}
// the far shore, found by walking the height map along the reflected ray: a mountain or a treeline stands in the lake even when it is not on the screen
vec4 lshore(vec3 o,vec3 r,float near,vec3 cam){float t=near;float pt=0.;for(int i=0;i<17;i++){vec3 q=o+r*t;if(q.y>2600.)break;if(q.y<lh(q.xz)){float a=pt,b=t;for(int k=0;k<4;k++){float m=(a+b)*.5;vec3 z=o+r*m;if(z.y<lh(z.xz))b=m;else a=m;}
   vec3 z=o+r*b;vec2 cu=lcu(z.xz);vec4 c0=textureLod(land_c,vec3(cu,0.),0.),c1=textureLod(land_c,vec3(cu,1.),0.),c2=textureLod(land_c,vec3(cu,2.),0.),c3=textureLod(land_c,vec3(cu,3.),0.);vec3 n=gn(z.xz,max(6.,float(2<<lk(z.xz))));vec3 al=mix(mix(c1.rgb*c1.rgb,c0.rgb*c0.rgb,c0.a),c3.rgb*c3.rgb*.55,c1.a*.8)*.48;al=mix(al,c2.rgb*c2.rgb*.55,smoothstep(.14,.30,1.-n.y));al=mix(al,vec3(.44,.51,.61),snowline(z)*smoothstep(.45,.72,n.y));vec2 lt=llit(z.xz);
   vec3 L=al*(far_col.rgb*clamp(dot(n,far_sun_.xyz),0.,1.)*lt.r+far_amb.rgb*mix(.55,1.,n.y)*lt.g);float fo=1.-exp(-(b+length(o-cam))*far_amb.a);return vec4(mix(L,far_fog.rgb,fo),1.);}
  pt=t;t*=1.45;}return vec4(0.);}
vec4 shore(vec3 o,vec3 r,float near,vec3 cam){if(away(o.xz))return lshore(o,r,near,cam);float t=near;float pt=0.;for(int i=0;i<15;i++){vec3 q=o+r*t;vec2 u=muv(q.xz);if(q.y>560.||abs(u.x-.5)>.5||abs(u.y-.5)>.5)break;float lv=clamp(log2(t*.02),0.,3.);vec4 cv=textureLod(far_tex,vec3(u,4.),0.);float g=textureLod(height_tex,u,lv).r;float top=max(g,0.)+cv.g*48.*smoothstep(.10,.55,cv.r);
  if(g>.4&&q.y<top){float a=pt,b=t;for(int k=0;k<4;k++){float m=(a+b)*.5;vec3 z=o+r*m;vec2 w=muv(z.xz);vec4 c=textureLod(far_tex,vec3(w,4.),0.);if(z.y<max(textureLod(height_tex,w,0.).r,0.)+c.g*48.*smoothstep(.10,.55,c.r))b=m;else a=m;}
   vec3 z=o+r*b;vec2 w=muv(z.xz);vec4 c=textureLod(far_tex,vec3(w,4.),0.);vec4 ca=textureLod(cover_a,w,0.);vec3 n=gn(z.xz,6.);float gh_=max(gh(z.xz),0.);float tree=smoothstep(.10,.5,c.r)*smoothstep(gh_+.5,gh_+3.,z.y);
   vec3 al=mix(vec3(.17,.155,.115),vec3(.145,.128,.058),ca.r);al=mix(al,vec3(.105,.078,.045),ca.g);al=mix(al,vec3(.30,.15,.085),ca.a);if(z.x<-3072.)al=vec3(.055,.052,.045);al=mix(al,vec3(.24,.235,.22),smoothstep(.12,.24,1.-n.y));al=mix(al,vec3(.44,.51,.61),snowline(z)*smoothstep(.45,.72,n.y));al=mix(al,vec3(.072,.078,.034)*(.75+.7*texture(noise_tex,z.xz*.02).r),tree);n=normalize(mix(n,normalize(vec3(-r.x,.9,-r.z)),tree*.8));
   vec3 L=al*(far_col.rgb*clamp(dot(n,far_sun_.xyz),0.,1.)*far_shadow(z.xz,tree>.5?2.:0.)+far_amb.rgb*mix(.55,1.,n.y)*c.b);float fo=1.-exp(-(b+length(o-cam))*far_amb.a);return vec4(mix(L,far_fog.rgb,fo),1.);}
  pt=t;t*=1.42;}return vec4(0.);}
float ld(vec2 uv,mat4 ip){float z=textureLod(dep,uv,0.).r;vec4 v=ip*vec4(uv*2.-1.,z,1.);return -v.z/v.w;}
void fragment(){
 float vd=length(wp-CAMERA_POSITION_WORLD);float t=TIME;vec2 p=wp.xz;float ch=mix(.55,1.,sea)*(1.+.5*clamp(length(wind)-.7,0.,2.));
 // wind writes on water in lanes and patches: ruffled where a gust touches down, glassy in between, still under the banks
 vec2 wd=normalize(wind.xz+vec2(1e-4,0.));vec2 pl=vec2(dot(p,wd),dot(p,vec2(-wd.y,wd.x)));float down=max(wp.y-gh(p),0.);float lee=mix(smoothstep(.2,3.5,down),1.,sea);
 vec2 ls=vec2(.0017,.0098);/* one scale everywhere: blending it by depth curls the lanes */float lane=texture(noise_tex,pl*ls-vec2(t*.0030,0.)).r*.42+texture(noise_tex,pl*ls*vec2(2.3,3.7)-vec2(t*.008,0.)+.4).r*.34+texture(noise_tex,pl*ls*vec2(5.1,9.7)-vec2(t*.016,0.)+.7).r*.24;float ruf=mix(.5,smoothstep(.31,.69,lane+.10*(length(wind)-.8)),mix(.70,.90,sea))*lee;ch*=mix(mix(.30,.72,sea),1.18,ruf);
 vec2 n=(texture(noise_tex,p*.021+wind.xz*t*.010).ba-.5)+(texture(noise_tex,p*.063-wind.zx*t*.017+.3).ba-.5)*.8+(texture(noise_tex,p*.23+vec2(-.03,.04)*t).ba-.5)*.6*exp(-vd*.02);
 vec3 gm=cross(dFdy(wp),dFdx(wp));float gl=length(gm);gm=gl>1e-9&&gl<1e9?gm/gl:vec3(0.,1.,0.);if(gm.y<0.)gm=-gm;n*=ch*.62*mix(1.,.42,smoothstep(60.,900.,vd));n+=ripples(p*1.3,t)*raining*.22*exp(-vd*.04);
 vec3 wn=normalize(gm+vec3(n.x,0.,n.y));NORMAL=normalize((VIEW_MATRIX*vec4(wn,0.)).xyz);
 float me=-VERTEX.z;float bed=ld(SCREEN_UV,INV_PROJECTION_MATRIX);vec2 off=(VIEW_MATRIX*vec4(wn,0.)).xy*.06*clamp(bed-me,0.,3.)/(1.+me*.06);vec2 ru=clamp(SCREEN_UV+off,.002,.998);float rb=ld(ru,INV_PROJECTION_MATRIX);if(rb<me){ru=SCREEN_UV;rb=bed;}
 float col=max(rb-me,0.);col=min(col,down*6.+.3);
 vec3 bg=textureLod(scr,ru,clamp(col*.12,0.,2.5)).rgb;vec3 jung=vec3(.016,.104,.092);bool aw=away(p);float vil=aw?0.:smoothstep(-2300.,-3700.,p.x);float warm=aw?.35:smoothstep(-700.,-950.,p.x)*(1.-vil);vec3 ab=mix(vec3(.46,.17,.135),vec3(.38,.090,.085),warm);float peat=aw?0.:(1.-warm)*(1.-sea)*smoothstep(1500.,1150.,length(p));ab=mix(ab,vec3(.30,.27,.44),peat);vec3 tr=exp(-col*ab*mix(.75,.5,sea)*mix(1.,1.7,peat)); // meadow rivers run dark over peat
 
 vec3 sc=mix(vec3(.008,.036,.040),jung*.45,warm);sc=mix(sc,vec3(.0075,.0165,.0145),peat);sc=mix(sc,vec3(.004,.030,.046),sea);sc=mix(sc,vec3(.006,.018,.010),vil);ab=mix(ab,vec3(.60,.34,.52),vil);tr=mix(tr,exp(-col*ab),vil);if(vil>.01)sc+=vglow(p).rgb*.10*vil;float day=1.-night*.94;vec3 lit=sc*day*(1.+max(crest,0.)*2.2);
 // screen-space reflections, marched here because the engine's own SSR skips transparent water
 vec3 R=reflect(-VIEW,NORMAL);float hit=0.;vec3 rc=vec3(0.);float fr=.02+.98*pow(1.-clamp(dot(NORMAL,VIEW),0.,1.),5.);
 float worth=smoothstep(.034,.055,fr)*smoothstep(6000.,4500.,vd);/* looking steeply down there is next to nothing to mirror, so nothing is searched for */float sn=smoothstep(520.,380.,vd);
 if(ssr>.5&&R.z<.25&&worth*sn>.0){float st=.35+me*.018;vec3 q=VERTEX;q+=R*st*h12(FRAGCOORD.xy);for(int i=0;i<30;i++){q+=R*st;st*=1.17;vec4 c=PROJECTION_MATRIX*vec4(q,1.);if(c.w<=0.)break;vec2 u=c.xy/c.w*.5+.5;if(u.x<0.||u.x>1.||u.y<0.||u.y>1.)break;float d=ld(u,INV_PROJECTION_MATRIX);float df=-q.z-d;if(df>0.&&df<st*2.2+.4&&d>me*.5){vec2 ed=smoothstep(vec2(0.),vec2(.12),u)*smoothstep(vec2(0.),vec2(.12),1.-u);hit=ed.x*ed.y*mix(.75,.55,smoothstep(12.,60.,me));rc=textureLod(scr,u,clamp(3.+me*.035,3.,5.)).rgb;rc*=.55+.45*smoothstep(0.,.5,rc.g-rc.r+.5);break;}}hit*=sn;}
 // whatever the screen could not show comes from the map of the land; a calmer normal, because from afar each pixel holds many waves
 float keep=mix(1.,.45,ruf*smoothstep(80.,500.,vd));if(hit<.98&&FRONT_FACING&&ssr>.5&&worth>.0){vec3 cn=normalize(mix(wn,vec3(0.,1.,0.),.35+.45*smoothstep(20.,260.,vd)));vec3 rw=reflect(normalize(wp-CAMERA_POSITION_WORLD),cn);rw.y=max(rw.y,.012);vec4 sh=shore(wp+vec3(0.,.3,0.),normalize(rw),8.+vd*.015,CAMERA_POSITION_WORLD);float add=sh.a*(1.-hit);rc=(rc*hit+sh.rgb*add)/max(hit+add,.001);hit+=add;}hit*=keep*worth;
 // foam: shoreline swash, breaking crests, storm streaks
 // lace, not dots: threads where two slow noises cross their middle, torn by a finer one
 float cell;{vec2 q=p+(texture(noise_tex,p*.021+t*.004).ba-.5)*9.;float a1=texture(noise_tex,q*.034+wind.xz*t*.012).r,a2=texture(noise_tex,q*.113-t*.009).r,a3=texture(noise_tex,p*.47+t*.011).r;float th=max(1.-abs(a1-.5)*7.5,(1.-abs(a2-.5)*6.)*.86);cell=clamp(th*.80+(a3-.5)*.95+.06,0.,1.);cell=mix(cell,.30+(a1-.5)*.8,smoothstep(120.,500.,vd));}
 float sw=down+sin(t*.8+texture(noise_tex,p*.01).r*14.)*.16;float foam=smoothstep(1.15,.0,sw)*smoothstep(.15,.75,cell+.45*smoothstep(.4,0.,sw));foam+=smoothstep(.12,.40,crest)*sea*smoothstep(.40,.86,cell)*.92;foam+=smoothstep(.45,.05,rb-me)*.5*smoothstep(.3,.7,cell);float calm=(1.-sea)*(1.-.45*warm);foam*=mix(1.,mix(.16,.07,smoothstep(30.,160.,vd)),calm);foam=clamp(foam,0.,1.)*smoothstep(900.,250.,vd);if(wade>.5)foam=clamp(foam+(churn(p,leg0,cell)+churn(p,leg1,cell))*smoothstep(3600.,1400.,vd),0.,1.);
 // from above, ruffled water shows the sky from thousands of small tilted faces and glassy water shows its own depth: that is what draws the lanes
 float hi_=clamp(dot(normalize(CAMERA_POSITION_WORLD-wp),vec3(0.,1.,0.)),0.,1.);vec3 sheen=(far_amb.rgb*.085+far_col.rgb*.010*max(far_sun_.y,0.))*ruf*smoothstep(25.,220.,vd)*smoothstep(.02,.22,hi_)*(1.-tr.g*.6);
 vec3 body=bg*tr*(1.-fr)+lit*(1.-tr)*mix(1.,.72,(1.-ruf)*(1.-sea)*smoothstep(25.,220.,vd))+sheen;if(!FRONT_FACING){body=bg*vec3(.35,.6,.62);foam*=.3;}
 ALBEDO=mix(vec3(0.),vec3(.82,.88,.9),foam);EMISSION=mix(body,vec3(0.),foam*.85)+rc*hit*fr*(1.-foam);ROUGHNESS=mix(mix(.045,mix(.13,.34,ruf),smoothstep(25.,700.,vd)),.8,foam);SPECULAR=.5*(1.-hit*.95)*(1.-foam*.6);METALLIC=0.;
 // the sun's road is made of glints, not poured: most of the water in it faces a little away
 vec3 sr=normalize(wp-CAMERA_POSITION_WORLD);sr.y=-sr.y;float road=smoothstep(.90,.985,dot(sr,far_sun_.xyz))*smoothstep(30.,250.,vd);
 if(road>.0){float g1=texture(noise_tex,p*vec2(.23,.11)+wind.xz*t*.03).b,g2=texture(noise_tex,p*vec2(.021,.047)-vec2(t*.006,t*.003)).a;float gli=smoothstep(.47,.64,mix(g1,g2,.3+.7*smoothstep(60.,380.,vd)));SPECULAR*=mix(1.,.24+.7*gli,road);}
 // the last kilometres of sea dissolve into the air above them
 float gone=1.-exp(-vd*far_amb.a*1.6);EMISSION=mix(EMISSION,far_fog.rgb*1.5,gone);SPECULAR*=1.-gone;EMISSION=min(max(EMISSION,vec3(0.)),vec3(12.));
 ROUGHNESS=ROUGHNESS>.04?max(ROUGHNESS,mix(.045,.13,smoothstep(25.,700.,vd))):.5;} // shaded coarsely, a pixel at the foot of a far cliff can come out as not a number, and bloom makes a sun of it
