shader_type sky;
render_mode use_half_res_pass;
uniform sampler2D nt : filter_linear_mipmap,repeat_enable;
uniform vec3 sun=vec3(0.,1.,0.); uniform vec3 moon=vec3(0.,-1.,0.); uniform float cover=.45; uniform float storm=0.; uniform float nightf=0.; uniform float flash=0.; uniform float ct=0.; uniform float dust=0.; uniform vec4 murk=vec4(0.);
global uniform vec4 far_col; global uniform vec4 far_sun_;
global uniform vec4 far_fog; // the far sea fades to four parts fog and six parts sky (env.fog_aerial_perspective); so does the sky just above it
float cl(vec2 p,float o){vec2 w=vec2(textureLod(nt,p*.05,1.).r,textureLod(nt,p*.05+.37,1.).r)-.5;p+=w*1.1;float n=textureLod(nt,p*.085+ct*.0016,o).r*.60+textureLod(nt,p*.27-ct*.0022,o).r*.27+textureLod(nt,p*.83+ct*.003,o).r*.13;if(o<1.5)n+=(textureLod(nt,p*2.3+ct*.004,o).r-.5)*.085;if(o<.5)n+=(textureLod(nt,p*6.1+ct*.006,0.).r-.5)*.045;return n;}
vec2 w2(vec2 p){return vec2(textureLod(nt,p*.03,2.).r)*.25;}
vec3 atmos(vec3 d){float h=max(d.y,0.);float sy=sun.y;float dayf=smoothstep(-.10,.22,sy);float gold=smoothstep(.34,.02,abs(sy-.03));
 vec3 zen=mix(vec3(.010,.018,.050),vec3(.120,.215,.375),dayf);vec3 hor=mix(vec3(.030,.050,.105),vec3(.66,.67,.62),dayf);zen=mix(zen,vec3(.135,.155,.265),gold*.7);hor=mix(hor,vec3(1.10,.62,.32),gold*.78);
 vec3 c=mix(hor,zen,pow(1.-pow(1.-h,3.2),.85));float m=max(dot(d,sun),0.);c+=vec3(1.,.62,.34)*(pow(m,4.)*.26+pow(m,40.)*.45)*(gold*.9+.42)*smoothstep(-.18,.02,sy);
 float opp=max(dot(normalize(d.xz+1e-4),-normalize(sun.xz+1e-4)),0.);c+=vec3(.36,.13,.24)*gold*opp*exp(-abs(d.y-.13)*9.)*.55;
 vec3 g=vec3(dot(c,vec3(.3,.55,.15)))*vec3(.80,.86,.95);c=mix(c,g*mix(.62,.40,storm),smoothstep(.55,1.,cover)*.9);return mix(c,vec3(.72,.47,.26)*(.12+dayf),dust*.82);}
void sky(){vec3 d=EYEDIR;vec3 c=atmos(d);
 if(AT_HALF_RES_PASS){vec4 o=vec4(0.);if(d.y>.002){vec2 p=d.xz/(d.y+.085)*1.05;float n=cl(p,0.);float th=mix(.70,.28,cover);float a=smoothstep(th,th+.13,n);vec3 sd=sun.y>-.06?sun:moon;vec2 lo=sd.xz/(abs(sd.y)+.35)*.13;float s1=smoothstep(th,th+.34,cl(p+lo,1.)),s2=smoothstep(th,th+.4,cl(p+lo*2.2,2.));float sh=exp(-(s1*1.9+s2*1.5+a*.45));float gold=smoothstep(.34,.02,abs(sun.y-.03));float df=smoothstep(-.12,.2,sun.y);
  vec3 lc=mix(vec3(.06,.08,.14),vec3(1.62,1.44,1.18),df);lc=mix(lc,vec3(2.15,1.10,.52),gold*.85);vec3 dk=mix(vec3(.018,.024,.045),vec3(.250,.275,.320),df);dk=mix(dk,vec3(.235,.195,.255),gold*.8);lc*=mix(1.,.34,storm);dk*=mix(1.,.36,storm);
  vec3 cc=mix(dk,lc,sh);float th2=.52;float ci=smoothstep(th2,th2+.30,textureLod(nt,p*vec2(.055,.20)+ct*.0008+w2(p),0.).r)*(1.-a)*.42*(1.-storm);float m=max(dot(d,sd),0.);cc+=lc*pow(m,10.)*(1.-a)*1.1;cc=mix(cc,lc*.95,ci/(a+ci+1e-3)*step(a,.999));a=max(a,a+ci*(1.-a));cc+=vec3(.75,.82,1.)*flash*(1.2+2.*textureLod(nt,p*.05,2.).r)*a;float fd=smoothstep(.0,.12,d.y);o=vec4(cc,a*fd);}COLOR=o.rgb*o.a;ALPHA=o.a;}
 else{
  if(!AT_CUBEMAP_PASS){float nf=nightf;if(nf>.02&&d.y>-.05){vec3 q=d*170.;vec3 id=floor(q);float h=fract(sin(dot(id,vec3(12.9,78.2,37.7)))*43758.5);float st=smoothstep(.9965,1.,h)*smoothstep(.5,.1,length(fract(q)-.5));float band=exp(-pow(dot(d,normalize(vec3(.5,.55,-.67)))*3.2,2.));float mw=band*pow(textureLod(nt,d.xz*.9+d.y,0.).r,2.)*.9;c+=(st*(1.2+h*2.)*vec3(.85,.92,1.)*3.+mw*vec3(.17,.16,.28))*nf*(1.-cover*.6);
    // aurora over the northern range
    if(d.y>.03&&d.z<.25){vec2 p=d.xz/(d.y+.18);float w=textureLod(nt,vec2(p.x*.10+TIME*.004,p.y*.025),0.).r;float r=exp(-pow((w-.5)*17.,2.));float ry=.5+.5*textureLod(nt,vec2(p.x*1.5+TIME*.02,.3),1.).r;c+=mix(vec3(.08,.95,.55),vec3(.45,.18,.95),smoothstep(.15,.75,d.y))*r*ry*smoothstep(.03,.2,d.y)*smoothstep(.25,-.2,d.z)*.42*nf*(1.-cover*.9);}}
   float sd=dot(d,sun);c+=vec3(1.,.82,.58)*smoothstep(.99955,.99975,sd)*26.*smoothstep(-.06,.0,d.y);
   float md=dot(d,moon);float mr=smoothstep(.99935,.99945,md);if(mr>0.){vec3 u=normalize(cross(moon,vec3(0.,1.,.01)));float cr=textureLod(nt,vec2(dot(d,u),dot(d,cross(moon,u)))*7.,0.).r;c=mix(c,vec3(1.15,1.2,1.3)*(.5+.75*cr),mr*nightf);}c+=vec3(.35,.45,.7)*pow(max(md,0.),240.)*.35*nightf;}
  vec4 k=AT_CUBEMAP_PASS?vec4(0.):HALF_RES_COLOR;if(AT_CUBEMAP_PASS){float a=cover*.55*smoothstep(0.,.2,d.y);float df=smoothstep(-.12,.2,sun.y);c=mix(c,vec3(.80,.84,.92)*mix(.03,.75,df)*mix(1.,.4,storm),a);}
  c=c*(1.-k.a)+k.rgb;c+=vec3(.5,.58,.8)*flash*.5;if(d.y<0.)c=mix(c,c*vec3(.55,.6,.66),smoothstep(0.,-.25,d.y));if(!AT_CUBEMAP_PASS){float hz=exp(-max(d.y,0.)*13.);c=mix(c,far_fog.rgb+far_col.rgb*pow(max(dot(d,far_sun_.xyz),0.),8.)*.38,.42*hz);c=mix(c,murk.rgb,murk.a);}COLOR=c;}}
