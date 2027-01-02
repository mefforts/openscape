#[compute]
#version 450
// The wide world's ground, worked out where it is needed. One pass fills one level of a toroidal clipmap: 1024 by 1024 heights, 2 m to a cell on the finest level and twice that on each one after.
// Positions are whole metres in integers, so the ground is as exact 250 km from the middle as it is at the middle. The broad lie of the land comes from tools/zones.py.
layout(local_size_x=8,local_size_y=8) in;
layout(set=0,binding=0,r32f) uniform restrict image2DArray hgt;
layout(set=0,binding=1,rgba8) uniform restrict writeonly image2DArray lit;
layout(set=0,binding=2) uniform sampler2DArray form; // 0: height, rise and fall, ridged, rough; 1: stepped, duned, -, rivers
layout(set=0,binding=3,std430) restrict buffer W{int n;int e0;int e1;int e2;vec4 s[];}ways; // towns and roads that reach this tile, true metres: x, height, z, half width. A road is a run of points that ends with width 0; below 0 = a bridge from here to the next; 5000 + r = a hole with steep sides, dug last; 4000 + r = a heap y high, or a hollow, laid over all the rest; 1000 + r = a town of radius r; 3000 + r = level ground under a wonder. For job 2: x, z of places to ask about, and room for the answer
layout(push_constant) uniform P{ivec2 mid;int k;int job;vec4 sun;}p; // middle in cells of this level
const float HALF=262144.;
uint hs(ivec2 c,uint s){uint h=uint(c.x)*0x9E3779B1u^uint(c.y)*0x85EBCA77u^s*0xC2B2AE3Du;h^=h>>15;h*=0x2C1B3C6Du;h^=h>>12;h*=0x297A2D39u;h^=h>>15;return h;}
vec2 gr(ivec2 c,uint s){uint h=hs(c,s);float a=float(h&0xFFFFu)*9.58738e-5;return vec2(cos(a),sin(a));}
// gradient noise with its slope; q whole metres, f what is left over, m = log2 of the wavelength
vec3 noi(ivec2 q,vec2 f,int m,uint s){q+=ivec2(int(s)*3571+911,int(s)*2753+377);vec2 x=vec2(q&((1<<m)-1))+f;float L=float(1<<m);x/=L;ivec2 c=(q>>m)+ivec2(floor(x));x-=floor(x);
 vec2 a=gr(c,s),b=gr(c+ivec2(1,0),s),d=gr(c+ivec2(0,1),s),e=gr(c+ivec2(1,1),s);float va=dot(a,x),vb=dot(b,x-vec2(1,0)),vd=dot(d,x-vec2(0,1)),ve=dot(e,x-1.);
 vec2 u=x*x*x*(x*(x*6.-15.)+10.),du=30.*x*x*(x*(x-2.)+1.);float v=mix(mix(va,vb,u.x),mix(vd,ve,u.x),u.y);
 vec2 g=mix(mix(a,b,u.x),mix(d,e,u.x),u.y)+du*(u.yx*(va-vb-vd+ve)+vec2(vb,vd)-va);return vec3(v,g/L)*1.45;}
// read cell by cell: the card's own blending between texels has only 256 steps, and a texel here is a kilometre, so it left a ledge every four metres on every steep hillside
vec4 cub(int l,vec2 q){ivec2 n=textureSize(form,0).xy-1;ivec2 i=ivec2(floor(q));vec2 f=q-vec2(i),g=1.-f;vec2 w[4]=vec2[4](g*g*g/6.,(4.-6.*f*f+3.*f*f*f)/6.,(4.-6.*g*g+3.*g*g*g)/6.,f*f*f/6.);
 vec4 r=vec4(0.);for(int y=0;y<4;y++)for(int x=0;x<4;x++)r+=texelFetch(form,ivec3(clamp(i+ivec2(x-1,y-1),ivec2(0),n),l),0)*(w[x].x*w[y].y);return r;}
float ground(ivec2 q,float cell){float T=2.*HALF/float(textureSize(form,0).x);vec2 uv=(vec2(q)+HALF)/T-.5;
 // broad things lean and wander, so that no border or ridge follows the grid
 vec3 w0=noi(q,vec2(0),13,31u),w1=noi(q,vec2(0),13,32u);vec2 wp=vec2(w0.x,w1.x)*2600.;vec2 sq=abs(vec2(q)-vec2(2048.,8192.))-3072.;float sew=smoothstep(600.,1800.,max(sq.x,sq.y));wp*=mix(.07,1.,sew);
 vec2 cu=uv+wp/T;if(sew<1.){vec2 i0=floor(cu),f0=cu-i0;cu=mix(i0+smoothstep(.22,.78,f0),cu,sew);} // on the Patchwork every square kilometre is a country, and keeps to itself
 vec4 A=cub(0,cu),B=cub(1,cu);
 float base=A.x,amp=A.y,rid=clamp(A.z,0.,1.),rou=clamp(A.w,0.,1.);
 vec2 wv=vec2(noi(q,vec2(0),11,33u).x,noi(q,vec2(0),11,34u).x)*420.;ivec2 wi=ivec2(floor(wv));vec2 wf=wv-vec2(wi);ivec2 r=q+wi;
 // hills whose steep sides shed the finer detail, as rain would have done
 float a=1.,sum=0.,rs=0.;vec2 d=vec2(0);float G=mix(.34,.52,rou);float keep=1.;
 for(int i=0;i<11;i++){int m=13-i;float L=float(1<<m);if(L<cell*1.5)break;vec3 n=noi(r,wf,m,uint(i+1));d+=n.yz*a;float e=1./(1.+dot(d,d)*L*L*mix(.05,.55,rou)*.10+dot(d,d)*8e5);
  float v=n.x;float rv=1.-abs(n.x)*2.1;rv=max(rv,0.);rv*=rv;sum+=a*mix(v,(rv-.42)*keep,rid)*mix(1.,e,.75)*mix(i<3?.22:i<6?2.3:1.5,1.,sew);keep=mix(1.,clamp(rv*1.5,0.,1.),.75);a*=i<4?mix(.94,.60,rid):G;}
 float h=base+amp*sum*mix(.40,.62,rid);
 if(sew<1.){vec2 e=vec2(q)-vec2(1620.,7740.);float r=length(e);if(r<2600.){float an=atan(e.y,e.x);vec3 n1=noi(q,vec2(0),8,71u),n2=noi(q,vec2(0),6,72u);float c=1.-abs(sin(an*2.5+.9*sin(r/210.)+n1.x*1.1));r=sqrt(r*r+90.)+n1.x*46.+abs(n2.x)*26.;h+=(600.*exp(-r/mix(215.,430.,c*c))+70.*exp(-r/900.))*(1.-smoothstep(1700.,2600.,r));}} // the horn in the middle of it, with five arms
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
// ---- towns and roads: the ground is graded to them. Each 8 by 8 block of cells first finds out which of them come near it
shared uint cnt;shared uint ls[320];
float seg(vec2 m,int i,out float y,out float sd){vec4 A=ways.s[i],B=ways.s[i+1];vec2 ab=B.xz-A.xz,q=m-A.xz;float t=clamp(dot(q,ab)/max(dot(ab,ab),1e-4),0.,1.);vec2 e=q-ab*t;y=mix(A.y,B.y,t);float d=length(e);sd=ab.x*q.y-ab.y*q.x<0.?-d:d;return d;}
void cull(ivec2 c,float cell){if(gl_LocalInvocationIndex==0u)cnt=0u;barrier();vec2 m=(vec2(c-ivec2(gl_LocalInvocationID.xy))+3.5)*cell;float rad=5.*cell;
 for(int i=int(gl_LocalInvocationIndex);i<ways.n;i+=64){float w=ways.s[i].w;if(w<=0.)continue;float y,sd,d;if(w>=1000.)d=distance(m,ways.s[i].xz)-(w-(w>=5000.?5000.:w>=4000.?4000.:w>=3000.?3000.:1000.))-(w>=5000.?20.:w>=4000.?0.:280.);else d=seg(m,i,y,sd)-w-160.;if(d<rad){uint k=atomicAdd(cnt,1u);if(k<320u)ls[k]=uint(i);}}barrier();}
// x: the ground with them in it; y: metres to the nearest road's middle, or below nought in a town; z: the same with a side to it
vec3 graded(ivec2 c,float cell,float h){float bd=1e4,by=0.,bw=0.,bs=1e4,pd=1e4,py=0.,fd=1e4,fy=0.,hd=1e4,hy=0.,sw=0.;vec2 m=vec2(c)*cell;for(uint k=0u;k<min(cnt,320u);k++){int i=int(ls[k]);float w=ways.s[i].w;if(w>=5000.){float d=distance(m,ways.s[i].xz)-(w-5000.);if(d<hd){hd=d;hy=ways.s[i].y;}}else if(w>=4000.){float u=distance(m,ways.s[i].xz)/(w-4000.);if(u<1.){u=1.-u*u;sw+=ways.s[i].y*u*u;}}else if(w>=3000.){float d=distance(m,ways.s[i].xz)-(w-3000.);if(d<fd)fd=d;}else if(w>=1000.){float d=distance(m,ways.s[i].xz)-(w-1000.);if(d<pd){pd=d;py=ways.s[i].y;}}else{float y,sd;float d=seg(m,i,y,sd);d=max(d-w+2.6,0.);if(d<bd){bd=d;by=y;bw=2.6;bs=sd;}}}
 if(bd<1e3){ // a hillside between two turns of a road leans from the one to the other
  float S=0.,A=0.,M=0.;for(uint k=0u;k<min(cnt,320u);k++){int i=int(ls[k]);float w=ways.s[i].w;if(w>=1000.)continue;float y,sd;float d=max(seg(m,i,y,sd)-w+2.6,0.);float u=1.-smoothstep(3.8,h>y?min(9.6+(h-y)*1.9,158.):min(9.6+(y-h)*1.9,62.),d);if(u<=0.)continue;float v=u*u/max(1.0005-u,.0005);S+=v;A+=v*y;M=max(M,u);}
  if(S>0.)h=mix(h,A/S,M);}
 if(fd<1e3||pd<1e3){ // where sites lie close together each has its say by how near it is, whatever order they came in
  float S=0.,A=0.,M=0.;for(uint k=0u;k<min(cnt,320u);k++){vec4 q=ways.s[int(ls[k])];if(q.w<1000.||q.w>=4000.)continue;bool b=q.w>=3000.;float d=distance(m,q.xz)-(q.w-(b?3000.:1000.));float u=1.-smoothstep(b?-3.:-4.,min((b?18.:16.)+abs(h-q.y)*(b?3.:2.2),276.),d);if(u<=0.)continue;float v=u/max(1.002-u,.002);S+=v;A+=v*(q.y+clamp(h-q.y,-9.,9.)*.05);M=max(M,u);}
  if(S>0.)h=mix(h,A/S,M);}
 if(abs(sw)>.01){vec2 f=vec2(c)*cell;ivec2 q=ivec2(floor(f));h+=sw*(1.+.55*noi(q,f-vec2(q),4,81u).x+.30*noi(q,f-vec2(q),3,82u).x)*smoothstep(1.2,9.,bd);} // torn earth is never smooth; and no way is buried
 if(hd<8.)h=min(h,mix(hy,h,smoothstep(0.,2.5,hd)));return vec3(h,min(bd,pd<0.?pd:pd+3.),bs);}
float at(ivec2 c){return imageLoad(hgt,ivec3(c&1023,p.k)).r;}
void main(){ivec2 g=ivec2(gl_GlobalInvocationID.xy);ivec2 o=p.mid-512;ivec2 c=o+((g-o)&1023);float cell=float(2<<p.k);
 if(p.job==2){int i=int(g.y)*1024+g.x;if(i<ways.n)ways.s[i].w=ground(ivec2(ways.s[i].xy),max(ways.s[i].z,2.));return;}
 if(ways.n>0)cull(c,cell);else{if(gl_LocalInvocationIndex==0u)cnt=0u;barrier();}
 if(p.job==0){float h=ground(c*(2<<p.k),cell);if(cnt>0u)h=graded(c,cell,h).x;imageStore(hgt,ivec3(g,p.k),vec4(h));return;}
 vec2 wy=vec2(.5,0.);if(cnt>0u){vec3 r=graded(c,cell,0.);float R=max(16.,cell*1.5);wy=vec2(.5+.5*clamp(r.z/R,-1.,1.),clamp(1.-r.y/R,0.,1.));} // which side of the road, and how near
 // second pass: how much of the sky each place sees, and whether the hills stand between it and the sun
 float h=at(c);float occ=0.;ivec2 dr[8]=ivec2[8](ivec2(1,0),ivec2(1,1),ivec2(0,1),ivec2(-1,1),ivec2(-1,0),ivec2(-1,-1),ivec2(0,-1),ivec2(1,-1));
 for(int i=0;i<8;i++){float mx=0.;float l=length(vec2(dr[i]));for(int s=1;s<=5;s++){int t=s*s+1;ivec2 q=c+dr[i]*t;if(any(lessThan(q,o))||any(greaterThan(q,o+1023)))break;mx=max(mx,(at(q)-h)/(float(t)*l*cell));}occ+=mx/sqrt(1.+mx*mx);}
 float sky=1.-occ/8.;float sh=1.;
 vec2 sd=p.sun.xz;float sl=length(sd);if(sl>.02){sd/=sl;float up=p.sun.y/sl;float t=1.5;for(int i=0;i<44;i++){vec2 qf=vec2(c)+sd*t;ivec2 q=ivec2(round(qf));if(any(lessThan(q,o))||any(greaterThan(q,o+1023)))break;float y=h+up*t*cell+.5;float d=(at(q)-y)/(t*cell);sh=min(sh,clamp(.5-d*26.,0.,1.));if(sh<=0.)break;t+=max(1.,t*.085);}}
 imageStore(lit,ivec3(g,p.k),vec4(sh,sky,wy));}
