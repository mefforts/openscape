shader_type spatial;
render_mode cull_disabled,depth_draw_always,specular_schlick_ggx;
#include "res://shaders/common.gdshaderinc"
// still water under a roof. What hangs above it lies in it again, whether it is on the screen or not
uniform sampler2D scr : hint_screen_texture,filter_linear_mipmap,repeat_disable;
uniform sampler2D dep : hint_depth_texture,filter_nearest,repeat_disable;
uniform int look=0; uniform float roof=30.; uniform vec3 deep : source_color=vec3(.01,.05,.07); uniform vec3 glow : source_color=vec3(.1,.5,.8);
varying vec3 wp;
void vertex(){wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
float ld(vec2 uv,mat4 ip){float z=textureLod(dep,uv,0.).r;vec4 v=ip*vec4(uv*2.-1.,z,1.);return -v.z/v.w;}
void fragment(){vec2 p=wp.xz;float t=TIME;float vd=length(wp-CAMERA_POSITION_WORLD);vec2 n=((texture(noise_tex,p*.031+t*.006).ba-.5)+(texture(noise_tex,p*.13-t*.013).ba-.5)*.7)*.10;
 vec2 dr=vec2(0.);for(int i=0;i<2;i++){vec2 q=p*(.17+.11*float(i))+float(i)*5.3;vec2 c=floor(q);vec2 r=h22(c);float ph=fract(t*(.10+r.x*.07)+r.y);vec2 d=(fract(q)-.5-(r-.5)*.5)/(.17+.11*float(i));float l=length(d);dr+=d/max(l,.05)*sin((l-ph*3.2)*9.)*smoothstep(.55,.0,abs(l-ph*3.2))*(1.-ph)*.30;} // drops from above
 n+=dr*exp(-vd*.03);vec3 wn=normalize(vec3(n.x,1.,n.y));vec3 V=normalize(CAMERA_POSITION_WORLD-wp);float fr=mix(.03,1.,pow(1.-clamp(dot(V,wn),0.,1.),5.));
 if(look==3){ // fire
  vec2 q=p*.055;float a=texture(noise_tex,q+vec2(t*.006,-t*.004)).r,b=texture(noise_tex,q*2.7-vec2(t*.009,t*.005)+a*.12).r;float cr=smoothstep(.40,.62,a*.55+b*.45);ALBEDO=mix(vec3(.05,.02,.015),vec3(.02),cr);EMISSION=mix(vec3(.16,.014,.002),vec3(3.0,.62,.06),cr*cr*cr);ROUGHNESS=.8;}
 else{float bed=ld(SCREEN_UV,INV_PROJECTION_MATRIX),me=-VERTEX.z;vec2 off=wn.xz*.12*clamp(bed-me,0.,2.)/(1.+me*.1);vec2 ru=clamp(SCREEN_UV+off,.002,.998);float rb=ld(ru,INV_PROJECTION_MATRIX);if(rb<me){ru=SCREEN_UV;rb=bed;}float c=max(rb-me,0.);
  vec3 tr=exp(-c*vec3(.55,.16,.13));vec3 bg=textureLod(scr,ru,0.).rgb*tr+deep*(1.-tr);vec3 R=reflect(-V,wn);vec3 em=vec3(0.);
  if(look==0&&R.y>.02){vec3 h=wp+R*(roof/R.y);vec2 w=h.xz+h.y*vec2(.37,.21);for(int i=0;i<2;i++){float s=i==0?.62:1.25;vec2 c0=floor(w*s);vec2 r=h22(c0+float(i)*17.);float dn=smoothstep(.34,.62,texture(noise_tex,c0/s*.017+.2).r*.7+texture(noise_tex,c0/s*.05).r*.3);float d=length(fract(w*s)-.2-r*.6)/s;float sz=.07+.05*r.x+roof*.0012;em+=mix(vec3(.10,.75,1.5),vec3(.35,1.5,1.25),r.y)*step(r.x*.9+.05,dn)*smoothstep(sz,sz*.2,d)*(i==0?4.5:2.6)*(.65+.35*sin(t*(.6+r.x*1.3)+r.y*40.));}em+=glow*.05;em*=smoothstep(.02,.15,R.y);}
  if(look==4)em=mix(glow*.85,vec3(.16,.33,.62),sqrt(clamp(R.y,0.,1.)))*(1.-.9*night); // under the open sky
  // what is on the screen and hangs over the water
  vec3 o=VERTEX,r=normalize((VIEW_MATRIX*vec4(R,0.)).xyz);float s=.5+me*.01,l=0.;vec4 hit=vec4(0.);for(int i=0;i<26;i++){l+=s;s*=1.19;vec3 q=o+r*l;if(q.z>-.05)break;vec4 c4=PROJECTION_MATRIX*vec4(q,1.);vec2 u=c4.xy/c4.w*.5+.5;if(any(lessThan(u,vec2(0.)))||any(greaterThan(u,vec2(1.))))break;float z=ld(u,INV_PROJECTION_MATRIX);if(-q.z>z&&-q.z<z+s*1.6+.4){float a=l-s/1.19,b=l;for(int k=0;k<4;k++){float m=(a+b)*.5;vec3 w=o+r*m;vec4 d=PROJECTION_MATRIX*vec4(w,1.);if(-w.z>ld(d.xy/d.w*.5+.5,INV_PROJECTION_MATRIX))b=m;else a=m;}vec3 w=o+r*b;vec4 d=PROJECTION_MATRIX*vec4(w,1.);u=d.xy/d.w*.5+.5;vec2 e=smoothstep(vec2(0.),vec2(.08),u)*smoothstep(vec2(1.),vec2(.92),u);hit=vec4(textureLod(scr,u,0.).rgb,e.x*e.y);break;}}
  em=mix(em,hit.rgb,hit.a);
  ALBEDO=vec3(0.);ROUGHNESS=.10;SPECULAR=0.;EMISSION=bg*(1.-fr)+em*fr;NORMAL=normalize((VIEW_MATRIX*vec4(wn,0.)).xyz);}
}
