shader_type spatial;
render_mode cull_disabled,depth_draw_opaque,specular_schlick_ggx,diffuse_burley;
#include "res://shaders/common.gdshaderinc"
#include "res://shaders/ground.gdshaderinc"
uniform sampler2D scr : hint_screen_texture,filter_linear_mipmap,repeat_disable;
uniform sampler2D dep : hint_depth_texture,filter_nearest,repeat_disable;
uniform float ssr=1.;
varying vec3 wp; varying float crest; varying float sea;
void gw(vec2 d,float L,float A,float Q,vec2 p,float t,inout vec3 o,inout float j){float k=6.2831/L;float w=sqrt(9.8*k);float f=k*dot(d,p)-w*t;float s=sin(f),c=cos(f);o+=vec3(Q*A*d.x*c,A*s,Q*A*d.y*c);j+=Q*A*k*s;}
void vertex(){vec3 w=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;float dp=-textureLod(height_tex,w.xz/4096.+.5,5.).r;float e=max(abs(w.x),abs(w.z));sea=max(smoothstep(9.,24.,dp),smoothstep(1980.,2040.,e));float loc=max(clamp(-gh(w.xz)*.25,0.,1.),sea);
 float fd=1.-smoothstep(250.,1100.,distance(w,CAMERA_POSITION_WORLD));float a=(.10+sea*(.9+1.5*clamp(length(wind)-.7,0.,2.)))*loc*fd;vec3 o=vec3(0.);float j=0.;float t=TIME;
 gw(normalize(vec2(1.,.35)),47.,.62*a*sea,.75,w.xz,t,o,j);gw(normalize(vec2(.7,.9)),29.,.36*a*sea,.8,w.xz,t,o,j);gw(normalize(vec2(1.,-.4)),17.,.22*a,.8,w.xz,t,o,j);gw(normalize(vec2(-.3,1.)),9.3,.13*a,.9,w.xz,t,o,j);gw(normalize(vec2(.9,.6)),5.1,.08*a,.9,w.xz,t,o,j);
 crest=j;w+=o;VERTEX=(inverse(MODEL_MATRIX)*vec4(w,1.)).xyz;wp=w;}
float ld(vec2 uv,mat4 ip){float z=textureLod(dep,uv,0.).r;vec4 v=ip*vec4(uv*2.-1.,z,1.);return -v.z/v.w;}
void fragment(){
 float vd=length(wp-CAMERA_POSITION_WORLD);float t=TIME;vec2 p=wp.xz;float ch=mix(.55,1.,sea)*(1.+.5*clamp(length(wind)-.7,0.,2.));
 vec2 n=(texture(noise_tex,p*.021+wind.xz*t*.010).ba-.5)+(texture(noise_tex,p*.063-wind.zx*t*.017+.3).ba-.5)*.8+(texture(noise_tex,p*.23+vec2(-.03,.04)*t).ba-.5)*.6*exp(-vd*.02);
 vec3 gm=normalize(cross(dFdy(wp),dFdx(wp)));if(gm.y<0.)gm=-gm;n*=ch*.62*mix(1.,.35,smoothstep(60.,900.,vd));n+=ripples(p*1.3,t)*raining*.22*exp(-vd*.04);
 vec3 wn=normalize(gm+vec3(n.x,0.,n.y));NORMAL=normalize((VIEW_MATRIX*vec4(wn,0.)).xyz);
 float me=-VERTEX.z;float bed=ld(SCREEN_UV,INV_PROJECTION_MATRIX);vec2 off=(VIEW_MATRIX*vec4(wn,0.)).xy*.06*clamp(bed-me,0.,3.)/(1.+me*.06);vec2 ru=clamp(SCREEN_UV+off,.002,.998);float rb=ld(ru,INV_PROJECTION_MATRIX);if(rb<me){ru=SCREEN_UV;rb=bed;}
 float col=max(rb-me,0.);float down=max(wp.y-gh(p),0.);col=min(col,down*6.+.3);
 vec3 bg=textureLod(scr,ru,clamp(col*.12,0.,2.5)).rgb;vec3 jung=vec3(.016,.104,.092);float warm=smoothstep(-700.,-950.,p.x);vec3 ab=mix(vec3(.46,.17,.135),vec3(.38,.090,.085),warm);float peat=(1.-warm)*(1.-sea)*smoothstep(1500.,1150.,length(p));ab=mix(ab,vec3(.30,.27,.44),peat);vec3 tr=exp(-col*ab*mix(.75,.5,sea)*mix(1.,1.7,peat)); // meadow rivers run dark over peat
 
 vec3 sc=mix(vec3(.008,.036,.040),jung*.45,warm);sc=mix(sc,vec3(.0075,.0165,.0145),peat);sc=mix(sc,vec3(.004,.030,.046),sea);float day=1.-night*.94;vec3 lit=sc*day*(1.+max(crest,0.)*2.2);
 // screen-space reflections, marched here because the engine's own SSR skips transparent water
 vec3 R=reflect(-VIEW,NORMAL);float hit=0.;vec3 rc=vec3(0.);
 if(ssr>.5&&R.z<.25){float st=.35+me*.018;vec3 q=VERTEX;q+=R*st*h12(FRAGCOORD.xy);for(int i=0;i<30;i++){q+=R*st;st*=1.17;vec4 c=PROJECTION_MATRIX*vec4(q,1.);if(c.w<=0.)break;vec2 u=c.xy/c.w*.5+.5;if(u.x<0.||u.x>1.||u.y<0.||u.y>1.)break;float d=ld(u,INV_PROJECTION_MATRIX);float df=-q.z-d;if(df>0.&&df<st*2.2+.4&&d>me*.5){vec2 ed=smoothstep(vec2(0.),vec2(.12),u)*smoothstep(vec2(0.),vec2(.12),1.-u);hit=ed.x*ed.y*mix(.75,.55,smoothstep(12.,60.,me));rc=textureLod(scr,u,clamp(3.+me*.035,3.,5.)).rgb;rc*=.55+.45*smoothstep(0.,.5,rc.g-rc.r+.5);break;}}}
 float fr=.02+.98*pow(1.-clamp(dot(NORMAL,VIEW),0.,1.),5.);
 // foam: shoreline swash, breaking crests, storm streaks
 float fn=texture(noise_tex,p*.09+wind.xz*t*.02).g;float f2=texture(noise_tex,p*.27-t*.02).g;float cell=1.-min(fn,f2)*1.6;float sw=down+sin(t*.8+texture(noise_tex,p*.01).r*14.)*.16;float foam=smoothstep(1.15,.0,sw)*smoothstep(.15,.75,cell+.45*smoothstep(.4,0.,sw));foam+=smoothstep(.10,.34,crest-.0)*sea*smoothstep(.25,.8,cell)*.95;foam+=smoothstep(.45,.05,rb-me)*.5*smoothstep(.3,.7,cell);foam=clamp(foam,0.,1.)*smoothstep(900.,250.,vd);
 vec3 body=bg*tr*(1.-fr)+lit*(1.-tr);if(!FRONT_FACING){body=bg*vec3(.35,.6,.62);foam*=.3;}
 ALBEDO=mix(vec3(0.),vec3(.82,.88,.9),foam);EMISSION=mix(body,vec3(0.),foam*.85)+rc*hit*fr*(1.-foam);ROUGHNESS=mix(mix(.05,.16,smoothstep(100.,1200.,vd)),.8,foam);SPECULAR=.5*(1.-hit*.95)*(1.-foam*.6);METALLIC=0.;}
