shader_type spatial;
render_mode cull_back,diffuse_burley;
// loose stones: one tile of rocks laid around the viewer again and again, each finding its own height, slope, size and colour from the maps
#include "res://shaders/common.gdshaderinc"
#include "res://shaders/ground.gdshaderinc"
uniform float reach=60.; varying vec3 col; varying vec3 lp; varying float hot; varying vec2 wq;
void vertex(){vec2 p=MODEL_MATRIX[3].xz;float d=distance(p,CAMERA_POSITION_WORLD.xz);vec2 r=h22(p*5.31);float s=smoothstep(reach,reach*.6,d*(.7+.5*r.x));bool live=s>.01;hot=0.;
 if(live){vec2 uv=muv(p);vec4 a=textureLod(cover_a,uv,0.),b=textureLod(cover_b,uv,0.);float hy=gh(p);vec3 n=gn(p,1.5);float pn=textureLod(noise_tex,p*.021,0.).r;float clump=smoothstep(.42,.66,pn);float den;float big=pow(r.y,3.5);
  if(away(p)){vec2 cu=lcu(p);vec4 c2=textureLod(land_c,vec3(cu,2.),0.),c0=textureLod(land_c,vec3(cu,0.),0.);den=(.04+.34*clump)*(1.-c0.a*.7)+smoothstep(.86,.72,n.y)*.30;col=c2.rgb*c2.rgb*.6*(.7+.6*r.x);}
  else if(p.x<-3072.){float kn=vglow(p).a;den=(.18+.75*clump)*(1.-max(b.r,b.a)*2.)*(1.-b.b)*mix(1.,.45,b.g)+smoothstep(.80,.66,n.y)*.3;col=mix(mix(vec3(.105,.108,.098),vec3(.060,.055,.066),step(.55,r.x)),mix(vec3(.105,.075,.062),vec3(.050,.040,.040),step(.5,r.x)),kn);hot=step(.93,fract(r.x*7.3))*step(.02,max(kn,.0)+.3);if(b.r+b.a>.35)den=0.;}
  else{float sb=lawn(p);float sand=smoothstep(.25,.6,a.a);den=(.05+.42*clump)*(a.r*.35+a.g*.55+a.b*.30+sand*.55+b.g*1.1)*(1.-b.b*3.)*(1.-sb)*(1.-b.a)+smoothstep(.86,.72,n.y)*.30*(1.-b.b);col=mix(vec3(.150,.140,.120),vec3(.095,.092,.086),r.x);col=mix(col,mix(vec3(.30,.155,.095),vec3(.22,.12,.08),r.x),sand*smoothstep(4.,9.,hy)*step(300.,p.x));col=mix(col,vec3(.24,.22,.18),smoothstep(3.,.5,hy)*.7);}
  live=fract(r.x*13.7+r.y)<den&&hy>-.4&&n.y>.55;if(live&&away(p)){float w=lway(p).x;live=w>2.2||(w>.02&&r.y<.35);}
  if(live){s*=mix(.035,.24,big)*(.8+.4*r.x);float an=r.x*40.;vec3 v=VERTEX*vec3(1.,.62+.3*r.y,.75+.4*r.x);vec3 q=NORMAL;mat2 m=mat2(vec2(cos(an),sin(an)),vec2(-sin(an),cos(an)));v.xz=m*v.xz;q.xz=m*q.xz;v*=s;v.y+=s*.18-dot(n.xz,v.xz)/n.y;
   lp=VERTEX*2.+vec3(r*9.,0.);wq=p+v.xz;VERTEX=(inverse(MODEL_MATRIX)*vec4(vec3(p.x,hy,p.y)+v,1.)).xyz;NORMAL=normalize(mat3(inverse(MODEL_MATRIX))*q);col*=.8+.5*r.y;col*=mix(.55,1.,smoothstep(-.2,.6,v.y/s));}}
 if(!live)VERTEX=vec3(0.,-9999.,0.);}
void fragment(){vec4 t=texture(noise_tex,lp.xy*.31+lp.zz*.17);vec3 a=col*(.65+.7*t.r);float up=(INV_VIEW_MATRIX*vec4(NORMAL,0.)).y;a=mix(a,vec3(.60,.66,.74),snowfall*smoothstep(.3,.8,up));ALBEDO=a*mix(1.,.6,wetness);ROUGHNESS=mix(.88,.35,wetness);SPECULAR=.3;AO=.75;
 if(hot>.5){float k=texture(noise_tex,lp.xz*.045+lp.yy*.03,1.).r;float c=smoothstep(.022,.006,abs(k-.5));EMISSION=c*(wq.x<-6144.-300.-.22*wq.y?vec3(1.,.30,.03):vec3(.30,1.,.07))*1.3;}}
