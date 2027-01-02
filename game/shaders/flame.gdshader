shader_type spatial;
// a living flame: rising noise bitten out of a tongue shape. It turns about its own upright to face the camera.
render_mode unshaded,blend_premul_alpha,depth_draw_never,cull_disabled,shadows_disabled,fog_disabled;
global uniform sampler2D noise_tex:repeat_enable,filter_linear_mipmap;
varying vec3 wh;varying float lod;varying flat float fel;
void vertex(){wh=INSTANCE_CUSTOM.xyz;vec3 o=MODEL_MATRIX[3].xyz;fel=step(o.x,-3000.)*step(-300.,o.x+6144.+.22*o.z);vec3 d=CAMERA_POSITION_WORLD-o;float l=length(d);vec3 f=normalize(vec3(d.x,0.,d.z)+vec3(1e-4));vec3 r=vec3(f.z,0.,-f.x);vec3 u=normalize(mix(vec3(0.,1.,0.),cross(f,r),0.));
 lod=smoothstep(420.,300.,l/max(1.,wh.y*.6));vec3 w=o+r*VERTEX.x*wh.x*1.7+u*VERTEX.y*wh.y*1.25+f*min(.12,wh.x*.2);POSITION=PROJECTION_MATRIX*VIEW_MATRIX*vec4(w,1.);if(lod<.01)POSITION=vec4(0.,0.,-2.,1.);}
void fragment(){float x=(UV.x-.5)*1.7;float v=(1.-UV.y)*1.25;float s=wh.z*17.;float T=TIME*(1.15+.25*fract(s*3.1))/sqrt(max(wh.y,.35));float ax=wh.x/wh.y;
 vec2 p=vec2(x*ax,v);float n1=texture(noise_tex,p*vec2(.23,.15)+vec2(s,-0.)+vec2(0.,T*.30)).r;float n2=texture(noise_tex,p*vec2(.52,.30)+vec2(s*1.7,T*.62)).g;
 x+=(n1-.5)*v*.75/max(ax,.6);float body=1.-smoothstep(.30,.52,abs(x));float tall=(.42+1.05*texture(noise_tex,vec2(x*ax*.42+s*.3,T*.16)).r*smoothstep(.56,.05,abs(x)));
 float f=body*(tall-v)+.62*(n2-.52)*smoothstep(.0,.35,v)*smoothstep(.78,.35,abs(x)+v*.16)+.10*body-.25*smoothstep(.46,.72,abs(UV.x-.5)*1.7);f*=smoothstep(.0,.07,v+.03);float a=smoothstep(.0,.20,f);float hot=smoothstep(.25,.95,f);
 vec3 c=mix(vec3(.80,.10,.012),vec3(1.35,.40,.05),smoothstep(.05,.34,f));c=mix(c,vec3(1.75,.98,.30),hot);c=mix(c,vec3(c.g*.62+.02,c.r*1.05,c.b*.55+.02),fel);a*=lod;ALBEDO=c*a;ALPHA=a*.55;}
