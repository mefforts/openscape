shader_type spatial;
// light hanging in the air round the ring: one soft camera-facing sprite per span, brightest from dusk to dawn
render_mode unshaded,blend_add,depth_draw_never,cull_disabled,fog_disabled,shadows_disabled;
global uniform float night;global uniform sampler2D noise_tex:repeat_enable,filter_linear_mipmap;
uniform sampler2D dep:hint_depth_texture,filter_nearest;
varying float k;varying float vd;varying vec3 ctr;
void vertex(){ctr=MODEL_MATRIX[3].xyz;vec3 c=(VIEW_MATRIX*vec4(ctr,1.)).xyz;float s=length(MODEL_MATRIX[0].xyz);vd=-c.z;k=COLOR.r*smoothstep(120.,420.,length(c));POSITION=PROJECTION_MATRIX*vec4(c+vec3(VERTEX.xy*s,0.),1.);if(k<.003)POSITION=vec4(0.,0.,-2.,1.);}
void fragment(){vec2 q=UV*2.-1.;float r=dot(q,q);if(r>1.)discard;float z=texture(dep,SCREEN_UV).r;vec4 p=INV_PROJECTION_MATRIX*vec4(SCREEN_UV*2.-1.,z,1.);float sd=-p.z/p.w;float a=exp(-r*5.5)*smoothstep(1.,.35,r);a*=mix(1.,smoothstep(-60.,160.,sd-vd),step(1e-6,z));a*=.72+.56*texture(noise_tex,q*.16+ctr.xz*.0007+TIME*.004).r;
 ALBEDO=mix(vec3(1.,.78,.46),vec3(1.,.66,.28),night)*mix(.010,.12,night)*a*k;}
