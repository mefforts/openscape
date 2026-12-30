#[compute]
#version 450
// The wide world's ground, worked out where it is needed. One pass fills one level of a toroidal clipmap: 1024 by 1024 heights, 2 m to a cell on the finest level and twice that on each one after.
// Positions are whole metres in integers, so the ground is as exact 250 km from the middle as it is at the middle. The broad lie of the land comes from tools/zones.py.
layout(local_size_x=8,local_size_y=8) in;
layout(set=0,binding=0,r32f) uniform restrict image2DArray hgt;
layout(set=0,binding=1,rgba8) uniform restrict writeonly image2DArray lit;
layout(set=0,binding=2) uniform sampler2DArray form; // 0: height, rise and fall, ridged, rough; 1: stepped, duned, -, rivers
layout(push_constant) uniform P{ivec2 mid;int k;int job;vec4 sun;}p; // middle in cells of this level
const float HALF=262144.;
uint hs(ivec2 c,uint s){uint h=uint(c.x)*0x9E3779B1u^uint(c.y)*0x85EBCA77u^s*0xC2B2AE3Du;h^=h>>15;h*=0x2C1B3C6Du;h^=h>>12;h*=0x297A2D39u;h^=h>>15;return h;}
vec2 gr(ivec2 c,uint s){uint h=hs(c,s);float a=float(h&0xFFFFu)*9.58738e-5;return vec2(cos(a),sin(a));}
// gradient noise with its slope; q whole metres, f what is left over, m = log2 of the wavelength
vec3 noi(ivec2 q,vec2 f,int m,uint s){q+=ivec2(int(s)*3571+911,int(s)*2753+377);vec2 x=vec2(q&((1<<m)-1))+f;float L=float(1<<m);x/=L;ivec2 c=(q>>m)+ivec2(floor(x));x-=floor(x);
 vec2 a=gr(c,s),b=gr(c+ivec2(1,0),s),d=gr(c+ivec2(0,1),s),e=gr(c+ivec2(1,1),s);float va=dot(a,x),vb=dot(b,x-vec2(1,0)),vd=dot(d,x-vec2(0,1)),ve=dot(e,x-1.);
 vec2 u=x*x*x*(x*(x*6.-15.)+10.),du=30.*x*x*(x*(x-2.)+1.);float v=mix(mix(va,vb,u.x),mix(vd,ve,u.x),u.y);
 vec2 g=mix(mix(a,b,u.x),mix(d,e,u.x),u.y)+du*(u.yx*(va-vb-vd+ve)+vec2(vb,vd)-va);return vec3(v,g/L)*1.45;}
vec4 cub(int l,vec2 uv){vec2 s=vec2(textureSize(form,0).xy);vec2 q=uv*s-.5;vec2 f=fract(q);q-=f;vec2 a=(1.-f)*(1.-f)*(1.-f)/6.,d=f*f*f/6.,b=(4.-6.*f*f+3.*f*f*f)/6.,c=1.-a-b-d;vec2 g0=a+b,g1=c+d;vec2 h0=(q-.5+b/g0)/s,h1=(q+1.5+d/g1)/s;
 return mix(mix(textureLod(form,vec3(h1.x,h1.y,l),0.),textureLod(form,vec3(h0.x,h1.y,l),0.),g0.x),mix(textureLod(form,vec3(h1.x,h0.y,l),0.),textureLod(form,vec3(h0,l),0.),g0.x),g0.y);}
float ground(ivec2 q,float cell){vec2 uv=(vec2(q)+HALF)/(2.*HALF);
 // broad things lean and wander, so that no border or ridge follows the grid
 vec3 w0=noi(q,vec2(0),13,31u),w1=noi(q,vec2(0),13,32u);vec2 wp=vec2(w0.x,w1.x)*2600.;vec4 A=cub(0,uv+wp/(2.*HALF)),B=cub(1,uv+wp/(2.*HALF));
 float base=A.x,amp=A.y,rid=clamp(A.z,0.,1.),rou=clamp(A.w,0.,1.);
 vec2 wv=vec2(noi(q,vec2(0),11,33u).x,noi(q,vec2(0),11,34u).x)*420.;ivec2 wi=ivec2(floor(wv));vec2 wf=wv-vec2(wi);ivec2 r=q+wi;
 // hills whose steep sides shed the finer detail, as rain would have done
 float a=1.,sum=0.,rs=0.;vec2 d=vec2(0);float G=mix(.34,.52,rou);float keep=1.;
 for(int i=0;i<11;i++){int m=13-i;float L=float(1<<m);if(L<cell*1.5)break;vec3 n=noi(r,wf,m,uint(i+1));d+=n.yz*a;float e=1./(1.+dot(d,d)*L*L*mix(.05,.55,rou)*.10+dot(d,d)*8e5);
  float v=n.x;float rv=1.-abs(n.x)*2.1;rv=max(rv,0.);rv*=rv;sum+=a*mix(v,(rv-.42)*keep,rid)*mix(1.,e,.75);keep=mix(1.,clamp(rv*1.5,0.,1.),.75);a*=i<4?mix(.94,.60,rid):G;}
 float h=base+amp*sum*mix(.40,.62,rid);
 // steps: broad treads, steep and slightly broken risers
 if(B.x>.02){float S=mix(38.,74.,clamp(amp/900.,0.,1.));float y=(h+26.*noi(q,vec2(0),10,41u).x)/S;float f=fract(y);float st=(floor(y)+smoothstep(.52,.92,f)+f*.10)*S;h=mix(h,st,clamp(B.x,0.,1.)*smoothstep(2.,30.,h)*.88);}
 // dunes: one long wind, sharp crests, the lee side steeper
 if(B.y>.02){float t=0.;for(int i=0;i<3;i++){float L=float(520>>i);vec2 dir=normalize(vec2(1.,.34+.2*float(i)));float ph=dot(vec2(q&65535),dir)/L+noi(q,vec2(0),11-i,uint(51+i)).x*1.7;float f=fract(ph);float c=f<.72?f/.72:(1.-f)/.28;t+=(c*c*(3.-2.*c))*(30./float(1+i*2));}h+=t*B.y*smoothstep(-1.,10.,h)*(.55+.45*noi(q,vec2(0),12,55u).x);}
 // rivers run where a slow noise crosses nought, in low country only, and always reach their own level: the sea's
 if(B.w>.02&&h>-6.){float v=noi(q+ivec2(wv),vec2(0),14,61u).x*.75+noi(q+ivec2(wv),vec2(0),12,62u).x*.18+noi(q,vec2(0),9,63u).x*.018;float x=abs(v)*14000.;float wd=34.+60.*clamp(noi(q,vec2(0),13,64u).x+.5,0.,1.);float bank=smoothstep(wd*.7,wd*1.5,x);float val=smoothstep(wd*1.2,wd*1.2+900.,x);
  float low=min(h,mix(1.6,h,val*val));float rv=mix(-5.5,low,bank);h=mix(h,rv,B.w);}
 // the shore eases into the water
 if(h>-3.&&h<9.){float t=(h+3.)/12.;h=mix(h,-3.+12.*t*t*(1.6-.6*t),.75);}
 return h;}
float at(ivec2 c){return imageLoad(hgt,ivec3(c&1023,p.k)).r;}
void main(){ivec2 g=ivec2(gl_GlobalInvocationID.xy);ivec2 o=p.mid-512;ivec2 c=o+((g-o)&1023);float cell=float(2<<p.k);
 if(p.job==0){imageStore(hgt,ivec3(g,p.k),vec4(ground(c*(2<<p.k),cell)));return;}
 // second pass: how much of the sky each place sees, and whether the hills stand between it and the sun
 float h=at(c);float occ=0.;ivec2 dr[8]=ivec2[8](ivec2(1,0),ivec2(1,1),ivec2(0,1),ivec2(-1,1),ivec2(-1,0),ivec2(-1,-1),ivec2(0,-1),ivec2(1,-1));
 for(int i=0;i<8;i++){float mx=0.;float l=length(vec2(dr[i]));for(int s=1;s<=5;s++){int t=s*s+1;ivec2 q=c+dr[i]*t;if(any(lessThan(q,o))||any(greaterThan(q,o+1023)))break;mx=max(mx,(at(q)-h)/(float(t)*l*cell));}occ+=mx/sqrt(1.+mx*mx);}
 float sky=1.-occ/8.;float sh=1.;
 vec2 sd=p.sun.xz;float sl=length(sd);if(sl>.02){sd/=sl;float up=p.sun.y/sl;float t=1.5;for(int i=0;i<44;i++){vec2 qf=vec2(c)+sd*t;ivec2 q=ivec2(round(qf));if(any(lessThan(q,o))||any(greaterThan(q,o+1023)))break;float y=h+up*t*cell+.5;float d=(at(q)-y)/(t*cell);sh=min(sh,clamp(.5-d*26.,0.,1.));if(sh<=0.)break;t+=max(1.,t*.085);}}
 imageStore(lit,ivec3(g,p.k),vec4(sh,sky,0.,1.));}
