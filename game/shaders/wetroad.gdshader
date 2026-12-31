shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never,shadows_disabled;
// The mirror that lies in wet streets. One flat sheet floats above the whole city; each pixel of it finds the ground behind it, and where that is road or
// pavement with water on it, walks along the reflected ray through the picture. It sees only what is on the screen, so a miss turns to the dark of the street, not to sky.
#include "res://shaders/common.gdshaderinc"
#include "res://shaders/street_surface.gdshaderinc"
uniform sampler2D scr : hint_screen_texture,filter_linear_mipmap,repeat_disable;
uniform sampler2D dep : hint_depth_texture,filter_nearest,repeat_disable;
uniform float ground=6.;uniform int steps=26;
float ld(vec2 u,mat4 inv){vec4 p=inv*vec4(u*2.-1.,textureLod(dep,u,0.).r,1.);return -p.z/p.w;}
void fragment(){
 vec4 v4=INV_PROJECTION_MATRIX*vec4(SCREEN_UV*2.-1.,textureLod(dep,SCREEN_UV,0.).r,1.);vec3 v=v4.xyz/v4.w;vec3 w=(INV_VIEW_MATRIX*vec4(v,1.)).xyz;float d=-v.z;
 float up=w.y-ground;vec2 cc=w.xz-vec2(1180.,330.);
 if(up<-.12||up>.31||d>190.||length(cc)>760.||w.z<-420.)discard;
 vec2 q=mod(cc+50.,100.)-50.;vec2 aq=abs(q);float rx=step(aq.x,8.),rz=step(aq.y,8.);float inter=rx*rz;float x=rx>rz?q.x:q.y,y=rx>rz?q.y:q.x;float px=d*.0016/max(.05,abs(normalize((INV_VIEW_MATRIX*vec4(v,0.)).xyz).y));
 float film,pool;vec3 n=vec3(0.,1.,0.);
 if(max(rx,rz)>.5&&up<.12){float wet=max(wetness,.66*night);vec2 k=street_wet(w.xz,x,y,inter,wet,px);film=k.x*max(night,smoothstep(.02,.3,wetness));pool=k.y;}
 else{float e=min(aq.x,aq.y);if(e>13.5||up<.08)discard;float pn=texture(noise_tex,w.xz*.031).r;float wet=max(wetness,.30*night);film=wet*.55;pool=wetness*smoothstep(.62-.2*wetness,.72-.2*wetness,pn);}
 if(film+pool<.02)discard;
 vec4 nn=texture(noise_tex,w.xz*vec2(.83,.71));n.xz+=(nn.ba-.5)*mix(.075,.010,pool);n.xz+=ripples(w.xz,TIME)*raining*.09*smoothstep(30.,8.,d);n=normalize(n);
 vec3 V=normalize(v),N=normalize((VIEW_MATRIX*vec4(n,0.)).xyz),R=reflect(V,N);float nv=clamp(-dot(V,N),0.,1.);float fr=.16+.84*pow(1.-nv,3.);
 float hit=0.;vec3 rc=vec3(0.);float st=.16+d*.020;vec3 s=v+R*st*(.4+h12(FRAGCOORD.xy));
 for(int i=0;i<steps;i++){s+=R*st;st*=1.19;if(s.z>-.05)break;vec4 c=PROJECTION_MATRIX*vec4(s,1.);vec2 u=c.xy/c.w*.5+.5;if(u.x<0.||u.x>1.||u.y<0.||u.y>1.)break;float g=ld(u,INV_PROJECTION_MATRIX);float df=-s.z-g;
  if(df>0.&&(df<st*1.8+.3||g>300.)){vec3 a=s-R*st/1.19,b=s;for(int j=0;j<4;j++){vec3 m=(a+b)*.5;c=PROJECTION_MATRIX*vec4(m,1.);u=c.xy/c.w*.5+.5;if(-m.z>ld(u,INV_PROJECTION_MATRIX))b=m;else a=m;}
   float far=distance(b,v);float spread=mix(.16,.02,pool);float lod=clamp(log2(1.+far/(far+d)*spread*VIEWPORT_SIZE.y*.22),0.,5.5);float len=spread*.30*far/(far+d);
   rc=textureLod(scr,u,lod).rgb*.40+textureLod(scr,u+vec2(0.,len*.5),lod).rgb*.22+textureLod(scr,u-vec2(0.,len*.5),lod).rgb*.22+textureLod(scr,u+vec2(0.,len),lod+.7).rgb*.08+textureLod(scr,u-vec2(0.,len),lod+.7).rgb*.08;
   vec2 ed=smoothstep(vec2(0.),vec2(.07),u)*smoothstep(vec2(0.),vec2(.10),1.-u);hit=ed.x*ed.y;break;}}
 // nothing near in the way: the ray ends in whatever stands far off in that direction, if the picture holds it
 if(hit<.99&&R.z<-.02){vec4 c=PROJECTION_MATRIX*vec4(v+R*900.,1.);vec2 u=c.xy/c.w*.5+.5;vec2 ed=smoothstep(vec2(0.),vec2(.07),u)*smoothstep(vec2(0.),vec2(.10),1.-u);float g=ld(u,INV_PROJECTION_MATRIX);float k=ed.x*ed.y*smoothstep(d*1.2,d*2.+20.,g)*(1.-hit);
  if(k>.0){float spread=mix(.16,.02,pool);float lod=clamp(log2(1.+spread*VIEWPORT_SIZE.y*.18),0.,5.5);vec3 f=textureLod(scr,u,lod).rgb*.5+textureLod(scr,u+vec2(0.,spread*.13),lod).rgb*.25+textureLod(scr,u-vec2(0.,spread*.13),lod).rgb*.25;rc=(rc*hit+f*k)/(hit+k);hit+=k;}}
 vec3 miss=mix(vec3(.30,.33,.38),vec3(.012,.014,.034),night)*(.6+.4*raining);rc=mix(miss,rc,hit);
 float a=mix(film*.62,.93,pool)*fr;ALBEDO=rc*mix(1.15,1.,pool);ALPHA=clamp(a,0.,1.)*mix(.75,1.,hit)*smoothstep(190.,130.,d);}
