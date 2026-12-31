shader_type spatial;
render_mode cull_back,diffuse_burley;
#include "res://shaders/common.gdshaderinc"
#include "res://shaders/ground.gdshaderinc"
#include "res://shaders/far.gdshaderinc"
#include "res://shaders/street_surface.gdshaderinc"
varying vec3 wp; varying float mor; varying float fsh;
uniform float debug_flat=0.;
void vertex(){ // geometry clipmap: UV2.x = ring cell size, CUSTOM morph near the ring's edge hides the seam
 vec3 w=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;float cs=UV2.x;vec2 ctr=MODEL_MATRIX[3].xz;vec2 a=abs(w.xz-ctr)/(cs*96.);float m=smoothstep(.78,.96,max(a.x,a.y));
 vec2 fr=fract(w.xz/(cs*2.)+.001)*2.;fr=step(.5,fr);vec2 snap=w.xz-fr*cs*m;w.xz=snap;
 w.y=gh(w.xz)-UV2.y*cs*3.;VERTEX=w-MODEL_MATRIX[3].xyz;NORMAL=vec3(0.,1.,0.);wp=w;}
// each layer is read at two sizes: as painted up close, and six times larger further out, where the fine one would only average to a flat colour
void lay(float FAR,int l,vec2 uv,float w,inout vec4 A,inout vec4 N,inout float W){if(w<.004)return;vec4 a,n;
 vec2 u2=mat2(vec2(.139,.093),vec2(-.093,.139))*uv;
 if(FAR>.99){a=texture(atlas_alb,vec3(u2,float(l)));n=texture(atlas_nra,vec3(u2,float(l)));}
 else{a=texture(atlas_alb,vec3(uv,float(l)));n=texture(atlas_nra,vec3(uv,float(l)));if(FAR>.01){a=mix(a,texture(atlas_alb,vec3(u2,float(l))),FAR);n=mix(n,texture(atlas_nra,vec3(u2,float(l))),FAR);}}
 float k=w*(.12+a.a*a.a*1.4);k=pow(k,1.6);A+=a*k;N+=n*k;W+=k;}
void fragment(){
 if(wp.y<-30.&&CAMERA_POSITION_WORLD.y>1.){float k=texture(noise_tex,wp.xz*.0091).r;ALBEDO=vec3(.17,.16,.125)*(.6+.8*k);ROUGHNESS=.95;SPECULAR=.1;fsh=1.;}else // thirty metres of sea on top of it: its shape is enough
 if(away(wp.xz)){ // the wide world. The maps say what colour everything is; the painted layers give it grain
  vec2 p=wp.xz;float dist=length(wp-CAMERA_POSITION_WORLD);float FAR=smoothstep(24.,110.,dist);vec2 cu=lcu(p);vec4 c0=texture(land_c,vec3(cu,0.)),c1=texture(land_c,vec3(cu,1.)),c2=texture(land_c,vec3(cu,2.)),c3=texture(land_c,vec3(cu,3.));c0.rgb*=c0.rgb*.46;c1.rgb*=c1.rgb*.50;c2.rgb*=c2.rgb*.55;c3.rgb*=c3.rgb*.42;
  const float K=1./8192.;float e=max(2.,float(2<<lk(p)));vec3 g=gn(p,e);float n1=texture(noise_tex,p*75.*K).r,n2=texture(noise_tex,p*352.*K).r,n3=texture(noise_tex,p*254.*K+.4).r,n4=texture(noise_tex,p*19.*K+.2).r,n5=texture(noise_tex,p*7.*K).r;float slope=1.-g.y;
  float cl=smoothstep(.13,.30,slope+(n2-.5)*.10+(n4-.5)*.06);float shore_=smoothstep(7.,2.,wp.y+(n3-.5)*4.);float woods=c1.a*smoothstep(.62-c1.a*.55,.80-c1.a*.55,n1*.55+n4*.45+.10*(n5-.5));float veg=c0.a*mix(smoothstep(.72-c0.a*.75,.92-c0.a*.75,n3*.45+n4*.55),1.,smoothstep(.85,1.,c0.a))*(1.-shore_);
  vec3 wy=lway(p);float rw=0.,cob=0.,rut=0.;if(wy.x<15.){float d=wy.x+(n2-.5)*1.7+(n3-.5)*1.1,aa=max(.55,wy.z*.22);rw=smoothstep(2.6+aa,2.6-aa,d)*mix(1.,.8,smoothstep(8.,40.,wy.z));
   float sd=abs(wy.y);if(wy.x>.02&&abs(sd-wy.x)<.7&&dist<160.){float s2=sd+(n4-.5)*.5;rut=smoothstep(.42,.12,abs(s2-.98));rw*=1.-.62*smoothstep(.5,.15,s2)*smoothstep(.42,.60,n3)*c0.a;}
   if(land_v.w>0.){vec2 e=p-land_v.xy;float al=dot(e,vec2(sin(land_v.z),cos(land_v.z))),ac=abs(dot(e,vec2(cos(land_v.z),-sin(land_v.z)))),l=length(e);if(l<land_v.w+44.){rut*=step(land_v.w+3.6,l);cob=max(smoothstep(4.2,3.4,ac+(n2-.5)*1.2)*smoothstep(land_v.w+40.,land_v.w-6.,abs(al)),smoothstep(19.5,18.,l+(n2-.5)*2.4));float yard=smoothstep(.36,.60,n3*.6+n4*.4+.22*smoothstep(26.,12.,ac));if(l<land_v.w+3.6)rw=max(cob,yard*smoothstep(4.,-8.,l-land_v.w+8.+(n4-.5)*34.+(n3-.5)*12.));}}
   veg*=1.-rw;cl*=1.-rw;woods*=1.-smoothstep(16.,6.,wy.x);}
  float wv=woods*veg;vec4 A=vec4(0.),N=vec4(0.);float W=1e-5;float gb=1.-cl;
#define LW(l,s,w) {float w_=(w);if(w_>.01){vec4 a_=texture(atlas_alb,vec3(p*(s)*K,float(l))),n_=texture(atlas_nra,vec3(p*(s)*K,float(l)));if(FAR>.01){a_=mix(a_,texture(atlas_alb,vec3(p.yx*floor((s)*.17)*K,float(l))),FAR);n_=mix(n_,texture(atlas_nra,vec3(p.yx*floor((s)*.17)*K,float(l))),FAR);}vec3 av=textureLod(atlas_alb,vec3(.5,.5,float(l)),12.).rgb;a_.rgb/=max(av,vec3(.01));float k_=pow(w_*(.12+a_.a*a_.a*1.4),1.6);A+=a_*k_;N+=n_*k_;W+=k_;}}
  LW(0,3034.,veg*(1.-wv*.8)*gb) LW(1,2642.,wv*gb) LW(5,2409.,(1.-veg)*(1.-shore_)*gb*smoothstep(.45,.6,n2)*(1.-cob)) if(cob>.01)LW(33,3470.,cob*2.) LW(4,1820.,(1.-cob)*(1.-veg)*gb*max(shore_,1.-smoothstep(.45,.6,n2)))
  if(cl>.01){vec3 bw=pow(abs(g),vec3(4.));bw.y*=.3;bw/=bw.x+bw.y+bw.z;for(int s=0;s<2;s++){float w_=(s==0?bw.x+bw.y*.5:bw.z+bw.y*.5)*cl;if(w_>.02){vec2 u=(s==0?wp.zy:wp.xy)*vec2(700.*K,-700.*K);vec4 a_=texture(atlas_alb,vec3(u,8.)),n_=texture(atlas_nra,vec3(u,8.));if(FAR>.01){a_=mix(a_,texture(atlas_alb,vec3(u*.17,8.)),FAR);n_=mix(n_,texture(atlas_nra,vec3(u*.17,8.)),FAR);}a_.rgb/=max(textureLod(atlas_alb,vec3(.5,.5,8.),12.).rgb,vec3(.01));float k_=pow(w_*(.12+a_.a*a_.a*1.4),1.6);A+=a_*k_;N+=n_*k_;W+=k_;}}}
  A/=W;N/=W;vec3 soil=mix(c1.rgb*(.82+.36*n4),vec3(.50,.42,.30),shore_*.55);vec3 grow=c0.rgb*mix(vec3(.78,.86,.80),vec3(1.20,1.10,.94),smoothstep(.35,.65,n4))*(.84+.32*n2);grow=mix(grow,mix(c1.rgb,c3.rgb,.40)*.62,wv*(1.-smoothstep(300.,1200.,dist)));grow=mix(grow,c3.rgb*(.46+.38*n3)*(.8+.4*n2),wv*smoothstep(300.,1200.,dist));
  soil=mix(soil,mix(c1.rgb,vec3(dot(c1.rgb,vec3(.3,.5,.2))),.25)*(1.12+.30*n1)*(1.-.34*rut),rw*(1.-cob));soil=mix(soil,mix(c2.rgb,vec3(.24,.225,.20),.55)*(.72+.5*n3),cob);vec3 flat_=mix(soil,grow,veg);vec3 rock=c2.rgb*(.72+.56*n4);
  // beds in the rock, level for miles; each its own thickness and tone
  float al=abs(g.x)>abs(g.z)?p.y:p.x;float yy=wp.y*.11+(n5-.5)*5.+(n2-.5)*.5;float li=floor(yy),lf=fract(yy);float r1=h12(vec2(li,7.)),r2=h12(vec2(li,floor(al*.06+r1*9.)));rock*=mix(1.,(.70+.42*r1+.22*r2)*(1.-.40*smoothstep(.16,.0,lf))*(1.+.22*smoothstep(.75,.97,lf)),1.-.6*smoothstep(1500.,6000.,dist));float st=texture(noise_tex,vec2(al*612.*K,wp.y*.007)).r;rock*=mix(1.,.62+.60*st,.7);
  rock=mix(rock,c0.rgb*.62,smoothstep(.55,.75,n2+g.y*.35-.10)*c0.a*.5);
  vec3 alb=mix(flat_,rock,cl);float lum=dot(A.rgb,vec3(.3,.55,.15));alb*=mix(vec3(mix(1.,lum,.85)),A.rgb,.35);vec2 nx=N.xy*2.-1.;float rough=N.b;
  // up close the blades and pebbles take over from paint; further off the ground keeps tussocks and scrub
  float gz=smoothstep(45.,130.,dist);if(gz>.01){vec4 g2=texture(noise_tex,p*2376.*K);float tus=(texture(noise_tex,p*680.*K).g-.42)*1.1+(g2.r-.5)*.9;alb*=mix(1.,clamp(1.+tus*.9,.5,1.6),veg*gz*(1.-cl));nx+=(g2.ba-.5)*1.3*gz*(1.-.7*smoothstep(500.,1800.,dist));}
  float metal=0.;vec3 gs=g;float sn=snowline(wp);if(sn>.01)gs=normalize(vec3(g.x*1.5,g.y,g.z*1.5));weather(wp,gs,1.,A.a,alb,rough,metal,nx,TIME);float sw=max(snowfall,sn)*smoothstep(.55,.85,gs.y);if(sw>.02){vec2 q=p*mat2(vec2(.83,.55),vec2(-.55,.83));alb*=mix(1.,mix(.74,1.10,smoothstep(.36,.62,texture(noise_tex,q*vec2(.0045,.016)).r)),sw);}
  float tide=smoothstep(1.3,.2,wp.y);alb*=mix(1.,.55,tide);rough=mix(rough,.22,tide*.8);float em=0.;if(wp.y<0.){float t=TIME*.045;vec2 c=p*.11;float k=min(texture(noise_tex,c+t).g,texture(noise_tex,c*1.27-t*.8).g);em=pow(clamp(1.-k*1.9,0.,1.),5.)*smoothstep(-9.,-.3,wp.y)*(1.-night)*.5;}
  vec2 lt=llit(p);vec3 wn=normalize(vec3(g.x+nx.x*g.y*.85,g.y,g.z-nx.y*g.y*.85));NORMAL=normalize((VIEW_MATRIX*vec4(wn,0.)).xyz);
  {float mx=max(alb.r,max(alb.g,alb.b))*(1.+em);if(mx>.36)alb*=(.36+.16*(1.-exp(-(mx-.36)/.16)))/mx;}
  ALBEDO=alb*(1.+em);EMISSION=alb*em*.4;ROUGHNESS=rough;METALLIC=0.;AO=mix(1.,N.a,.8)*mix(1.,lt.g,smoothstep(20.,90.,dist));AO_LIGHT_AFFECT=.2;SPECULAR=.4;fsh=mix(1.,far_shadow(p,0.),far_mix(dist));
 }else
 if(wp.x<-3072.){ // the second island. A = ash, fel rock, sinew, basalt ; B = fel, path, paving, lava. Liquids are ground lying at its own level: this makes them move
  vec2 uvm=muv(wp.xz);vec4 ca=texture(cover_a,uvm);vec4 cb=texture(cover_b,uvm);float dist=length(wp-CAMERA_POSITION_WORLD);float FAR=smoothstep(24.,110.,dist);vec4 fl=texture(far_tex,vec3(uvm,4.));vec4 gl=vglow(wp.xz);float kn=gl.a;
  vec3 g=gn(wp.xz,2.);float n2=texture(noise_tex,wp.xz*.043).r;float n3=texture(noise_tex,wp.xz*.031+.4).r;float n4=texture(noise_tex,wp.xz*.0061).r;float slope=1.-g.y;float liq=clamp(cb.r+cb.a,0.,1.);float cl=smoothstep(.085,.20,slope+(n2-.5)*.10)*(1.-liq);
  vec4 A=vec4(0.),N=vec4(0.);float W=1e-5;float base=(1.-cl)*(1.-cb.b)*(1.-liq)*(1.-cb.g*.8);float ck_=smoothstep(.40,.60,n3);
  lay(FAR,40,wp.xz/4.,(ca.r+ca.a*(1.-ck_)*.8+cb.g*1.3)*base+cb.g*.4,A,N,W);lay(FAR,43,wp.xz/5.6,ca.g*base,A,N,W);lay(FAR,44,wp.xz/3.6,ca.b*base,A,N,W);lay(FAR,46,wp.xz/5.4,ca.a*ck_*base+liq*.3,A,N,W);lay(FAR,11,wp.xz/3.4,cb.b,A,N,W);
  if(cl>.01){vec3 bw=pow(abs(g),vec3(4.));bw.y*=.25;bw/=bw.x+bw.y+bw.z;float c2=cl*(1.-cb.b);float kb=smoothstep(.35,.65,kn+(n2-.5)*.3);float stp=mix(1.,smoothstep(.36,.56,slope+(n2-.5)*.16),kb);lay(FAR,46,wp.xz/5.4,c2*kb*(1.-stp),A,N,W);
   if(kb<.99){lay(FAR,43,wp.zy/9.*vec2(1.,-1.),bw.x*c2*(1.-kb),A,N,W);lay(FAR,43,wp.xy/9.*vec2(1.,-1.),bw.z*c2*(1.-kb),A,N,W);}if(kb>.01){lay(FAR,41,wp.zy/11.*vec2(1.,-1.),bw.x*c2*kb*stp,A,N,W);lay(FAR,41,wp.xy/11.*vec2(1.,-1.),bw.z*c2*kb*stp,A,N,W);}lay(FAR,40,wp.xz/4.,bw.y*c2,A,N,W);}
  A/=W;N/=W;vec3 alb=A.rgb;vec2 nx=N.xy*2.-1.;float rough=N.b;vec3 em=vec3(0.);float fire=clamp(kn,0.,1.);vec3 hot=mix(vec3(.30,1.,.07),vec3(1.,.30,.035),smoothstep(.35,.65,fire));
  alb*=mix(vec3(.46,.48,.44),vec3(.42,.36,.36),fire);alb*=.55+.75*n2;alb*=mix(.72,1.22,smoothstep(.35,.65,n4));alb*=mix(vec3(1.),vec3(1.25,1.18,1.08),cb.g*(1.-liq));alb*=mix(vec3(1.),vec3(.42,.40,.44),cb.b);
  float al=abs(g.x)>abs(g.z)?wp.z:wp.x;if(cl>.02){float ly=(wp.y+wp.x*.42-wp.z*.16)*.085+(n2-.5)*.9;float lf=fract(ly);float bl=h12(vec2(floor(ly),3.));alb*=mix(1.,(.70+.55*bl)*(1.-.5*smoothstep(.12,.0,lf)),cl*(1.-fire));float st=texture(noise_tex,vec2(al*.05,wp.y*.008)).r;alb*=mix(1.,.55+.75*st,cl);}
  // splits in the ground let the light out, most where something burns close by
  float near=clamp(max(gl.r,gl.g)*2.6,0.,1.);float pat=smoothstep(.54,.70,texture(noise_tex,wp.xz*.0087+.6).r);float sp=smoothstep(.17,.05,A.a)*(1.-FAR*.75)*(1.-cb.b)*(1.-cb.g)*(1.-ca.r*(1.-cl))*(1.-ca.b);em+=hot*sp*clamp(near*.8+pat*.9,0.,1.)*(2.2+.8*sin(TIME*.7+n4*30.));
  em+=vec3(.55,.09,.05)*ca.b*base*smoothstep(.55,.85,A.a)*.10*(.7+.3*sin(TIME*1.4+n3*20.));
  float led=0.;
  if(liq>.004){vec3 gg=gn(wp.xz,14.);float sl=length(gg.xz);vec2 sw=texture(noise_tex,wp.xz*.0021).ba-.5;vec2 dir=normalize(mix(sw+1e-3,gg.xz,smoothstep(.002,.02,sl)));float v=mix(.35,1.6,smoothstep(.0,.05,sl));float T=TIME*.085;float f0=fract(T),f1=fract(T+.5);float bw=abs(f0-.5)*2.;vec2 p0=wp.xz-dir*v*(f0-.5)*15.,p1=wp.xz-dir*v*(f1-.5)*15.+37.;float edge=liq*(1.-liq)*4.;float far=smoothstep(150.,900.,dist);
   if(cb.a>cb.r){float a1=mix(texture(noise_tex,p0*.019).g*.62+texture(noise_tex,p0*.071).r*.48,texture(noise_tex,p1*.019).g*.62+texture(noise_tex,p1*.071).r*.48,bw);float cr=smoothstep(.455,.575,a1-edge*.10);cr=1.-(1.-cr)*(.55+.45*smoothstep(.60,.30,abs(a1-.46)*9.));float heat=mix(1.-cr,.52,far*.6);vec3 lv=mix(vec3(.75,.045,.004),vec3(1.,.40,.05),smoothstep(.1,.6,heat));lv=mix(lv,vec3(1.,.56,.12),smoothstep(.80,1.,heat));em=mix(em,lv*(.05+heat*heat*1.55)+vec3(1.,.22,.02)*edge*.5,liq);alb=mix(alb,A.rgb*.5,liq);rough=mix(rough,.75,liq);nx*=1.-liq*heat;}
   else{float a1=mix(texture(noise_tex,p0*.013).r,texture(noise_tex,p1*.013).r,bw);float a2=mix(texture(noise_tex,p0*.052+a1*.35).r,texture(noise_tex,p1*.052+a1*.35).r,bw);float rd=smoothstep(.13,.0,abs(a1*.55+a2*.45-.5));float dp=smoothstep(.30,.65,a2);vec3 fc=mix(vec3(.012,.115,.006),vec3(.13,.62,.025),dp);fc+=vec3(.50,1.25,.14)*rd*rd*1.25*(1.-far*.6);fc+=vec3(.42,1.10,.12)*edge*1.1;em=mix(em,fc*.80,liq);alb=mix(alb,vec3(.01,.03,.01),liq);rough=mix(rough,.20,liq);nx=mix(nx,vec2(a2-.5,a1-.5)*.5,liq);}}
  float metal=0.;if(liq<.5)weather(wp,g,.55,A.a,alb,rough,metal,nx,TIME);float tide=smoothstep(1.3,.2,wp.y)*(1.-liq);alb*=mix(1.,.5,tide);rough=mix(rough,.25,tide*.8);
  vec3 wn=normalize(vec3(g.x+nx.x*g.y*.9,g.y,g.z-nx.y*g.y*.9));NORMAL=normalize((VIEW_MATRIX*vec4(wn,0.)).xyz);
  ALBEDO=alb;EMISSION=em+alb*cityglow(wp,wn)*1.9*(1.-liq);ROUGHNESS=rough;METALLIC=0.;AO=mix(1.,N.a,.8)*mix(1.,fl.b,smoothstep(20.,90.,dist));AO_LIGHT_AFFECT=.3;SPECULAR=.4;fsh=mix(1.,far_shadow(wp.xz,0.),far_mix(dist));
 }else{
 vec2 uvm=muv(wp.xz);vec4 ca=texture(cover_a,uvm);vec4 cb=texture(cover_b,uvm);float dist=length(wp-CAMERA_POSITION_WORLD);float FAR=smoothstep(24.,110.,dist);vec4 fl=texture(far_tex,vec3(uvm,4.));float sb=lawn(wp.xz);ca.r=mix(ca.r,max(ca.r,ca.g),sb);ca.g*=1.-sb;
 vec3 g=gn(wp.xz,2.);vec4 nz=texture(noise_tex,wp.xz*.0091);float n2=texture(noise_tex,wp.xz*.043).r;float n3=texture(noise_tex,wp.xz*.031+.4).r;float bare=smoothstep(.56,.74,n3)*(1.-sb)*ca.r;
 float slope=1.-g.y;float cl=smoothstep(.115,.215,slope+(n2-.5)*.11);float city=0.,road=0.;vec4 A=vec4(0.),N=vec4(0.);float W=1e-5;
 vec2 cc=wp.xz-vec2(1180.,330.);float base=(1.-cl)*(1.-cb.b);float cov=max(max(cb.r,cb.g),cb.a);
 float s2=mix(1.,.17,smoothstep(30.,160.,dist)*.0);
 lay(FAR,0,wp.xz/2.7,ca.r*(1.-bare*.75)*base*(1.-cov),A,N,W);lay(FAR,5,wp.xz/3.4,bare*.8*base*(1.-cov),A,N,W);lay(FAR,1,wp.xz/3.1,ca.g*base*(1.-cov),A,N,W);lay(FAR,2,wp.xz/3.3,ca.b*base*(1.-cov),A,N,W);lay(FAR,3,wp.xz/6.,ca.a*base*(1.-cov),A,N,W);
 lay(FAR,4,wp.xz/4.,cb.r*(1.-cb.b)*(1.-cl*.7),A,N,W);lay(FAR,5,wp.xz/3.,cb.g*base*(1.-sb),A,N,W);lay(FAR,19,wp.xz/4.,smoothstep(.40,.46,cb.g)*base*sb*3.,A,N,W);lay(FAR,0,wp.xz/2.7,cb.g*(1.-smoothstep(.40,.46,cb.g))*base*sb*2.,A,N,W);lay(FAR,7,wp.xz/5.,cb.a*(1.-cl*.85),A,N,W);
 if(cl>.01){vec3 bw=pow(abs(g),vec3(4.));bw.y*=.3;bw/=bw.x+bw.y+bw.z;int rl=ca.a>.5?3:(ca.b>.4?9:8);float sc=rl==3?13.:11.;float c2=cl*(1.-cb.b);lay(FAR,rl,wp.zy/sc*vec2(1.,-1.),bw.x*c2,A,N,W);lay(FAR,rl,wp.xy/sc*vec2(1.,-1.),bw.z*c2,A,N,W);}
 vec3 tint=vec3(1.);float em=0.;float led=0.;vec4 st4=vec4(0.);
 if(cb.b>.01){ if(length(cc)<760.&&wp.z>-420.){ // streets are drawn analytically so markings stay razor sharp at any distance
   vec2 q=mod(cc+50.,100.)-50.;vec2 aq=abs(q);float rx=1.-step(8.,aq.x),rz=1.-step(8.,aq.y);road=max(rx,rz);float inter=rx*rz;float x=rx>rz?q.x:q.y;float y=rx>rz?q.y:q.x;float fw=fwidth(x)+.01;
   lay(FAR,road>.5?19:6,wp.xz/(road>.5?5.:3.),cb.b,A,N,W);
   st4=vec4(x,y,inter,fw);tint=vec3(.80,.82,.9);city=1.;
 }else lay(FAR,11,wp.xz/3.4,cb.b,A,N,W);}
 A/=W;N/=W;vec3 alb=A.rgb*tint;vec2 nx=N.xy*2.-1.;float rough=N.b;float metal=0.;
 // straw and olive drifts, matching the grass blades, at landscape scale
 float ve=(ca.r+ca.g*.6+ca.b*.35)*base*(1.-cov);float wild=smoothstep(.40,.66,texture(noise_tex,wp.xz*.0131).r)*(1.-sb);float big=nz.r;
 alb*=mix(vec3(1.),mix(vec3(.80,.86,.70),vec3(1.42,1.20,.86),wild),ve*.9);alb*=mix(vec3(1.),mix(vec3(.80,.84,.86),vec3(1.12,1.04,.92),big),ve*.7);alb*=mix(vec3(1.),vec3(.60,.92,.52),sb*ve);alb*=.80+.38*n2;
 alb*=mix(vec3(1.),vec3(.74,.78,.68),ca.g*base*(1.-cov));alb*=mix(vec3(1.),vec3(.66,.66,.62),cb.g*(1.-cb.b));alb*=mix(1.,.72,bare*base*(1.-cov));
 // the land keeps its grain where the blades and small plants have ended: tussocks, trodden gaps, scrub
 float gz=smoothstep(45.,130.,dist);if(gz>.01&&ve>.02){float g1=texture(noise_tex,wp.xz*.083).g;vec4 g2=texture(noise_tex,wp.xz*.29);float g3=texture(noise_tex,wp.xz*.021+.13).r;float tus=(g1-.42)*1.1+(g2.r-.5)*.9;
  alb*=mix(1.,clamp(1.+tus*1.15,.45,1.75),ve*gz*(1.-sb));nx+=(g2.ba-.5)*1.5*ve*gz*(1.-.6*smoothstep(500.,1400.,dist));
  float scr=smoothstep(.50,.66,g3)*smoothstep(.40,.20,g1)*(1.-sb)*(1.-ca.a);alb=mix(alb,vec3(.040,.047,.021)*(.7+.9*g2.r),scr*gz*.80*max(ve,ca.g*base));}
 // under trees the floor is shaded litter, and from afar the wood closes over it
 float wood=fl.r*smoothstep(120.,900.,dist)*(1.-cb.b)*(1.-snowline(wp));alb=mix(alb,mix(vec3(.060,.062,.028),vec3(.100,.082,.034),n2),wood*.62);
 // cliffs: long strata, dark water stains running down, moss on every ledge
 if(cl>.01){float str=texture(noise_tex,vec2(dot(wp.xz,vec2(.0021,.0017)),wp.y*.021+n2*.05)).r;float bx=smoothstep(.35,.65,abs(g.x)/(abs(g.x)+abs(g.z)+1e-4));
  vec2 q0=vec2(wp.z,wp.y),q1=vec2(wp.x,wp.y);float st=mix(texture(noise_tex,q1*vec2(.082,.007)+n2*.02).r,texture(noise_tex,q0*vec2(.082,.007)+n2*.02).r,bx);float jt=mix(texture(noise_tex,q1*vec2(.024,.0045)+n2*.03).g,texture(noise_tex,q0*vec2(.024,.0045)+n2*.03).g,bx);float bd=mix(texture(noise_tex,q1*vec2(.004,.034)+n2*.04).g,texture(noise_tex,q0*vec2(.004,.034)+n2*.04).g,bx);
  float crk=max(smoothstep(.10,.0,abs(jt-.5)),smoothstep(.13,.0,abs(bd-.5)))*smoothstep(.35,.6,n3);float rk=cl*(1.-cb.b)*(1.-cb.a);alb*=mix(1.,(.50+.58*str)*(1.-mix(.26,.36,ca.a)*smoothstep(.52,.66,st)*smoothstep(.24,.56,slope)*smoothstep(.36,.58,texture(noise_tex,wp.xz*.0063+wp.y*.002).g))*(1.-.45*crk),rk);alb=mix(alb,vec3(dot(alb,vec3(.3,.6,.1)))*vec3(.96,.98,1.),rk*.35*(1.-ca.a));nx+=vec2(jt-.5,(bd-.5)*2.)*rk*1.3;
  // bedded rock: uneven courses, joints that never line up, each block its own tone, a lit lip and a dark seam under it
  float gr=rk*(1.-ca.a)*(1.-.85*smoothstep(500.,1900.,dist));if(gr>.02){float al=abs(g.x)>abs(g.z)?wp.z:wp.x;float ly=wp.y*.27+(texture(noise_tex,wp.xz*.0047).r-.5)*7.+(n2-.5)*.55;float li=floor(ly);float lf=fract(ly);vec2 r1=h22(vec2(li,li*.37+3.));float ja=al*mix(.075,.19,r1.x)+r1.y*9.+(n3-.5)*.7;vec2 r2=h22(vec2(li,floor(ja)));float jf=fract(ja);
   float br=smoothstep(.30,.52,n3+.12*r2.y);float nf=1.-FAR*.55;float seam=max(smoothstep(.13,.0,lf),smoothstep(.060,.0,min(jf,1.-jf))*step(.3,r2.y));alb*=mix(1.,(.74+.46*r2.x)*(1.-.58*seam*nf)*(1.+.22*smoothstep(.80,.97,lf)),gr*br);led=(smoothstep(.55,1.,lf)-.8*smoothstep(.30,.0,lf))*gr*br*nf;nx.x+=(r2.x-.5)*.55*gr*br;}
  if(ca.a>.02){ // painted beds: cream, ochre, rust and maroon, level across the whole basin
   float yy=wp.y+(texture(noise_tex,wp.xz*.0016).r-.5)*9.+(n2-.5)*1.2+dot(wp.xz,vec2(.010,-.006));float b1=texture(noise_tex,vec2(.37,yy*.0065)).r,b2=texture(noise_tex,vec2(.71,yy*.024)).g;vec3 pb=mix(vec3(.62,.44,.40),vec3(1.05,.92,.84),smoothstep(.40,.50,b1));pb=mix(pb,vec3(1.30,1.62,1.85),smoothstep(.52,.57,b1)*.85);pb=mix(pb,vec3(.50,.38,.40),smoothstep(.53,.58,b2)*.65);alb*=mix(vec3(1.),pb,rk*ca.a);}
  float mo=smoothstep(.55,.75,n2+g.y*.35-.10)*cl*(1.-ca.a)*(1.-cb.a)*(1.-cb.b);alb=mix(alb,vec3(.052,.060,.028)*(.7+.6*n2),mo*.62);}
 // high rock is dark and bare; from afar snow lies by the lie of the whole face, not by every gully in it
 float alp=snowline(wp);vec3 gs=g;if(alp>.01){alb*=mix(1.,.40,alp*cl);float fa=alp*smoothstep(80.,500.,dist);float wide=clamp(dist*.016,11.,70.);if(away(wp.xz)){float c2=float(2<<lk(wp.xz));wide=c2*max(1.,round(wide/c2));}vec3 broad=gn(wp.xz,11.);if(wide>12.)broad=normalize(broad*.45+gn(wp.xz,wide)*.9);gs=mix(g,broad,fa*mix(.78,.94,smoothstep(700.,2500.,dist)));gs=normalize(gs*vec3(1.+.50*fa,1.,1.+.50*fa));}
 float ex=1.;vec3 rdn=g,rdl=vec3(0.);
 if(road>.5){street_surface(wp.xz,st4.x,st4.y,st4.z,dist,st4.w,alb,rough,rdn,rdl);float s=smoothstep(.15,.6,snowfall*smoothstep(.42,.72,1.+(n3-.5)*.35));alb=mix(alb,mix(vec3(.32,.39,.50),vec3(.54,.60,.68),n3),s);rough=mix(rough,.72,s);rdn=mix(rdn,g,s*.75);rdl*=1.-s;}
 else weather(wp,gs,ex,A.a,alb,rough,metal,nx,TIME);
 // wind-carved ridges and glitter on settled snow
 float sw=max(snowfall,snowline(wp))*smoothstep(.55,.85,gs.y);if(sw>.02){vec2 q=wp.xz*mat2(vec2(.83,.55),vec2(-.55,.83));q.y+=2.2*sin(q.x*.09);vec2 e=vec2(.004,0.);vec2 u=q*vec2(.012,.055);float f1=1.-smoothstep(60.,420.,dist);
  float r0=texture(noise_tex,u).r,rx=texture(noise_tex,u+e).r,ry=texture(noise_tex,u+e.yx).r;vec2 rd=vec2(rx-r0,(ry-r0)*3.2)*15.;rd=rd*mat2(vec2(.83,-.55),vec2(.55,.83));nx+=vec2(-rd.x,rd.y)*sw*f1;alb*=mix(1.,.80+.40*r0,sw*f1);
  float bl=texture(noise_tex,q*vec2(.0045,.016)).r;alb*=mix(1.,mix(.66,1.12,smoothstep(.36,.62,bl)),sw); // long wind-packed drifts
  if(dist<70.){vec2 v=q*vec2(.11,.42);float w0=texture(noise_tex,v).g,wx=texture(noise_tex,v+e*2.).g,wy=texture(noise_tex,v+e.yx*2.).g;float fn=sw*(1.-dist/70.);vec2 rr=vec2(wx-w0,(wy-w0)*2.4)*mat2(vec2(.83,-.55),vec2(.55,.83));nx+=vec2(-rr.x,rr.y)*2.6*fn;alb*=mix(1.,.82+.36*w0,fn);} // scoured crust underfoot
  if(dist<18.){vec2 gp=wp.xz*70.;vec2 gc=floor(gp);vec2 gr=h22(gc);float gl=step(.988,gr.x)*smoothstep(.5,.15,length(gp-gc-.5))*step(.72,fract(gr.y+dot(normalize(CAMERA_POSITION_WORLD-wp),vec3(7.,5.,9.))));alb+=gl*sw*(1.-dist/18.)*1.1;}}
 // wet sand near the tide line
 float tide=smoothstep(1.3,.2,wp.y)*(1.-cb.b);alb*=mix(1.,.55,tide);rough=mix(rough,.22,tide*.8);
 // caustics under shallow water
 if(wp.y<0.){float t=TIME*.045;vec2 c=wp.xz*.11;float k=min(texture(noise_tex,c+t).g,texture(noise_tex,c*1.27-t*.8).g);em=pow(clamp(1.-k*1.9,0.,1.),5.)*smoothstep(-9.,-.3,wp.y)*(1.-night)*.5;}
 vec3 wn=normalize(vec3(g.x*1.+nx.x*g.y*.85,g.y+led*.55,g.z-nx.y*g.y*.85));if(road>.5)wn=rdn;NORMAL=normalize((VIEW_MATRIX*vec4(wn,0.)).xyz);
 {float mx=max(alb.r,max(alb.g,alb.b));if(mx>.46)alb*=(.46+.20*(1.-exp(-(mx-.46)/.20)))/mx;} // salt and snow keep their shapes in full sun
 ALBEDO=alb*(1.+em);EMISSION=alb*em*.4+alb*cityglow(wp,wn)*mix(1.2,.8,road)+rdl;ROUGHNESS=max(rough,road*.42);METALLIC=0.;
 AO=mix(1.,N.a,.8)*mix(1.,fl.b,smoothstep(20.,90.,dist));AO_LIGHT_AFFECT=.2;SPECULAR=.4;fsh=mix(1.,far_shadow(wp.xz,0.),far_mix(dist));}}
void light(){float a=ATTENUATION*(LIGHT_IS_DIRECTIONAL?fsh:1.);float nl=clamp(dot(NORMAL,LIGHT),0.,1.);DIFFUSE_LIGHT+=LIGHT_COLOR*(nl*a/PI);{vec3 h=normalize(LIGHT+VIEW);float r=ROUGHNESS*ROUGHNESS;float nh=clamp(dot(NORMAL,h),0.,1.);float q=nh*nh*(r*r-1.)+1.;float g=r*r/(PI*q*q);float lh=clamp(dot(LIGHT,h),0.,1.);SPECULAR_LIGHT+=LIGHT_COLOR*(a*nl*.04*g*.25/max(lh*lh*(r+.5),.05)*SPECULAR_AMOUNT);}}
