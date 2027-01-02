vec2 muv(vec2 p){return vec2((p.x+8192.)/10240.,p.y/4096.+.5);} // the two islands lie in one map with 2048 m of sea between (GAP in world.gd): x from -8192 to 2048, z from -2048 to 2048
// the wide world outside that map: scripts/land.gd. A place there is its position plus land_f.xy
global uniform sampler2DArray land_h : filter_linear,repeat_enable; global uniform sampler2DArray land_l : filter_linear,repeat_enable; // height, level by level; and how lit: sun past the hills, open sky
global uniform sampler2DArray land_c : filter_linear,repeat_disable; // square roots of colours, a kilometre to a cell: 0 what grows + how much, 1 soil + woods, 2 rock + snow line (of 3000 m), 3 leaves
global uniform vec4 land_f; // what has been taken off every position; where the eye is
bool away(vec2 p){return land_f.x!=0.||land_f.y!=0.||p.x<-8191.||p.x>2047.||abs(p.y)>2047.;}
int lk(vec2 p){vec2 a=abs(p-land_f.zw);return clamp(int(ceil(log2(max(max(a.x,a.y),1.)/880.))),0,6);}
vec3 luv(vec2 p,int k){vec2 q=k>2?p+land_f.xy:p;return vec3((q/float(2<<k)+.5)/1024.,float(k));}
float lh(vec2 p){return textureLod(land_h,luv(p,lk(p)),0.).r;}
global uniform vec4 roof_v; // the great hall near by: middle, turned, how high its ceiling is (0 = none). No weather in there
global uniform vec4 realm_v; // the nearest realm (scripts/realms.gd): middle, how far its own ground goes, and what ground: 1 snow, 2 lit moss, 3 cracked and shining, 4 red dust, 5 gilded meadow, 6 pale sand
global uniform vec4 city_v; // the quarters round it: middle, radius of the old town, and how far the houses go (0 = none)
global uniform vec4 land_v; // the town round about: middle, the way its street runs, radius (0 = none)
float urban(vec2 p){float l=length(p-(city_v.w>0.?city_v.xy:land_v.xy));return city_v.w>0.?1.-smoothstep(city_v.w*.94,city_v.w*1.10,l):land_v.w>0.?1.-smoothstep(land_v.w*.9,land_v.w*1.1,l):0.;} // where people walk about all day, and nothing wild comes up
// roads of the wide world: x = metres to the middle of the nearest (nought all over a town), y = the same with a side to it, z = how coarse the answer is
vec3 lway(vec2 p){int k=lk(p);vec2 q=textureLod(land_l,luv(p,k),0.).ba;float c=float(2<<k),R=max(16.,c*1.5);return vec3((1.-q.y)*R,(q.x-.5)*2.*R,c);}
vec2 llit(vec2 p){return textureLod(land_l,luv(p,lk(p)),0.).rg;}
global uniform sampler2DArray atlas_alb : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
global uniform sampler2DArray atlas_nra : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
global uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable; // r fbm, g cells, ba wave normal
global uniform float wetness; global uniform float raining; global uniform float snowfall; global uniform float night; global uniform vec3 wind; global uniform vec4 gale; /* how far the wind has carried things since the start: never wind*TIME, which leaps whenever the wind changes */ global uniform vec3 player_pos; global uniform vec4 pet_pos;
// 0 on the Patchwork (tools/patchwork.py), where a country is one square of a kilometre and its borders are sharp; 1 everywhere else
float sewn(vec2 t){vec2 e=abs(t-vec2(2048.,8192.))-3072.;return smoothstep(600.,1800.,max(e.x,e.y));}
vec2 lcu(vec2 p){vec2 w=vec2(textureLod(noise_tex,p*4./8192.,0.).r,textureLod(noise_tex,p*4./8192.+.37,0.).r)-.5;vec2 t=p+land_f.xy;float s=sewn(t);if(s>.999)return (t+w*2600.+262144.)/524288.;
 vec2 f2=vec2(textureLod(noise_tex,p*53./8192.,0.).r,textureLod(noise_tex,p*53./8192.+.37,0.).r)-.5;vec2 f1=vec2(textureLod(noise_tex,p*12./8192.,0.).r,textureLod(noise_tex,p*12./8192.+.37,0.).r)-.5;vec2 r=(t+w*mix(900.,2600.,s)+(f2*130.-f1*600.)*(1.-s)+262144.)/1024.-.5;vec2 q=floor(r),f=r-q;return (mix(q+clamp((f-.5)*9.+.5,0.,1.),r,s)+.5)/512.;}
// level of detail per instance. c = (begins to appear, fully here, begins to leave, gone), metres from the eye; all zero = always drawn
bool lod_out(vec4 c,vec3 o,vec3 eye){if(c.y+c.w<=0.)return false;float d=distance(o,eye);return d<c.x||(c.w>0.&&d>c.w);}
float lod_fade(vec4 c,vec3 o,vec3 eye){if(c.y+c.w<=0.)return 2.;float d=distance(o,eye);return c.y>0.&&d<c.y?1.+clamp((d-c.x)/max(c.y-c.x,.01),0.,1.):(c.w>0.?1.-clamp((d-c.z)/max(c.w-c.z,.01),0.,1.):2.);} // 0..1 leaving, 1..2 arriving: complementary halves of one dither pattern
bool lod_card(float f,float ph){return f<1.?ph>f*2.:f>1.&&f<2.?ph>(f-1.)*2.:false;} // a crown changes card by card: the new one is complete by the middle of the band, and only then do the old cards start to go
bool lod_cut(float f,vec2 px){if(f>=2.||f==1.)return false;float n=fract(52.9829189*fract(dot(floor(px),vec2(.06711056,.00583715))));return f<1.?n>=f:n<2.-f;}
float h12(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec2 h22(vec2 p){vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return fract((q.xx+q.yz)*q.zy);}
bool realm_paved(vec2 p){float r=fract(realm_v.w)*1e4;return r>1.&&length(p-realm_v.xy)<r;} // the fraction of the fourth number: how far its streets go, in ten kilometres
float realm_w(vec2 p){float l=length(p-realm_v.xy);return l>realm_v.z*1.2?0.:smoothstep(realm_v.z,realm_v.z*.66,l+(textureLod(noise_tex,p*.0011,0.).r-.5)*realm_v.z*.55);}
float snowline(vec3 w){if(away(w.xz)){float rs=realm_v.w==1.?realm_w(w.xz):0.;if(rs>.99)return 1.;float l=textureLod(land_c,vec3((w.xz+land_f.xy+262144.)/524288.,2.),0.).a*3000.;return max(rs,l>2900.?0.:smoothstep(l-70.,l+150.,w.y));}return step(-3072.,w.x)*smoothstep(95.,190.,w.y+w.z*-.045-20.)*smoothstep(-560.,-900.,w.z)*(1.-smoothstep(560.,760.,w.x))*(1.-smoothstep(170.,130.,length(w.xz-vec2(-480.,-800.)))*smoothstep(132.,114.,w.y));} // the ward itself is swept
// neon and window light bouncing around the city at night: a cheap stand-in for thousands of real lamps
global uniform sampler2D glow_tex : filter_linear,repeat_disable; // second island only: light thrown up by liquid fire (rgb, square-rooted); a = how far into the burning country
global uniform sampler2D glow_h : filter_linear,repeat_disable; // the height map under another name, for shaders that do not include ground.gdshaderinc
vec4 vglow(vec2 p){vec4 g=textureLod(glow_tex,(p+vec2(6144.,0.))/4096.+.5,0.);return vec4(g.rgb*g.rgb,g.a);}
float gl_h(vec2 p){return textureLod(glow_h,muv(p),3.).r;}
vec3 lamplit(vec3 w,vec3 n){if(away(w.xz))return vec3(0.);if(w.x<-4100.){vec4 g=vglow(w.xz);float h=max(w.y-gl_h(w.xz),0.);return g.rgb*(3.2*exp(-h*.075)+.9*exp(-h*.016))*(.62-.38*n.y)*(.8+.4*night);}float r=night*smoothstep(690.,430.,length(w.xz-vec2(1180.,330.)));if(r<=.001)return vec3(0.);vec2 u=w.xz*.0052;float a=texture(noise_tex,u).r,b=texture(noise_tex,u*1.7+.37).r;vec3 c=mix(vec3(.92,.56,.32),vec3(.26,.62,.86),smoothstep(.30,.72,a));c=mix(c,vec3(.86,.30,.58),smoothstep(.40,.80,b)*.8);c*=.62+.76*texture(noise_tex,u*4.3+.11).r;float h=exp(-max(w.y-9.,0.)*.030);return c*r*h*(.52+.34*n.y+.5*wetness*n.y);}
// sunlight thrown back up by the ground near by: the shade in snow is blue-white, in a red desert warm, in a wood green
global uniform vec3 bounce_c; // env.gd: the ground's colour times the light that falls on it
vec3 cityglow(vec3 w,vec3 n){return lamplit(w,n)+bounce_c*(.55-.45*n.y);}
// no meadow is one lawn. x = tall seeding grass, y = short turf, z = bare earth, w = where flowers stand. The soil, the blades and the stones of the wide world all ask this
vec4 mead(vec2 p){float a=textureLod(noise_tex,p*.0046+.13,0.).r,b=textureLod(noise_tex,p*.0193+.71,0.).r,c=textureLod(noise_tex,p*.0011+.37,0.).r;float m=a*.75+c*.25+(b-.5)*.22;
 return vec4(smoothstep(.51,.58,m),smoothstep(.45,.38,m),smoothstep(.58,.66,b*.86+(.5-abs(m-.49)*1.6)*.16),smoothstep(.54,.66,a*.35+(1.-b)*.65));}
vec3 straw_(vec3 g){float l=dot(g,vec3(.3,.55,.15));return mix(g*1.10,l*vec3(1.62,1.16,.62),.55);} // the same grass gone to seed
// raindrop rings on standing water
vec2 ripples(vec2 p,float t){vec2 o=vec2(0.);for(int i=0;i<2;i++){vec2 q=p*(1.6+float(i)*.7)+float(i)*7.3;vec2 c=floor(q);vec2 r=h22(c);float ph=fract(t*(.9+r.x*.5)+r.y);vec2 d=fract(q)-.25-r*.5;float l=length(d);float w=sin((l-ph*.42)*46.)*smoothstep(.10,.0,abs(l-ph*.42))*(1.-ph);o+=d/(l+.001)*w;}return o;}
// snow on ledges, seen square to the face. Two looks at it are blended, never two sets of coordinates: that tore it into zebra stripes wherever a slope turned
float ledge(vec2 q){return texture(noise_tex,q*vec2(.0021,.0058)).r*.40+texture(noise_tex,q*vec2(.0077,.027)+.3).r*.30+texture(noise_tex,q*vec2(.029,.083)+.6).r*.18+texture(noise_tex,q*vec2(.11,.27)+.1).r*.12;} // only the cloudy channel: the cellular one lies as ovals
// rain darkening, puddles and settled snow for every surface in the game
void weather(vec3 w,vec3 n,float exposed,float hgt,inout vec3 alb,inout float rough,inout float metal,inout vec2 nxy,float t){
 if(roof_v.w!=0.&&w.y<roof_v.w){vec2 e=w.xz-roof_v.xy;float c=cos(roof_v.z),s=sin(roof_v.z);if(max(abs(e.x*c-e.y*s),abs(e.x*s+e.y*c))<10.3)exposed=0.;}
 float up=clamp(n.y,0.,1.);float wet=wetness*exposed;float pn=texture(noise_tex,w.xz*.031).r;
 float pud=wet*smoothstep(.93,.99,up)*smoothstep(.62-.2*wetness,.72-.2*wetness,pn+(.5-hgt)*.18);
 alb*=mix(1.,.62,wet*(1.-metal)*.9);rough=mix(rough,rough*.38+.03,wet*(.55+.45*up));
 alb=mix(alb,alb*.55,pud);rough=mix(rough,.03,pud);nxy=mix(nxy,ripples(w.xz,t)*raining*.35,pud);
 float sl=snowline(w);float s=max(snowfall*exposed,sl*exposed);float br=(pn-.5)*.35;float fr=smoothstep(250.,1100.,distance(w.xz,land_f.zw));if(fr>0.&&sl>.01)br=mix(br,(texture(noise_tex,w.xz*vec2(.0041,.0037)+w.y*.0009).r-.5)*.30+(texture(noise_tex,w.xz*.00117+.3).r-.5)*.34,fr); // the near pattern comes round every 32 m, which from afar is a row of dots
 if(sl>.01&&up<.90&&distance(w,vec3(land_f.z,w.y,land_f.w))<2600.){float bx=smoothstep(.35,.65,abs(n.x)/(abs(n.x)+abs(n.z)+1e-4));float l=mix(ledge(vec2(w.x+w.y*.22,w.y)),ledge(vec2(w.z+w.y*.22,w.y)),bx);br=mix(br,(l-.5)*mix(.55,1.35,smoothstep(.86,.60,up)),sl*smoothstep(.92,.74,up));} // on a face, snow lies along ledges, not in columns
 s*=smoothstep(.42,.72,n.y+br+hgt*.12+s*.12);s=smoothstep(.15,.6,s);
 alb=mix(alb,mix(vec3(.32,.39,.50),vec3(.54,.60,.68),smoothstep(.25,.75,pn)),s);rough=mix(rough,.72,s);metal*=1.-s;nxy*=1.-.75*s;}
