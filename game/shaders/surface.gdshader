shader_type spatial;
render_mode cull_back,diffuse_burley;
#include "res://shaders/common.gdshaderinc"
#include "res://shaders/ground.gdshaderinc"
#include "res://shaders/drift.gdshaderinc"
uniform float drift=0.;uniform float snow_ok=1.;uniform float alive=0.;uniform float gi_fill=0.;uniform float fine=1.;uniform float wear=1.;
varying flat float layer; varying vec3 wp; varying vec3 wn; varying flat float var; varying flat float edge;
const float METAL[72]={0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,.0,.92,.12,0.,.95,0.,0.,0.,0.,.15,.6,0.,0.,0.,0.,0.,0.,0.,.35,0.,0.,0.,0.,0.,0.,.70,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.,0.};
void vertex(){if(drift>0.)drift_(VERTEX,NORMAL,MODEL_MATRIX,MAIN_CAM_INV_VIEW_MATRIX[3].xyz);layer=floor(UV2.x+.5);edge=step(.12,UV2.x-layer);wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;wn=normalize(mat3(MODEL_MATRIX)*NORMAL);var=h12(floor(MODEL_MATRIX[3].xz*3.7))*.22+.89;
 vec4 lc=INSTANCE_CUSTOM;if(lc.y+lc.w>0.){float ed=distance(MODEL_MATRIX[3].xyz,MAIN_CAM_INV_VIEW_MATRIX[3].xyz);if(ed<lc.x*.5+lc.y*.5||(lc.w>0.&&ed>lc.w))VERTEX=vec3(0.);else if(lc.x<0.&&lc.w>0.)VERTEX*=1.-smoothstep(lc.z,lc.w,ed);}}
void fragment(){
 vec4 a=texture(atlas_alb,vec3(UV,layer));if(layer==10.)a.rgb=mix(a.rgb,textureLod(atlas_alb,vec3(UV,10.),6.).rgb,.10);vec4 n=texture(atlas_nra,vec3(UV,layer));
 // macro variation breaks tiling at distance
 float mv=texture(noise_tex,(wp.xz+wp.y*.7)*.017).r;vec3 alb=a.rgb*COLOR.rgb*var*(.80+.4*mv);{float mx=max(alb.r,max(alb.g,alb.b));if(mx>.40)alb*=(.40+.18*(1.-exp(-(mx-.40)/.18)))/mx;} // nothing painted is whiter than chalk in the sun
 float ao=COLOR.a;float inside=step(UV2.y,-.5);float ex=(1.-inside)*snow_ok*smoothstep(.12,.45,ao);
 // age: rain streaks down walls, moss and damp climbing from the soil, lichen on ledges. Only on old masonry and wood outdoors
 if(inside<.5&&((layer>7.5&&layer<18.5)||(layer>31.5&&layer<35.5)||layer>55.5)&&(length(wp.xz-vec2(512.,560.))>172.||wp.x>642.)){float inc=smoothstep(640.,720.,length(wp.xz-vec2(1180.,330.)));float vert=1.-smoothstep(.35,.75,abs(wn.y));float bx=smoothstep(.35,.65,abs(wn.x)/(abs(wn.x)+abs(wn.z)+1e-4));vec2 q0=vec2(wp.z,wp.y),q1=vec2(wp.x,wp.y);
  float st=mix(texture(noise_tex,q1*vec2(.047,.0075)).r,texture(noise_tex,q0*vec2(.047,.0075)).r,bx);float st2=mix(texture(noise_tex,q1*vec2(.137,.013)).r,texture(noise_tex,q0*vec2(.137,.013)).r,bx);alb*=1.-vert*(.34*smoothstep(.48,.74,st)+.20*smoothstep(.52,.75,st2));
  float gd=wp.y-gh(wp.xz);float mn=texture(noise_tex,mix(q1,q0,step(.5,bx))*.19).r;float lo=smoothstep(3.2,.0,gd+(mn-.5)*5.)*step(-2.,gd);float led=smoothstep(.55,.85,wn.y)*smoothstep(.44,.62,mn);float mo=clamp(lo*smoothstep(.36,.60,mn)+led*.8,0.,1.)*inc*(1.-snowline(wp))*(1.-smoothstep(560.,460.,length(wp.xz-vec2(1050.,-960.))));
  alb=mix(alb,mix(vec3(.060,.068,.026),vec3(.135,.130,.055),a.a),mo*.78*step(-3072.,wp.x));alb*=1.-.35*smoothstep(1.2,.0,gd)*step(-1.,gd)*vert;}
 vec2 nx=n.xy*2.-1.;float rough=n.b;
 vec2 d1=dFdx(UV),d2=dFdy(UV);float near_=1.-smoothstep(4.,11.,length(VERTEX));if(near_>.01&&fine>0.){vec4 n2=textureGrad(atlas_nra,vec3(UV*4.7+.31,layer),d1*4.7,d2*4.7);float h2=textureGrad(atlas_alb,vec3(UV*4.7+.31,layer),d1*4.7,d2*4.7).a;nx+=(n2.xy*2.-1.)*.55*near_*fine;rough=clamp(rough+(n2.b-n.b)*.4*near_,.03,1.);alb*=1.+(h2-.5)*.34*near_*fine;} // the same stuff again, five times finer, for whoever puts his nose to it
 float metal=METAL[int(layer)];weather(alive>.5?vec3(wp.x,-900.,wp.z):wp,wn,ex,a.a,alb,rough,metal,nx,TIME);
 vec3 dp1=dFdx(VERTEX),dp2=dFdy(VERTEX);vec3 p2=cross(dp2,NORMAL),p1=cross(NORMAL,dp1);vec3 T=p2*d1.x+p1*d2.x,Bt=p2*d1.y+p1*d2.y;float im=inversesqrt(max(max(dot(T,T),dot(Bt,Bt)),1e-12));
 if(edge>.5&&wear>0.){float en=texture(noise_tex,UV*.83+wp.y*.05).r;float ew=smoothstep(.30,.62,en)*wear*smoothstep(.25,.6,ao);alb=mix(alb,alb*(1.55-.35*metal)+vec3(.030,.028,.024)*(1.-metal),ew*.75);rough=mix(rough,rough*mix(.92,.55,metal),ew);nx*=1.-.5*ew;} // corners are where hands, weather and swords get to
 bool ice=layer==30.&&COLOR.b>.985; // tinted full blue: glacier ice
 float rim=0.;if(ice){vec3 V=normalize(CAMERA_POSITION_WORLD-wp);rim=pow(clamp(1.-abs(dot(wn,V)),0.,1.),2.);float cr=texture(noise_tex,wp.xz*.21+wp.y*vec2(.13,.17)).r;alb=mix(vec3(.05,.20,.34),vec3(.42,.70,.86),clamp(rim*.8+smoothstep(.45,.62,cr)*.35+COLOR.r*.25,0.,1.));rough=.12+.25*cr;metal=0.;nx+=(cr-.5)*.5;}
 NORMAL=normalize(NORMAL*max(sqrt(1.-min(dot(nx,nx),.96)),.2)+(T*nx.x-Bt*nx.y)*im);
 // grime gathers in occluded corners
 alb*=mix(vec3(.62,.58,.56),vec3(1.),smoothstep(.15,.75,ao));
 ALBEDO=alb;ROUGHNESS=rough;METALLIC=metal;SPECULAR=.45;AO=ao*n.a;AO_LIGHT_AFFECT=.35;
 float em=max(UV2.y,0.)*(ice?.45+rim:1.);
 if(layer==20.&&UV2.y>.745&&UV2.y<.845&&abs(wn.y)<.4&&inside<.5){ // the windows of houses: leaded panes, each set a little crooked, and a room behind them. Dark by day, with the sky in them; lit when it gets dark
  vec3 tn=normalize(vec3(wn.z,0.,-wn.x)+1e-5);vec2 q=vec2(dot(wp,tn),wp.y);vec3 V=normalize(wp-CAMERA_POSITION_WORLD);float dn=max(-dot(V,wn),.12);vec2 cell=vec2(.23,.31);vec2 id=floor(q/cell);vec2 fr=(fract(q/cell)-.5)*cell;vec2 fw=fwidth(q);
  vec2 e2=cell*.5-abs(fr);float fade=smoothstep(.16,.05,max(fw.x,fw.y));float lead=(1.-smoothstep(.007,.007+max(max(fw.x,fw.y),.003),min(e2.x,e2.y)))*fade;float hv=h12(id*1.37+floor(MODEL_MATRIX[3].xz));
  vec3 tilt=tn*(hv-.5)*.07+vec3(0.,(fract(hv*7.13)-.5)*.07,0.)+tn*fr.x*.20+vec3(0.,fr.y*.16,0.);
  vec2 bk=q+vec2(dot(V,tn),V.y)/dn*2.4;float who=h12(floor(MODEL_MATRIX[3].xz*1.7)+floor(q/3.1));float up=fract(bk.y/2.9);float wall_=.42+.5*smoothstep(1.1,.0,length((fract(bk/vec2(2.7,2.9))-vec2(.5,.62))*vec2(2.7,2.9)));
  vec2 sq=vec2(.62,.5);float shelf=step(.45,h12(floor(bk/sq)+3.1))*step(up,.62);wall_*=mix(1.,.38+.3*h12(floor(bk/vec2(.13,.5))),shelf);wall_*=.72+.5*texture(noise_tex,bk*.21).r; // somebody's shelves against the far wall, a lamp somewhere
  float cur=smoothstep(.46,.54,texture(noise_tex,vec2(q.x*.9,who*7.)).r)*step(.55,who);wall_=mix(wall_,.62+.20*sin(q.x*46.),cur*.7*fade);wall_=mix(.62,wall_,fade);
  float on=mix(.014,1.,smoothstep(.12,.6,night))*(who>.86?.16:1.);vec3 lampc=COLOR.rgb*vec3(1.,.92,.84);em=0.;ALBEDO=mix(vec3(.010,.015,.020)+lampc*.006*wall_,vec3(.045,.042,.040),lead);ROUGHNESS=mix(.12,.5,lead);METALLIC=lead*.6;SPECULAR=mix(.38,.45,lead);
  NORMAL=normalize((VIEW_MATRIX*vec4(normalize(wn+tilt*fade*(1.-lead)),0.)).xyz);em=UV2.y*1.05*wall_*on*(1.-lead*.93)*(.9+.2*hv)/((.72+1.88*night)*(.75+.25*a.a))*mix(1.,2.3,night);AO=max(ao,.6);alb=vec3(0.);}if(wp.y>3150.&&abs(UV2.y-.5)<.03&&COLOR.b>COLOR.r*1.15&&COLOR.g>COLOR.r){float dk=1.-clamp((roof_v.w-3260.)/1000.,0.,1.);em*=mix(1.,.05,dk);ALBEDO*=mix(vec3(1.),vec3(.10,.15,.30),dk);} // the panes of a home show the hour outside
 if(layer==20.&&UV2.y>.86&&COLOR.r>COLOR.b*1.35&&inside<.5)em*=mix(.10,1.,smoothstep(.08,.45,night)); // lanterns are lit at dusk
 EMISSION=COLOR.rgb*em*(.72+1.88*night)*(.75+.25*a.a)+alb*cityglow(wp,wn)*ao*(1.-inside)+alb*ao*inside*gi_fill*vec3(1.,.90,.78)*(.8+.35*wn.y);
}
