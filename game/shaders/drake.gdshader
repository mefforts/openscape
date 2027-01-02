shader_type spatial;
// The two that live in the sky (scripts/drakes.gd). The model lies straight along -Z; sp holds the body's line behind the head every three metres, uq which way is up there
render_mode cull_disabled,diffuse_burley;
#include "res://shaders/common.gdshaderinc"
#include "res://shaders/cel.gdshaderinc"
uniform vec3 sp[56];uniform vec3 uq[56];
varying flat float layer;varying float u;varying vec3 col;
void vertex(){u=max(-VERTEX.z,0.);float f=min(u/3.,51.99);int i=int(f);float t=f-float(i);vec3 a=sp[max(i-1,0)],b=sp[i],c=sp[i+1],d=sp[i+2];if(i==0)a=2.*b-c;
 vec3 p=.5*(2.*b+(c-a)*t+(2.*a-5.*b+4.*c-d)*t*t+(3.*b-a-3.*c+d)*t*t*t);vec3 z=-normalize((c-a)+(4.*a-10.*b+8.*c-2.*d)*t+(9.*b-3.*a-9.*c+3.*d)*t*t);
 vec3 y=mix(uq[i],uq[i+1],t);y=normalize(y-z*dot(y,z));vec3 x=cross(y,z);vec3 v=VERTEX;
 float loose=smoothstep(3.6,9.,abs(v.x))+smoothstep(4.6,9.,abs(v.y))*.6+smoothstep(130.,150.,u)*1.6;v.xy+=vec2(sin(TIME*1.5+u*.21+v.y*.3),cos(TIME*1.2+u*.17+v.x*.2))*loose*.55; // what streams, streams
 float br=1.+.018*sin(TIME*.7-u*.05);VERTEX=p+x*v.x*br+y*v.y*br;NORMAL=normalize(x*NORMAL.x+y*NORMAL.y+z*NORMAL.z);layer=floor(UV2.x+.5);col=COLOR.rgb;}
void fragment(){vec4 a=texture(atlas_alb,vec3(UV,layer));vec4 n=texture(atlas_nra,vec3(UV,layer));a.rgb=mix(a.rgb,textureLod(atlas_alb,vec3(UV,layer),7.).rgb,.5);vec3 alb=a.rgb*col;if(!FRONT_FACING)NORMAL=-NORMAL;
 float fr=pow(1.-clamp(dot(NORMAL,VIEW),0.,1.),2.6);float run=pow(.5+.5*sin(u*.085+TIME*1.1),5.);float far_=smoothstep(200.,2600.,length(VERTEX));
 ALBEDO=alb;ROUGHNESS=mix(.42,n.b,.4);METALLIC=layer==24.?.7:.0;SPECULAR=.55;AO=COLOR.a;AO_LIGHT_AFFECT=.3;
 vec3 hue=col/max(max(col.r,max(col.g,col.b)),.02);EMISSION=col*max(UV2.y,0.)*(1.1+1.5*run)*(1.+1.5*night)+hue*fr*mix(.16,.34,night)+alb*(.10+.10*far_+run*.10+.20*night)*smoothstep(0.,60.,u+20.);}
