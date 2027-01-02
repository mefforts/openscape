shader_type spatial;
render_mode cull_back,diffuse_burley;
#include "res://shaders/common.gdshaderinc"
// The inside of a cave (tools/caves.py), and the rock round its mouth. COLOR: r = daylight that gets there, g = floor, b = what glows or grows, a = how open the spot is
uniform ivec4 lay=ivec4(8,48,9,49); // wall, floor, the wall's second stone, what grows on it
uniform vec3 tw : source_color=vec3(.6); uniform vec3 tw2 : source_color=vec3(.5); uniform vec3 tf : source_color=vec3(.5);
uniform vec3 tout : source_color=vec3(.55); // the rock where it has come out into the open
uniform vec3 fill : source_color=vec3(.1,.12,.16); // the light that is left when no light is left
uniform vec4 beds=vec4(.4,.5,0.,0.); // layers in the rock: how many a metre, how strong, how much broken into blocks, how wet
uniform vec4 pool=vec4(0.,-1e5,0.,1.); // where there is fire: its middle and how wide
uniform int look=0; // 0 way, 1 slot, 2 well, 3 kiln, 4 gullet; the wide world's are as one of these
uniform vec4 stars=vec4(74.,86.,-1130.,-960.); uniform vec4 starmid=vec4(84.,-1036.,60.,78.); // where the roof has stars: from what height, and between which z; where their light falls
global uniform vec4 far_amb; global uniform vec4 far_col; // the light of the sky and of the sun (env.gd)
varying vec3 wp; varying vec3 wn;
void vertex(){wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;wn=NORMAL;}
vec3 h33_(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.xxy+p.yxx)*p.zyx);}
vec4 blocks(vec3 q){vec3 b=floor(q-.5);float d1=9.,d2=9.;vec3 id=vec3(0.);for(int i=0;i<8;i++){vec3 c=b+vec3(float(i&1),float((i>>1)&1),float((i>>2)&1));vec3 h=h33_(c);vec3 r=c+.5+(h-.5)*.72-q;float d=dot(r,r);if(d<d1){d2=d1;d1=d;id=h;}else if(d<d2)d2=d;}return vec4(h33_(id*91.7)*2.-1.,sqrt(d2)-sqrt(d1));}
float n1_(vec2 p){return texture(noise_tex,p).r;}
float tn(vec3 p,vec3 b,float s,float o){float r=0.;if(b.x>.02)r+=texture(noise_tex,p.zy*s+o).r*b.x;if(b.y>.02)r+=texture(noise_tex,p.xz*s+o+.3).r*b.y;if(b.z>.02)r+=texture(noise_tex,p.xy*s+o+.6).r*b.z;return r;} // noise from three sides, so that it is stretched on none
// one painted layer from three sides. nr = how the surface is turned by it, in the world
void tri(int l,vec3 p,vec3 bw,float s,out vec4 a,out vec3 nr,out vec2 ra){a=vec4(0.);nr=vec3(0.);ra=vec2(0.);float fl=float(l);
 if(bw.x>.02){vec2 u=vec2(p.z,-p.y)*s;vec4 c=texture(atlas_alb,vec3(u,fl)),n=texture(atlas_nra,vec3(u,fl));a+=c*bw.x;vec2 t=n.xy*2.-1.;nr+=vec3(0.,-t.y,t.x)*bw.x;ra+=n.ba*bw.x;}
 if(bw.y>.02){vec2 u=p.xz*s;vec4 c=texture(atlas_alb,vec3(u,fl)),n=texture(atlas_nra,vec3(u,fl));a+=c*bw.y;vec2 t=n.xy*2.-1.;nr+=vec3(t.x,0.,t.y)*bw.y;ra+=n.ba*bw.y;}
 if(bw.z>.02){vec2 u=vec2(p.x,-p.y)*s;vec4 c=texture(atlas_alb,vec3(u,fl)),n=texture(atlas_nra,vec3(u,fl));a+=c*bw.z;vec2 t=n.xy*2.-1.;nr+=vec3(t.x,-t.y,0.)*bw.z;ra+=n.ba*bw.z;}}
void fragment(){
 vec3 N=normalize(wn);float day=clamp(COLOR.r,0.,1.),flo=clamp(COLOR.g,0.,1.),gl=clamp(COLOR.b,0.,1.),ao=clamp(COLOR.a,0.,1.);float dist=length(wp-CAMERA_POSITION_WORLD);vec3 p=wp;
 vec3 bw=pow(abs(N),vec3(5.));bw/=bw.x+bw.y+bw.z;vec3 bs=pow(abs(N),vec3(2.));bs/=bs.x+bs.y+bs.z;float a1=tn(p,bs,.017,0.),a2=tn(p,bs,.067,.3),a3=tn(p,bs,.19,.6);vec3 nr,nr2;vec2 ra,ra2;vec4 a,a_;
 // the wall: two stones, in beds
 float q=p.y*beds.x+(a1-.5)*2.4+(a2-.5)*.9;float bed=n1_(vec2(q*.137,.37+floor(q)*.0913));float ln=smoothstep(.46,.58,bed);
 tri(lay.x,p,bw,.30,a,nr,ra);vec3 rock=a.rgb*mix(tw,tw2,ln*beds.y+(a1-.5)*.5);
 float f=fract(q);rock*=1.-.30*beds.y*smoothstep(.10,.0,min(f,1.-f))*(1.-flo);rock*=.78+.44*a2;
 if(dist<26.){vec4 c;vec3 n2;vec2 r2;tri(lay.z,p+7.,bw,.92,c,n2,r2);float k=1.-smoothstep(10.,26.,dist);rock*=mix(1.,.62+.76*c.a,k);nr+=n2*.55*k;}
 if(beds.z>0.){vec3 w=p+vec3(a2-.5,a3-.5,a1-.5)*2.4;vec4 k1=blocks(w*vec3(.33,.55,.33));nr+=k1.xyz*.34*beds.z*(1.-flo);float cw=max(.05,dist*.0016);rock*=1.-.42*beds.z*smoothstep(cw,0.,k1.w)*(1.-flo)*smoothstep(90.,40.,dist);
  if(dist<45.){vec4 k2=blocks(w*vec3(1.1,1.7,1.1)+k1.xyz*3.);float s=(1.-smoothstep(20.,45.,dist))*beds.z*(1.-flo);nr+=k2.xyz*.22*s;rock*=1.-.28*s*smoothstep(.06,0.,k2.w);}}
 // the floor: what has come down and been walked flat
 tri(lay.y,p,bw,.27,a_,nr2,ra2);{vec4 b_;vec3 n_;vec2 r_;vec3 pr=vec3(p.x*.74-p.z*.67,p.y,p.x*.67+p.z*.74)*.37;tri(lay.y,pr,bw,.27,b_,n_,r_);float m=smoothstep(.35,.65,a2);a_=mix(a_,b_,m);nr2=mix(nr2,vec3(n_.x*.74+n_.z*.67,n_.y,-n_.x*.67+n_.z*.74),m);}float fk=smoothstep(.25,.75,flo+(a_.a-a.a)*.5+(a3-.5)*.4);vec3 alb=mix(rock,a_.rgb*tf*(.75+.5*a1),fk);nr=mix(nr,nr2*.9,fk);ra=mix(ra,ra2,fk);
 float rough=ra.x;vec3 em=vec3(0.);float wet=beds.w*smoothstep(.42,.66,a1*.6+a2*.4)*(1.-day*.7);float spec=.4;
 if(look==0){ // stone, and then blue ice; and over the lake, the stars
  float ic=smoothstep(.35,.65,gl+(a2-.5)*.5)*(1.-fk*.55)*(1.-smoothstep(.66,.90,day+(a3-.5)*.25));if(ic>.01){vec3 V=normalize(CAMERA_POSITION_WORLD-wp);float rim=pow(clamp(1.-abs(dot(N,V)),0.,1.),2.);float c1=tn(p,bs,.053,.1),c2=tn(p*vec3(1.,.45,1.),bs,.21,.4);float cr=smoothstep(.035,.0,abs(c2-.5))*.7;
   vec4 ib=blocks(p*vec3(.21,.26,.21)+vec3(a2,a3,a1)*.9),ic2=blocks(p*vec3(.8,.9,.8)+ib.xyz*2.);float fac=.5+.5*ib.y;float deep_=clamp(.20+fac*.34+(c1-.5)*.9+rim*.45,0.,1.);float seam=smoothstep(max(.045,dist*.0016),.0,ib.w);
   vec3 ia=mix(vec3(.020,.085,.17),vec3(.34,.58,.72),deep_*deep_)+seam*vec3(.10,.16,.18)+cr*vec3(.05,.10,.12);alb=mix(alb,ia,ic);rough=mix(rough,.07+.16*c1,ic);nr=mix(nr,nr*.12+ib.xyz*.30+ic2.xyz*.10,ic);em+=ic*mix(vec3(.002,.014,.034),vec3(.018,.125,.20),deep_*deep_*(.6+.4*ic2.x))*(.25+.75*ao);}
  alb=mix(alb,vec3(.50,.57,.66)*(.7+.5*a2),smoothstep(.6,.95,gl)*fk*smoothstep(.40,.60,a1)); // rime underfoot
 }
 if(look==1){float fq=q*6.283;float s=sin(fq*1.7)*.5+.5;float l2=sin(fq*5.+a3*5.)*.5+.5,lf=smoothstep(34.,8.,dist)*(1.-fk);alb*=1.-.10*l2*lf;nr.y+=cos(fq*5.+a3*5.)*.10*lf;alb*=mix(vec3(1.),mix(vec3(.80,.60,.58),vec3(1.16,1.08,.96),s*.5+a2*.8),.6*(1.-fk));} // painted beds, and the light that goes from wall to wall and comes down red
 if(look==2){float m=smoothstep(.34,.62,a2*.6+a1*.5+N.y*.34-.05)*smoothstep(.04,.34,day)*(1.-.35*fk);vec4 mo;vec3 mn;vec2 mr;tri(lay.w,p,bw,.42,mo,mn,mr);{vec4 m2;vec3 n2;vec2 r2;tri(lay.w,vec3(p.x*.8-p.z*.6,p.y,p.x*.6+p.z*.8),bw,.117,m2,n2,r2);float k=.25+.6*smoothstep(8.,40.,dist);mo=mix(mo,m2,k);mn*=1.-k;}m*=1.-.75*smoothstep(.8,1.,day);{alb=mix(alb,mo.rgb*vec3(.72,.85,.48),m);nr=mix(nr,mn,m);rough=mix(rough,.95,m);}}
 if(look==3){float k=blocks(p*vec3(.55,.55,.55)+vec3(a2-.5)*1.3).w;float h=gl*smoothstep(.10+.05*a1,.0,k)*(.5+.5*sin(TIME*.7+a1*19.+p.y*.4));em+=vec3(4.5,.95,.10)*h*h+vec3(.55,.10,.01)*gl*gl*.14;alb*=mix(1.,.45,gl);}
 if(look==3&&pool.y>-1e4){vec3 d=pool.xyz+vec3(0.,1.,0.)-wp;float l=max(length(d)-pool.w*.5,1.);em+=alb*vec3(1.,.27,.05)*9./(1.+l*l*.006)*(.25+.75*max(dot(N,normalize(d)),0.))*ao*(.9+.1*sin(TIME*1.3+wp.x*.1));}
 if(look==4){vec3 t1=normalize(cross(N,vec3(.31,.2,.93))),t2=cross(N,t1);float v0=tn(p,bs,.037,.1),v=abs(v0-.5)/max(length(vec2(tn(p+t1*.5,bs,.037,.1),tn(p+t2*.5,bs,.037,.1))-v0)*2.,.012);float pu=.55+.45*sin(TIME*1.1-(p.z+p.y)*.12);float ve=smoothstep(.05+.10*a3+dist*.0012,.0,v)*(1.-fk)*(1.-day);em+=vec3(.12,.80,.05)*ve*(.2+.9*pu);alb=mix(alb,alb*vec3(1.1,.62,.55),.6*(1.-fk));wet=max(wet,.55*(1.-day));}
 alb*=mix(1.,.55,wet);rough=mix(rough,.16,wet*.85);
 vec3 n=normalize(N+nr*(1.-wet*.35));
 alb*=mix(vec3(.55,.52,.52),vec3(1.),smoothstep(.10,.60,ao));{float mx=max(alb.r,max(alb.g,alb.b));if(mx>.40)alb*=(.40+.18*(1.-exp(-(mx-.40)/.18)))/mx;}
 if(look==0&&N.y<.25&&gl<.4){ // threads of light on the roof of the great room, every one of them alive
  float hi=smoothstep(stars.x,stars.y,wp.y)*smoothstep(.25,-.35,N.y)*(1.-smoothstep(.03,.30,day))*step(wp.z,stars.w)*step(stars.z,wp.z);if(hi>.01){vec2 w=bw.y>max(bw.x,bw.z)?wp.xz:bw.x>bw.z?wp.zy+31.:wp.xy+77.;for(int i=0;i<3;i++){float s=i==0?.62:i==1?1.25:2.3;vec2 c=floor(w*s);vec2 r=h22(c+float(i)*17.);float dn=smoothstep(.34,.62,n1_(c/s*.017+.2)*.7+n1_(c/s*.05)*.3);float d=length(fract(w*s)-.2-r*.6)/s;float sz=max(.030+.085*r.x*r.x,dist*.00095);
    float tw_=.65+.35*sin(TIME*(.6+r.x*1.3)+r.y*40.);em+=mix(vec3(.10,.75,1.5),vec3(.35,1.5,1.25),r.y)*step(r.x*1.5+.08,dn)*smoothstep(sz,sz*.25,d)*tw_*hi*(i==0?4.5:i==1?2.6:1.5);}em+=vec3(.006,.035,.060)*hi*smoothstep(.3,.7,n1_(wp.xz*.017+.2));}}
 if(look==0)em+=alb*vec3(.030,.125,.17)*(.35+.65*max(n.y,0.))*ao*(1.-smoothstep(.05,.5,day))*(1.-smoothstep(starmid.z,starmid.w,length(wp.xz-starmid.xy))); // what the stars of the great room give
 float out_=smoothstep(.75,1.,day);{vec3 o_=dot(alb,vec3(.35,.45,.2))*tout*2.6;alb=mix(alb,o_*min(1.,.34/max(max(o_.r,max(o_.g,o_.b)),.001)),out_*.9);}if(out_>.01){float me=0.;vec2 nx=vec2(0.);weather(wp,N,out_*smoothstep(.3,.6,ao),a.a,alb,rough,me,nx,TIME);}
ALBEDO=alb;ROUGHNESS=clamp(rough,.05,1.);SPECULAR=spec*mix(.25,1.,day);AO=ao*mix(ra.y,1.,.3)*mix(.06,1.,day*day*.6+day*.4);AO_LIGHT_AFFECT=.25;
 vec3 sky_=far_amb.rgb*pow(day,1.25)*(1.-out_)*(.6+.4*n.y)*4.5;if(look==1)sky_=(sky_*.30+far_col.rgb*vec3(.38,.25,.17)*(.12+day)*(1.-out_)*(.55+.45*n.y));
 EMISSION=em+alb*ao*(.35+.65*ao)*sky_+alb*ao*fill*(1.-.7*day)*(.70+.55*n.y)+alb*cityglow(wp,n)*ao*out_;
 NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz);
}
