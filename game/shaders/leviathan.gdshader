shader_type spatial;
// The great swimmers (tools/leviathan.py): a hundred units from nose (-z) to tail. One slow wave runs down the body, the wings beat behind it, and the whole back curves into a turn.
render_mode cull_back,diffuse_burley;
#include "res://shaders/common.gdshaderinc"
#include "res://shaders/cel.gdshaderinc"
uniform float clock=0.;uniform float beat=.55;uniform float turn=0.;uniform float wet=0.;uniform float seed=0.;
uniform vec3 eye=vec3(8.890,-0.591,-31.446); // where the ball of the right eye sits, from tools/leviathan.py
varying flat vec3 seen; // which way the eye would have to turn to see who is looking
varying flat float layer;varying vec3 lp;varying vec3 wn;varying vec3 wp;
vec3 swim(vec3 p){float t=clock*beat+seed;float z=p.z;float a=mix(.5,8.5,pow(clamp((z+50.)/100.,0.,1.),2.2));vec3 q=p;q.y+=a*sin(t-z*.045)-.5*sin(t+2.2);
 float x=abs(p.x);float w=max(x-9.5,0.)*step(z,12.)+max(x-5.5,0.)*step(12.,z)*step(z,40.)*.8;float f=sin(t*.5-w*.045+.6);q.y+=w*(.42*f+.05)+w*w*.0035*sin(t*.5-w*.05-.5);q.x-=sign(p.x)*w*w*.0034*f*f;q.z+=w*.10*cos(t*.5-w*.04);
 float k=max(x-2.,0.)*step(42.,z);q.y+=k*.22*sin(t-2.9);
 q.x+=turn*z*z*.5;return q;}
void vertex(){layer=floor(UV2.x+.5);lp=VERTEX;vec3 n=NORMAL;vec3 a=normalize(abs(n.y)<.8?cross(n,vec3(0.,1.,0.)):cross(n,vec3(1.,0.,0.)));vec3 b=cross(n,a);vec3 q=swim(VERTEX);vec3 u=swim(VERTEX+a*.2)-q,v=swim(VERTEX+b*.2)-q;vec3 m=normalize(cross(u,v));NORMAL=dot(m,n)<0.?-m:m;VERTEX=q;wn=normalize(mat3(MODEL_MATRIX)*NORMAL);wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;vec3 cm=(inverse(MODEL_MATRIX)*vec4(CAMERA_POSITION_WORLD,1.)).xyz;seen=cm-eye*vec3(sign(lp.x+.0001),1.,1.);}
void fragment(){vec4 a=texture(atlas_alb,vec3(UV,layer));vec4 n=texture(atlas_nra,vec3(UV,layer));a.rgb=mix(a.rgb,textureLod(atlas_alb,vec3(UV,layer),7.).rgb,.45);
 vec3 alb=a.rgb*COLOR.rgb*1.25*(.84+.32*texture(noise_tex,lp.zx*.021+lp.y*.013).r);float ao=COLOR.a;vec2 nx=(n.xy*2.-1.)*.7;
 vec3 dp1=dFdx(VERTEX),dp2=dFdy(VERTEX);vec2 d1=dFdx(UV),d2=dFdy(UV);vec3 p2=cross(dp2,NORMAL),p1=cross(NORMAL,dp1);vec3 T=p2*d1.x+p1*d2.x,Bt=p2*d1.y+p1*d2.y;float im=inversesqrt(max(max(dot(T,T),dot(Bt,Bt)),1e-12));NORMAL=normalize(NORMAL+(T*nx.x-Bt*nx.y)*im);
 float pulse=.55+.65*pow(.5+.5*sin(clock*.7-lp.z*.16+seed),3.);
 ALBEDO=alb;ROUGHNESS=mix(n.b*.85,.16,wet);SPECULAR=mix(.45,.6,wet);AO=ao*n.a;AO_LIGHT_AFFECT=.35;
 float thin=smoothstep(12.,40.,abs(lp.x));BACKLIGHT=vec3(.10,.22,.24)*(.4+thin);
 EMISSION=COLOR.rgb*max(UV2.y,0.)*(1.1+1.5*night)*pulse+alb*cityglow(wp,wn)*ao;
 if(COLOR.g<.04&&COLOR.r>.5&&COLOR.b>.5){ // the eye
  float sd=sign(lp.x);vec3 d=normalize((lp-eye*vec3(sd,1.,1.))/vec3(.95,1.35,1.5));d.x*=sd;float id=seed*3.1+1.;
  // it looks at one thing and then, quickly, at another; whoever comes close is worth looking at
  float ck=clock*.31+id,c0=floor(ck);vec2 g0=fract(sin(vec2(c0,c0+17.)*12.9898+id)*43758.5453),g1=fract(sin(vec2(c0+1.,c0+18.)*12.9898+id)*43758.5453);vec2 gz=(mix(g0,g1,smoothstep(.86,1.,fract(ck)))-.5)*vec2(.95,.55);
  vec3 to=normalize(seen)*vec3(sd,1.,1.);float mind=smoothstep(95.,45.,length(seen))*smoothstep(.05,.45,to.x);vec3 dir=normalize(mix(normalize(vec3(1.,gz.y,gz.x)),normalize(vec3(max(to.x,.55),clamp(to.y,-.6,.6),clamp(to.z,-.75,.75))),mind));
  float r=acos(clamp(dot(d,dir),-1.,1.));vec3 up=normalize(vec3(0.,1.,0.)-dir*dir.y),sx=cross(up,dir);float an=atan(dot(d,up),dot(d,sx));
  float ray=texture(noise_tex,vec2(an*.55,r*.35+id)).r*.6+texture(noise_tex,vec2(an*1.7,r*.2)).g*.4;vec3 ic=mix(vec3(.85,.34,.05),vec3(1.,.74,.26),smoothstep(.18,.5,r))*(.55+.75*ray);if(wet>.5)ic=mix(vec3(.10,.05,.03),vec3(.30,.17,.09),smoothstep(.18,.5,r))*(.6+.7*ray);
  vec2 pq=vec2(dot(d,sx),dot(d,up));float pu=length(pq*vec2(.72,1.25));float iris=smoothstep(.66,.62,r),pup=smoothstep(.27,.23,pu);
  vec3 col=mix(vec3(.055,.075,.085),ic*mix(1.,.25,smoothstep(.50,.64,r)),iris);col=mix(col,vec3(.006),pup);
  // the lids: a little heavy, and every so often they close
  float bt=fract(clock/9.5+id*.37),cl=max(smoothstep(0.,.045,bt)*smoothstep(.14,.06,bt),.55*smoothstep(.50,.53,bt)*smoothstep(.60,.56,bt));float top=mix(.60,-.25,cl)+.10*(dir.y-.0),low=mix(-.72,-.30,cl);float ly=d.y-.12*d.z*d.z;
  float lid=max(smoothstep(top-.025,top+.025,ly),smoothstep(low+.025,low-.025,ly));float edge=max(smoothstep(.10,0.,abs(ly-top)),smoothstep(.08,0.,abs(ly-low)));
  vec3 skin=(wet>.5?vec3(.060,.078,.092):vec3(.022,.062,.082))*(.8+.5*texture(noise_tex,lp.zy*.35).r)*(1.-.35*smoothstep(.0,.09,abs(fract(ly*6.)-.5)-.38));
  col*=1.-.55*smoothstep(.26,.0,top-ly); // in the shadow of the lid
  ALBEDO=mix(col,skin*(1.-.5*edge*(1.-lid)),lid);ROUGHNESS=mix(.05,.62,lid);SPECULAR=mix(.75,.4,lid);NORMAL=normalize((VIEW_MATRIX*vec4(wn,0.)).xyz);AO=1.;
  EMISSION=col*iris*(1.-pup)*(1.-lid)*(wet>.5?.05:.35+.9*night);}
}
