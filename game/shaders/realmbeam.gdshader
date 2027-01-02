shader_type spatial;
// light that runs along a beam in the realms (scripts/realms.gd): threads winding round one another, brighter in the middle, thinning out towards the far end
render_mode unshaded,cull_disabled,blend_add,depth_draw_never,shadows_disabled,fog_disabled; // fog would paint the whole of it its own colour
global uniform sampler2D noise_tex:repeat_enable,filter_linear_mipmap;global uniform float night;
uniform vec3 tint=vec3(.6,.8,1.);uniform float len=100.;uniform float wide=4.;uniform float soft=0.;varying float d;
void vertex(){d=UV.y;}
void fragment(){float y_=clamp(UV.y*2.,0.,1.);float v=UV.y*len/(wide*9.);float t=TIME;
 float a=texture(noise_tex,vec2(UV.x+v*.06,v*.11+t*.13)).r,b=texture(noise_tex,vec2(UV.x*2.-v*.05,v*.23+t*.29)).r;float n=a*.6+b*.4;
 float th=smoothstep(.07,0.,abs(n-.5))+.5*smoothstep(.34,.64,n);float rim=abs(dot(normalize(NORMAL),normalize(VIEW)));float core=pow(rim,2.2);
 float pulse=pow(.5+.5*sin(UV.y*len*.02+t*1.9),8.);float ends=smoothstep(0.,.03,UV.y)*smoothstep(0.,.05,1.-UV.y);ends=mix(ends,smoothstep(0.,.75,UV.y),step(900.,len));
 if(soft>0.){float s_=pow(rim,2.8)*(.55+.9*texture(noise_tex,vec2(UV.x*.5+t*.006,v*.03)).r)*smoothstep(0.,.35,y_)*smoothstep(0.,.55,1.-y_)*exp(-length(VERTEX)*.00035)*smoothstep(6.,70.,length(VERTEX));ALBEDO=tint*s_*soft*(.02+.98*night);}else{
 float dist=length(VERTEX);ALBEDO=mix(tint*tint,vec3(1.),.18*th*core)*(.20+.85*th+.8*pulse*core)*core*ends*(.42+.55*night)*exp(-dist*.00009);}}
