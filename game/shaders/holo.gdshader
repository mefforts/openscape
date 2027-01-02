shader_type spatial;
render_mode unshaded,cull_disabled,blend_add,depth_draw_never,shadows_disabled,fog_disabled;
global uniform float night; uniform float swim=0.; varying vec3 lp;
void vertex(){lp=VERTEX;if(swim>0.){float z=VERTEX.z;VERTEX.x+=sin(z*.10-TIME*1.5)*swim*(.25+smoothstep(-20.,45.,z)*1.6);VERTEX.y+=sin(z*.05-TIME*.7)*swim*.4;}}
void fragment(){float f=pow(clamp(1.-abs(dot(NORMAL,VIEW)),0.,1.),1.7);float sl=.62+.38*sin(lp.y*5.+TIME*4.);float gl=step(.985,fract(sin(floor(lp.y*2.)*7.3+floor(TIME*9.))*331.));vec3 c=COLOR.rgb*(1.+.35*sin(lp.z*.12+TIME*.8));ALBEDO=c*(f*1.7+.20)*sl*(.30+1.0*night)*(1.+gl*1.5)*max(UV2.y,.5);}
