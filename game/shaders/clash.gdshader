shader_type spatial;
// where the two rivers meet: two bowls of thrown light, back to back; a ring that runs out across the roads each time one of them gives way. UV.x round, UV.y outward; COLOR.a: 0 the bowl, 1 the ring
render_mode unshaded,cull_disabled,blend_add,depth_draw_never,shadows_disabled,fog_disabled;
global uniform sampler2D noise_tex:repeat_enable,filter_linear_mipmap;global uniform float night;
uniform float clock=0.;uniform float front=0.;uniform float flare=0.;uniform float since=9.;uniform vec3 won=vec3(1.);
varying float ring;varying vec3 col;
void vertex(){ring=COLOR.a;col=COLOR.rgb;vec3 p=VERTEX;float u=UV.y;
 if(ring<.5){float side=sign(NORMAL.z);float n=textureLod(noise_tex,vec2(UV.x*2.,u*.25-clock*.35+side*.2),0.).r;float R=(1.+.55*flare)*(.72+.56*n);p.xy=VERTEX.xy*R;p.z=side*(.4+u*u*17.*(1.+.5*flare)*(.7+.6*n))+front;}
 else{float R=since*(118.-since*9.);p=vec3(VERTEX.x*R,VERTEX.y*(2.+since*5.)-since*since*1.1,VERTEX.z*R);p.z+=front;}
 VERTEX=p;if(ring>.5&&since>3.2)VERTEX=vec3(0.);}
void fragment(){float u=clamp(UV.y,0.,1.);if(ring<.5){float a=texture(noise_tex,vec2(UV.x*6.,u*.55-clock*1.5)).r,b=texture(noise_tex,vec2(UV.x*13.+.4,u*.9-clock*2.6)).r;float f=smoothstep(.42,.74,a*.62+b*.46)*pow(1.-u,1.35);float c=exp(-u*9.);
  ALBEDO=(col*f*1.5+mix(col,vec3(1.),.7)*(smoothstep(.62,.84,a*.6+b*.5)*pow(1.-u,2.)*1.2+c*1.6))*(.9+1.9*flare)*(1.+.25*night);}
 else{float y=UV.y*2.-1.;float n=texture(noise_tex,vec2(UV.x*9.,y*.2+clock*.5)).r;float f=exp(-y*y*6.)*smoothstep(.28,.7,n+.2*(1.-abs(y)));ALBEDO=won*f*exp(-since*1.15)*1.5*smoothstep(0.,.12,since)*(1.+.2*night);}}
