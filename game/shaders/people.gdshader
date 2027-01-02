shader_type spatial;
// Townsfolk. The whole of a person's life is worked out here: where on the path they are, which foot is forward, who they are looking at.
// The instance transform is not a transform. basis x = (path row or -1, path length, metres already walked), y = (speed, how far off the path's middle, size), z = (pose, facing, seed); origin = where someone who is not walking stands.
// INSTANCE_CUSTOM = main cloth, second cloth, hair, skin, each colour packed into one number. CUSTOM0 = joint, joint, weight of the first, which of the four dyes
render_mode skip_vertex_transform,cull_back,diffuse_burley;
#include "res://shaders/common.gdshaderinc"
#include "res://shaders/cel.gdshaderinc"
uniform sampler2D paths:filter_nearest,repeat_disable;uniform sampler2D guests:filter_nearest,repeat_disable;uniform float clock=0.;uniform vec4 band=vec4(-2.,-1.,1e4,1.1e4);/* metres: comes in from x to y, goes out from z to w */uniform float share=1.;/* how many are out: whoever's seed is higher has gone home */uniform bool always=false;uniform vec2 arms=vec2(1.,1.);
varying flat float layer;varying vec3 wp;varying vec3 wn;varying vec3 col;varying flat float skin_;varying flat float edge;varying flat vec2 show_;
const float METAL[48]={0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,.0,.92,.12,0.,.95,0.,0.,0.,0.,.15,.6,0.,0.,0.,0.,0.,0.,0.,.35,0.,0.,0.,0.,0.,0.,.70,0.,0.};
const vec3 PIV[13]={vec3(0.,.98,0.),vec3(0.,1.12,0.),vec3(0.,1.46,-.005),vec3(-.18,1.40,0.),vec3(-.225,1.155,0.),vec3(.18,1.40,0.),vec3(.225,1.155,0.),vec3(-.092,.94,0.),vec3(-.098,.51,0.),vec3(-.10,.085,.01),vec3(.092,.94,0.),vec3(.098,.51,0.),vec3(.10,.085,.01)};
const int UP[13]={-1,0,1,1,3,1,5,0,7,8,0,10,11};
vec3 unpack(float v){return pow(vec3(mod(floor(v/65536.),256.),mod(floor(v/256.),256.),mod(v,256.))/255.,vec3(2.2));}
mat3 rot(vec3 e){vec3 s=sin(e),c=cos(e);return mat3(vec3(c.y,0.,-s.y),vec3(0.,1.,0.),vec3(s.y,0.,c.y))*mat3(vec3(1.,0.,0.),vec3(0.,c.x,s.x),vec3(0.,-s.x,c.x))*mat3(vec3(c.z,s.z,0.),vec3(-s.z,c.z,0.),vec3(0.,0.,1.));}
float hs(float n){return fract(sin(n*12.9898)*43758.5453);}
float wob(float t,float s){return sin(t+s*6.28)*.6+sin(t*.43+s*17.)*.4;}
vec4 step_(int i,int row){return row>=100000?texelFetch(guests,ivec2(i,row-100000),0):texelFetch(paths,ivec2(i,row),0);} // rows from 100000 are the towns of the wide world
void vertex(){
 vec3 b0=MODEL_MATRIX[0].xyz,b1=MODEL_MATRIX[1].xyz,b2=MODEL_MATRIX[2].xyz,pos=MODEL_MATRIX[3].xyz;float sz=b1.z,seed=b2.z;int pose=int(b2.x+.5);vec2 f=vec2(-sin(b2.y),-cos(b2.y));vec3 eye=MAIN_CAM_INV_VIEW_MATRIX[3].xyz;
 float went=0.;bool walks=b0.x>-.5;
 if(walks){went=b0.z+b1.x*clock;int row=int(b0.x+.5);float n=float(row>=100000?textureSize(guests,0).x:textureSize(paths,0).x);float u=fract(went/b0.y)*n;float i=floor(u);float k=u-i;vec3 p0=step_(int(mod(i-1.+n,n)),row).xyz,p1=step_(int(i),row).xyz,p2=step_(int(mod(i+1.,n)),row).xyz,p3=step_(int(mod(i+2.,n)),row).xyz;
  pos=mix(p1,p2,k);f=normalize(mix(p2.xz-p0.xz,p3.xz-p1.xz,k)+1e-5)*(b1.x<0.?-1.:1.);pos.xz+=vec2(-f.y,f.x)*b1.y;}
 vec2 rt=vec2(-f.y,f.x);vec3 to=player_pos-pos;float d=length(to.xz);float same=step(abs(to.y),2.5);
 if(walks){float side=dot(to.xz,rt);pos.xz-=rt*(side/(abs(side)+.12))*.85*smoothstep(1.9,.55,d)*same;} // give way
 else if(pose!=3&&pose!=6)pos.xz-=to.xz/max(d,.05)*.55*smoothstep(1.1,.2,d)*same;
 float ed=distance(pos,eye);
 bool dark=IN_SHADOW_PASS;float from=dark?-2.:band.x; // the simple figure throws the shadow for the full one as well
 show_=vec2(dark?1.:smoothstep(band.x,band.y,ed),1.-smoothstep(band.z,band.w,ed));if(!always&&pose!=6)show_.y=min(show_.y,1.-smoothstep(share,share+.05,seed));
 if(ed<from||ed>=band.w||show_.y<=0.){VERTEX=vec3(0.,0.,1e6);NORMAL=vec3(0.,0.,1.);}
 else{
  float t=clock+seed*31.;vec3 J[13];for(int i=0;i<13;i++)J[i]=vec3(0.);vec3 lift=vec3(0.);float br=sin(t*1.6);
  float ph=went*4.19/sz*(b1.x<0.?-1.:1.)+seed*6.28;float a=sin(ph),c=cos(ph);
  J[3].z=-.10;J[5].z=.10;J[4].z=.06;J[6].z=-.06; // arms off the ribs, as if they had some weight to them
  if(walks){float g=clamp(abs(b1.x)/1.25,.6,1.25);lift.y=(abs(c)*.034-.022)*g;lift.x=a*.012;J[0]=vec3(-.035*g,a*.09*g,c*.025*g);J[1]=vec3(-.02+br*.01,-a*.17*g,-c*.03*g);J[2]=vec3(.05,a*.08*g+wob(t*.31,seed)*.28*step(.4,hs(seed+3.)),0.);
   J[7].x=a*.43*g+.05;J[8].x=-(.08+max(c,0.)*.92*g+.12*max(a,0.));J[9].x=max(a,0.)*.24-max(-c,0.)*.10+max(c,0.)*-.22;J[10].x=-a*.43*g+.05;J[11].x=-(.08+max(-c,0.)*.92*g+.12*max(-a,0.));J[12].x=max(-a,0.)*.24-max(c,0.)*.10+max(-c,0.)*-.22;
   J[3].x=-a*.42*g*arms.x;J[5].x=a*.42*g*arms.y;J[4].x=(.20+.22*max(-a,0.)*g)*max(arms.x,.25);J[6].x=(.20+.22*max(a,0.)*g)*max(arms.y,.0);
   if(hs(seed+9.)<.16&&arms.y>.9){J[5].x=.42;J[6].x=1.72;J[5].z=-.02;J[2].x=-.34;J[2].y=0.;}} // reading something as they go
  else{float sw=wob(t*.42,seed);lift.x=sw*.022;J[0]=vec3(0.,sw*.05,sw*.030);J[1]=vec3(br*.012,wob(t*.33,seed+.3)*.09,-sw*.035);J[2]=vec3(-.02+wob(t*.5,seed+.6)*.06,wob(t*.27,seed+.1)*.55,0.);float cs=hs(seed+5.)<.5?-1.:1.;J[0]+=vec3(-.02,cs*.10,cs*.045);J[1]+=vec3(.045,-cs*.10,-cs*.075);J[2].z=cs*.035;lift.x-=cs*.018;lift.y=-.012;bool lf=cs>0.;J[7]=vec3(lf?.12:.0,lf?.30:.06,-sw*.03-(lf?.095:.055)-cs*.045);J[10]=vec3(lf?.0:.12,lf?-.06:-.30,-sw*.03+(lf?.055:.095)-cs*.045);J[8].x=-(lf?.20:.03)-.10*max(sw,0.);J[11].x=-(lf?.03:.20)-.10*max(-sw,0.);J[9]=vec3(lf?.08:.03,0.,.06);J[12]=vec3(lf?.03:.08,0.,-.06);J[3].x=-.03+br*.015;J[5].x=-.03+br*.015;J[3].z-=.02;J[5].z+=.02;J[4].x=(.36+.10*hs(seed+6.))*arms.x;J[6].x=(.36+.10*hs(seed+8.))*arms.y;if(pose==1&&hs(seed+11.)<.35&&min(arms.x,arms.y)>.9){float hd=cs;if(hd>0.){J[5]=vec3(-.42,0.,.62);J[6]=vec3(.35,.0,-1.62);}else{J[3]=vec3(-.42,0.,-.62);J[4]=vec3(.35,0.,1.62);}}
   if(pose==2){float go=smoothstep(.0,.5,sin(t*.37+seed*9.));float w1=sin(t*2.7)*.5+sin(t*4.3+1.)*.3,w2=sin(t*2.2+2.)*.5+sin(t*3.7)*.3;J[2].y=wob(t*.27,seed)*.16;J[2].x=sin(t*2.1)*.05*go;J[5].x=mix(J[5].x,.34+.16*w1,go*arms.y);J[6].x=mix(J[6].x,1.15+.38*w2,go*arms.y);J[6].y=.35*w1*go*arms.y;J[3].x=mix(J[3].x,.30+.14*w2,go*arms.x*.8);J[4].x=mix(J[4].x,1.05+.34*w1,go*arms.x*.8);}
   if(pose==3){lift.y=-.40;J[0]=vec3(.05,0.,0.);J[1]=vec3(-.05+br*.012,wob(t*.21,seed)*.10,0.);J[7]=vec3(1.50,0.,-.09);J[10]=vec3(1.50,0.,.09);J[8].x=-1.46-.12*hs(seed+1.);J[11].x=-1.46+.20*hs(seed+2.);J[3].x=.42;J[5].x=.42;J[4]=vec3(.82,.25,0.);J[6]=vec3(.82,-.25,0.);if(hs(seed+4.)<.4&&arms.y>.9){J[6].x=1.45;J[2].x=-.36;J[2].y*=.2;}}
   if(pose==4){J[5].x=.42;J[6].x=1.74;J[5].z=-.02;J[2].x=-.36+.03*sin(t*.7);J[2].y*=.15;}
   if(pose==5){float w1=wob(t*1.7,seed),w2=wob(t*1.3,seed+.5);J[1].x=-.12;J[1].y=w1*.22;J[2].x=-.12;J[3].x=.55+.22*w1;J[5].x=.55-.22*w2;J[4].x=.85-.3*w1;J[6].x=.85+.3*w2;}
   if(pose==6){lift.x=0.;J[0]=vec3(0.);J[1]=vec3(br*.010,0.,0.);J[2].x=0.;J[2].y=wob(t*.23,seed)*.75;J[7]=vec3(0.,0.,-.05);J[10]=vec3(0.,0.,.05);J[8].x=-.02;J[11].x=-.02;}
  }
  float seen=smoothstep(6.5,3.5,d)*same;vec2 dl=normalize(to.xz+1e-4);float ang=atan(-dot(dl,rt),dot(dl,f));seen*=smoothstep(2.0,1.5,abs(ang)); // look at whoever comes close
  J[2].y=mix(J[2].y,clamp(ang,-1.15,1.15),seen);J[2].x=mix(J[2].x,.02,seen);J[2].z*=1.-seen;
  float hail=smoothstep(4.2,3.2,d)*smoothstep(1.2,.7,abs(ang))*step(hs(seed+7.),.4)*arms.y*same*(walks||pose==3||pose==5?0.:1.);J[5]=mix(J[5],vec3(.35,0.,1.95),hail);J[6]=mix(J[6],vec3(.25,0.,.55+.40*sin(t*7.)),hail);
  int ja=int(CUSTOM0.x+.5),jb=int(CUSTOM0.y+.5);vec3 v0=VERTEX,n0=NORMAL,v1=v0,n1=n0;
  for(int q=0;q<6&&ja>=0;q++){mat3 R=rot(J[ja]);v0=R*(v0-PIV[ja])+PIV[ja];n0=R*n0;ja=UP[ja];}
  if(CUSTOM0.z<.999){for(int q=0;q<6&&jb>=0;q++){mat3 R=rot(J[jb]);v1=R*(v1-PIV[jb])+PIV[jb];n1=R*n1;jb=UP[jb];}v0=mix(v1,v0,CUSTOM0.z);n0=mix(n1,n0,CUSTOM0.z);}
  if(dark)v0-=n0*.022;v0=(v0+lift)*sz;
  wp=pos+vec3(rt.x*v0.x-f.x*v0.z,v0.y,rt.y*v0.x-f.y*v0.z);wn=normalize(vec3(rt.x*n0.x-f.x*n0.z,n0.y,rt.y*n0.x-f.y*n0.z));
  VERTEX=(VIEW_MATRIX*vec4(wp,1.)).xyz;NORMAL=normalize((VIEW_MATRIX*vec4(wn,0.)).xyz);
 }
 layer=floor(UV2.x+.5);edge=step(.12,UV2.x-layer);int dye=int(CUSTOM0.w+.5);col=COLOR.rgb;if(dye>0)col=COLOR.r*1.25*unpack(dye==1?INSTANCE_CUSTOM.x:dye==2?INSTANCE_CUSTOM.y:dye==3?INSTANCE_CUSTOM.z:INSTANCE_CUSTOM.w);skin_=dye==4?1.:0.;
}
void fragment(){ // one level of detail dissolves while the next condenses in the gaps it leaves
 if(show_.x<.999||show_.y<.999){float g=fract(52.9829189*fract(dot(floor(FRAGCOORD.xy),vec2(.06711056,.00583715))));if(g<1.-show_.x||g>=show_.y)discard;}
 vec2 uv=UV*(skin_>.5||layer==23.?1.:2.1);vec4 a=texture(atlas_alb,vec3(uv,layer));vec4 n=texture(atlas_nra,vec3(uv,layer)); // a closer weave than walls have
 if(layer==23.)n.ba=mix(n.ba,textureLod(atlas_nra,vec3(UV,layer),7.).ba,.8);a.rgb=mix(a.rgb,textureLod(atlas_alb,vec3(UV,layer),7.).rgb,skin_>.5?.95:layer==23.?1.:mix(.42,.72,cel));
 vec3 alb=a.rgb*col;float ao=COLOR.a;vec2 nx=(n.xy*2.-1.)*(skin_>.5?.15:layer==23.?.10:mix(.60,.34,cel));float rough=mix(n.b,.52,skin_);float metal=METAL[int(layer)];weather(wp,wn,.6*smoothstep(.12,.45,ao),a.a,alb,rough,metal,nx,TIME);
 if(edge>.5)alb=mix(alb,alb*1.5+.02,.55*smoothstep(.30,.62,texture(noise_tex,UV*.83).r));
 vec3 dp1=dFdx(VERTEX),dp2=dFdy(VERTEX);vec2 d1=dFdx(UV),d2=dFdy(UV);vec3 p2=cross(dp2,NORMAL),p1=cross(NORMAL,dp1);vec3 T=p2*d1.x+p1*d2.x,Bt=p2*d1.y+p1*d2.y;float im=inversesqrt(max(max(dot(T,T),dot(Bt,Bt)),1e-12));NORMAL=normalize(NORMAL+(T*nx.x-Bt*nx.y)*im);
 float hi=max(alb.r,max(alb.g,alb.b));float pure=1.-min(alb.r,min(alb.g,alb.b))/max(hi,.0001);alb=mix(alb,vec3(dot(alb,vec3(.3,.55,.15))),smoothstep(.72,1.,pure)*.16*(1.-skin_)*(1.-metal)); // plant dyes, not paint
 float cap_=mix(mix(.34,.21,smoothstep(.15,.65,pure)),.33,skin_);alb*=min(1.,mix(1.,cap_/max(hi,.001),smoothstep(.10,.46,hi)));/* no cloth is brighter than plaster in the sun */ALBEDO=alb;ROUGHNESS=rough;METALLIC=metal;SPECULAR=.4;AO=ao*n.a;AO_LIGHT_AFFECT=.55;BACKLIGHT=skin_*vec3(.16,.05,.03);
 EMISSION=col*max(UV2.y,0.)*(1.35+1.25*night)+alb*cityglow(wp,wn)*ao*1.2;}
