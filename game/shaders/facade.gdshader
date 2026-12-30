shader_type spatial;
render_mode cull_back,diffuse_burley;
#include "res://shaders/common.gdshaderinc"
// UV metres on the wall. UV2.x = style 0..4, UV2.y = seed. Every window opens on a ray-traced furnished room.
varying vec3 wp; varying vec3 wn; varying flat float iseed; varying flat float style;
void vertex(){wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;wn=normalize(mat3(MODEL_MATRIX)*NORMAL);iseed=floor(h12(floor(MODEL_MATRIX[3].xz))*91.)+UV2.y;style=floor(UV2.x+.5);}
void fragment(){
 vec2 rm=style<.5?vec2(3.4,3.6):style<1.5?vec2(2.2,3.4):style<2.5?vec2(5.,3.8):style<3.5?vec2(1.6,3.6):vec2(3.,3.2);
 vec2 g=UV/rm;vec2 id=floor(g);vec2 f=fract(g);vec2 fw=fwidth(g);float far=clamp(max(fw.x,fw.y)*2.2-.25,0.,1.);
 vec4 mg=style<.5?vec4(.09,.09,.16,.10):style<1.5?vec4(.16,.16,.22,.12):style<2.5?vec4(.03,.03,.24,.06):style<3.5?vec4(.05,.05,.05,.05):vec4(.22,.22,.28,.16);
 vec2 e=smoothstep(mg.xz-fw,mg.xz+fw,f)*smoothstep(mg.yw-fw,mg.yw+fw,1.-f);float win=e.x*e.y;float mull=style<2.5?smoothstep(.012+fw.x,.012,abs(f.x-.5)):0.;win*=1.-mull;
 vec3 dp1=dFdx(VERTEX),dp2=dFdy(VERTEX);vec2 d1=dFdx(UV),d2=dFdy(UV);vec3 p2=cross(dp2,NORMAL),p1=cross(NORMAL,dp1);vec3 T=normalize(p2*d1.x+p1*d2.x),Bt=normalize(p2*d1.y+p1*d2.y);
 vec3 V=vec3(dot(-VIEW,T),dot(-VIEW,Bt),-dot(-VIEW,NORMAL));V.z=max(V.z,.02);
 float r=h12(id+iseed*7.7),r2=h12(id.yx*1.3+iseed*3.1+9.),fl=h12(vec2(id.y,iseed));
 // who is home. Offices light whole runs of a floor under one switch, flats light a room or two at a time, the stair core never sleeps, plant floors are dark
 float bs=h12(vec2(iseed,17.));float office=(style>1.5&&style<3.5)?1.:step(.72,bs);float run=mix(2.,5.+floor(fl*5.),office);float wing=floor((id.x+floor(fl*7.))/run);
 float rw=h12(vec2(wing*3.7+iseed,id.y*1.9+iseed*.3));float late=mix(.30,.44,office)*mix(.55,1.35,h12(vec2(floor(id.y/5.),iseed+2.)));float on=step(rw,mix(.18,late,night))*step(r,mix(.72,.93,office));
 float plant=step(mod(id.y+floor(bs*9.),17.),.5);float core=step(abs(mod(id.x+floor(bs*13.),23.)-11.),.5);on=max(on*(1.-plant),core*(1.-plant)*night);
 // box-room intersection
 vec3 room=vec3(rm,4.);vec3 o=vec3(f*rm,0.);vec3 tt=(step(vec3(0.),V)*room-o)/V;float th=min(min(tt.x,tt.y),tt.z);vec3 h=o+V*th;vec3 hn=h/room;
 vec3 kin=office>.5?mix(vec3(.62,.82,.95),vec3(.96,.88,.70),step(.5,bs)):mix(vec3(.98,.62,.30),vec3(.95,.78,.52),step(.45,bs));vec3 pal=mix(kin*(.88+.24*r2),vec3(.96,.70,.42),step(.80,r2)*.6);
 pal=mix(pal,h12(vec2(iseed,2.))<.5?vec3(.25,.75,.98):vec3(.98,.32,.62),step(.955,h12(id*1.7+iseed+4.)));pal=mix(pal,vec3(.62,.86,.72),core*.8);vec3 wall=mix(vec3(.55),pal,.45)*(.55+.45*r);vec3 c=wall;
 if(th==tt.z){float pic=step(abs(hn.x-.5-.2*(r-.5)),.17)*step(abs(hn.y-.58),.14);c=mix(wall,pal.zxy*.8,pic);float sf=step(hn.y,.27)*step(abs(hn.x-.45),.33);c=mix(c,wall.brg*.3,sf);float dr=step(abs(hn.x-.86),.10)*step(hn.y,.66);c=mix(c,wall*.35,dr);}
 else if(th==tt.y){c=V.y>0.?mix(vec3(.75),vec3(3.2),step(length(hn.xz-.5),.17)):vec3(.24,.17,.12);}
 // a figure or plant standing in the room, on an inner card
 float tc=(1.5+r)/V.z;vec3 pc=o+V*tc;vec2 pu=vec2((pc.x/rm.x-.3-.4*r2)*rm.x,pc.y);float fig=step(tc,th)*step(.72,r2)*(step(length((pu-vec2(0.,1.62))*vec2(1.,.85)),.15)+step(abs(pu.x),.23-.05*abs(pu.y-.9))*step(pu.y,1.42));c=mix(c,vec3(.02),clamp(fig,0.,1.));
 float depthfall=1.-.45*hn.z;vec3 lit=c*pal*depthfall*(1.35+2.*r);lit*=mix(1.,.0,smoothstep(.0,.03,.12-abs(0.)))*0.+1.;float curt=step(f.x,.5)*step(.6,r2)+step(.5,f.x)*step(.8,r);curt*=step(abs(f.x-.5),.5)*step(.32,abs(f.x-.5));lit=mix(lit,pal*.35,curt*.8);
 vec3 avg=mix(vec3(.55),pal,.6)*pal*.62;vec3 inner=mix(lit,avg,far);float L=style<3.5?20.:18.;L=style<1.5&&style>.5?18.:style<2.5&&style>1.5?21.:L;
 vec2 su=UV/4.;vec4 a=texture(atlas_alb,vec3(su,L));vec4 nn=texture(atlas_nra,vec3(su,L));vec3 alb=a.rgb*COLOR.rgb;float rough=nn.b,metal=style>2.5?.4:0.;vec2 nx=nn.xy*2.-1.;
 // sill shadow and rain streaks
 float under=smoothstep(.14,.0,mg.z-f.y)*step(f.y,mg.z);alb*=1.-.35*under*(1.-far);alb*=.72+.5*texture(noise_tex,vec2(UV.x*.21,UV.y*.012)).r;weather(wp,wn,1.,a.a,alb,rough,metal,nx,TIME);
 float wa=mix(win,(1.-mg.x-mg.y)*(1.-mg.z-mg.w),far);nx*=(1.-win);nx+=(h22(id+3.)-.5)*.022*win;
 NORMAL=normalize(NORMAL+T*nx.x-Bt*nx.y);vec3 gl=mix(vec3(.015,.022,.03),vec3(.03,.045,.06),r);
 ALBEDO=mix(alb,gl,wa);ROUGHNESS=mix(rough,.05+.10*far,wa);METALLIC=mix(metal,.0,wa);SPECULAR=mix(.45,.9,wa);
 float neon=(style>1.5&&style<2.5)?smoothstep(.03+fw.y,.03,abs(f.y-.06))*step(fl,.22):0.;vec3 nc=r2*0.+mix(vec3(.1,.8,1.),vec3(1.,.15,.6),h12(vec2(iseed,2.)));
 // neon at the scale of the building: pinstripes climbing between the bays, and now and then a whole face that is a screen
 float ns=h12(vec2(iseed,31.));vec3 nk=ns<.5?vec3(.08,.72,1.):ns<.8?vec3(1.,.14,.55):vec3(1.,.42,.10);float bay=step(mod(id.x+.5,ns<.5?9.:6.),1.)*step(ns*10.-floor(ns*10.),.42);
 float pin=bay*smoothstep(.055+fw.x,.035,f.x)*(1.-smoothstep(.9,2.,fw.x));float run2=.55+.45*smoothstep(.35,.0,abs(fract(UV.y*.011-TIME*.09+ns)-.5));neon=max(neon,0.);
 float scr=step(.88,bs)*step(1.5,style)*night;vec2 sc=(id+.5)*rm;float w1=sin(sc.x*.10+TIME*.5+sin(sc.y*.055-TIME*.35)*2.2)+sin(sc.y*.075+TIME*.42+bs*40.);vec3 media=mix(mix(vec3(.02,.09,.55),vec3(.80,.035,.36),smoothstep(-1.2,1.1,w1)),vec3(1.,.42,.08),smoothstep(1.1,1.9,w1))*smoothstep(-2.1,-.4,w1);
 inner=mix(inner,media*.72,scr);on=max(on,scr);
 EMISSION=nk*pin*run2*(.4+3.4*night)+inner*wa*on*mix(.10,1.45,night)+c*.05*wa*(1.-on)*(1.-night)+nc*neon*(1.+3.*night)+alb*(cityglow(wp,wn)+vec3(.150,.105,.235)*night*(.62+.38*wn.y+.32*wn.x)*(.75+.5*smoothstep(150.,20.,wp.y)))*(1.-wa);AO=COLOR.a;AO_LIGHT_AFFECT=.35;}
