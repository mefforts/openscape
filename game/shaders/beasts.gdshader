shader_type spatial;
// Animals. INSTANCE_CUSTOM = (how far through its stride, 0 standing 1 walking 2 running, how far the head is down, its coat as one number). CUSTOM0 = joint, joint, weight of the first, own coat or not
render_mode cull_back,diffuse_burley;
#include "res://shaders/common.gdshaderinc"
#include "res://shaders/cel.gdshaderinc"
uniform vec3 PIV[13];uniform float bend=1.;uniform float reach=0.;uniform float heavy=0.;uniform vec4 band=vec4(-2.,-1.,1e5,1.1e5); // metres: comes in from x to y, goes out from z to w, as people do
varying flat vec2 show_;
varying flat float layer;varying vec3 wp;varying vec3 wn;varying vec3 col;
const float METAL[48]={0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,.0,.92,.12,0.,.95,0.,0.,0.,0.,.15,.6,0.,0.,0.,0.,0.,0.,0.,.35,0.,0.,0.,0.,0.,0.,.70,0.,0.};
const int UP[13]={-1,0,12,0,0,4,0,6,0,8,0,10,1};
vec3 unpack(float v){return pow(vec3(mod(floor(v/65536.),256.),mod(floor(v/256.),256.),mod(v,256.))/255.,vec3(2.2));}
mat3 rot(vec3 e){vec3 s=sin(e),c=cos(e);return mat3(vec3(c.y,0.,-s.y),vec3(0.,1.,0.),vec3(s.y,0.,c.y))*mat3(vec3(1.,0.,0.),vec3(0.,c.x,s.x),vec3(0.,-s.x,c.x))*mat3(vec3(c.z,s.z,0.),vec3(-s.z,c.z,0.),vec3(0.,0.,1.));}
float wob(float t,float s){return sin(t+s*6.28)*.6+sin(t*.43+s*17.)*.4;}
void vertex(){float ed=distance(MODEL_MATRIX[3].xyz,MAIN_CAM_INV_VIEW_MATRIX[3].xyz);show_=vec2(smoothstep(band.x,band.y,ed),1.-smoothstep(band.z,band.w,ed));
 float ph=INSTANCE_CUSTOM.x,go=INSTANCE_CUSTOM.y,gr=INSTANCE_CUSTOM.z,id=float(INSTANCE_ID),seed=fract(id*.618);float w=clamp(go,0.,1.),r=clamp(go-1.,0.,1.);float t=TIME*mix(1.,.35,heavy)+id*3.7;
 vec3 J[13];for(int i=0;i<13;i++)J[i]=vec3(0.);float H=PIV[4].y;float A=mix(.36,.78,r)*w;
 vec4 off=mix(vec4(1.571,4.712,0.,3.142),vec4(3.3,3.9,0.,.6),r); // front left, front right, hind left, hind right
 for(int k=0;k<4;k++){float p=ph+off[k];int u=4+k*2;float s=sin(p),c=cos(p);float hind=step(1.5,float(k));J[u].x=A*s+r*w*mix(.10,-.10,hind);J[u+1].x=-(max(c,0.)*mix(.75,1.35,r)*w+.10*w*max(-s,0.))*mix(1.,.85,hind);}
 float b2=sin(ph*2.+.6),b1=sin(ph+.3);vec3 lift=vec3(0.,H*(b2*.012*w*(1.-r)+(.07*max(b1,-.2))*r*w),0.);J[0].x=r*w*cos(ph+.3)*.10;J[0].z=w*(1.-r)*sin(ph)*.022;
 float br=sin(t*1.5)*.012;float look=wob(t*.23,seed)*.55*(1.-gr)*(1.-w*.7);float nod=w*(1.-r)*b2*.05+r*w*cos(ph+.6)*-.12;
 J[1]=vec3(-bend*gr+nod+br,look*.45,0.);J[12]=vec3(-.4*bend*gr+nod*.5-r*w*.18,look*.35,0.);J[2]=vec3(max(1.4*bend-1.,0.)*gr-nod+r*w*.15+gr*sin(t*4.3)*.03,look*.45,wob(t*.31,seed+.4)*.06*(1.-w));
 J[3]=vec3(-.10*w-r*.75+wob(t*1.1,seed)*.10,0.,wob(t*1.7,seed+.2)*mix(.35,.12,w));
 int ja=int(CUSTOM0.x+.5),jb=int(CUSTOM0.y+.5);vec3 v0=VERTEX,n0=NORMAL,v1=v0,n1=n0;float wa=CUSTOM0.z;
 for(int q=0;q<5&&ja>=0;q++){mat3 R=rot(J[ja]);v0=R*(v0-PIV[ja])+PIV[ja];n0=R*n0;if(ja==1)v0+=vec3(0.,-1.,-.25)*reach*gr;ja=UP[ja];}
 if(wa<.999){for(int q=0;q<5&&jb>=0;q++){mat3 R=rot(J[jb]);v1=R*(v1-PIV[jb])+PIV[jb];n1=R*n1;if(jb==1)v1+=vec3(0.,-1.,-.25)*reach*gr;jb=UP[jb];}v0=mix(v1,v0,wa);n0=mix(n1,n0,wa);}
 VERTEX=v0+lift;NORMAL=normalize(n0);wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;wn=normalize(mat3(MODEL_MATRIX)*NORMAL);
 layer=floor(UV2.x+.5);col=COLOR.rgb;if(CUSTOM0.w>.5)col=COLOR.r*1.25*unpack(INSTANCE_CUSTOM.w);
}
void fragment(){if(show_.x<.999||show_.y<.999){float g=fract(52.9829189*fract(dot(floor(FRAGCOORD.xy),vec2(.06711056,.00583715))));if(g<1.-show_.x||g>=show_.y)discard;}
 vec4 a=texture(atlas_alb,vec3(UV,layer));vec4 n=texture(atlas_nra,vec3(UV,layer));a.rgb=mix(a.rgb,textureLod(atlas_alb,vec3(UV,layer),7.).rgb,mix(.45,.68,cel));
 vec3 alb=a.rgb*col;float ao=COLOR.a;vec2 nx=(n.xy*2.-1.)*mix(.6,.38,cel);float rough=n.b;float metal=METAL[int(layer)];weather(wp,wn,.6*smoothstep(.12,.45,ao),a.a,alb,rough,metal,nx,TIME);
 vec3 dp1=dFdx(VERTEX),dp2=dFdy(VERTEX);vec2 d1=dFdx(UV),d2=dFdy(UV);vec3 p2=cross(dp2,NORMAL),p1=cross(NORMAL,dp1);vec3 T=p2*d1.x+p1*d2.x,Bt=p2*d1.y+p1*d2.y;float im=inversesqrt(max(max(dot(T,T),dot(Bt,Bt)),1e-12));NORMAL=normalize(NORMAL+(T*nx.x-Bt*nx.y)*im);
 float hi=max(alb.r,max(alb.g,alb.b));alb*=min(1.,mix(1.,.40/max(hi,.001),smoothstep(.26,.62,hi)));/* no cloth is brighter than plaster in the sun */ALBEDO=alb;ROUGHNESS=rough;METALLIC=metal;SPECULAR=.4;AO=ao*n.a;AO_LIGHT_AFFECT=.35;
 EMISSION=col*max(UV2.y,0.)*(1.35+1.25*night)+alb*cityglow(wp,wn)*ao*1.2;}
