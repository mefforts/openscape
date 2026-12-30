shader_type spatial;
// running light: gold on the hallowed side, green past the middle of the span, orange in the burning country. UV.y runs along the flow, COLOR tints, UV2.y is strength
render_mode unshaded,cull_disabled,blend_add,depth_draw_never,shadows_disabled;
global uniform sampler2D noise_tex:repeat_enable,filter_linear_mipmap;global uniform float night;
varying vec3 wp;varying float st;varying float dd;
void vertex(){wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;st=max(UV2.y,.3);}
void fragment(){float t=TIME;float a=texture(noise_tex,vec2(UV.x*.5+wp.x*.004,UV.y*.16-t*.16)).r;float b=texture(noise_tex,vec2(UV.x*1.1+.3,UV.y*.41-t*.37)).r;float n=a*.6+b*.4;float f=smoothstep(.36,.62,n);float ln=smoothstep(.07,.0,abs(n-.5));float rim=1.-abs(dot(NORMAL,VIEW));
 vec3 c=COLOR.rgb;vec3 h=mix(c,vec3(1.),.55);float hz=exp(-length(wp-CAMERA_POSITION_WORLD)*.00022);ALBEDO=(c*(.30+f*.9)*(.65+.6*rim)+h*ln*ln*1.1)*st*(.85+.35*night)*hz*(.45+.55*COLOR.a);}
