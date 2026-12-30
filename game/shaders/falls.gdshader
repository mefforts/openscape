shader_type spatial;
// falling water: long strands that tear apart on the way down, ragged at both edges, white where it breaks
render_mode cull_disabled,depth_draw_never,diffuse_burley;
global uniform sampler2D noise_tex:repeat_enable,filter_linear_mipmap;global uniform float night;global uniform vec3 wind;
varying float hw;varying float sd;
void vertex(){hw=UV2.x;sd=UV2.y;float t=UV.y*clamp(hw*.35,.06,1.);VERTEX.z+=(sin(UV.x*9.+TIME*3.+sd*20.)*.22+sin(TIME*.9+t*4.)*.3)*t;VERTEX.x+=sin(TIME*.7+UV.y*5.+sd*9.)*.35*t*UV.y;}
void fragment(){float m=hw*UV.x*.115+sd;float v=sqrt(UV.y);
 float a=texture(noise_tex,vec2(m*1.0,v*.42-TIME*.34)).r;float b=texture(noise_tex,vec2(m*3.1+.4,v*.75-TIME*.62)).g;float c=texture(noise_tex,vec2(m*7.+.1,v*1.6-TIME*1.05)).r;
 float str=a*.46+(1.-b)*.34+c*.24;float f=smoothstep(.36,.66,str);
 float e=min(UV.x,1.-UV.x)*2.;float rag=smoothstep(.02,.42+.3*UV.y,e*(1.+.0)+(str-.5)*(1.15+.5*UV.y)*smoothstep(1.,.3,e));
 float tear=mix(1.,smoothstep(.34,.60,str),smoothstep(.25,.95,UV.y)*.75);float lip=smoothstep(0.,.05,UV.y);
 ALBEDO=mix(vec3(.20,.34,.35),vec3(.74,.79,.80),clamp(f*(.55+.45*UV.y)+.25*UV.y,0.,1.));ALPHA=clamp(rag*tear*lip*(.60+.40*f)*smoothstep(1.,.90,UV.y),0.,1.);ROUGHNESS=.4;SPECULAR=.35;BACKLIGHT=vec3(.22,.25,.24);EMISSION=ALBEDO*.05*(1.-night*.75);}
