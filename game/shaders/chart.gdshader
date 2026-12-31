shader_type canvas_item;
// the survey map redrawn as an old chart: ink on hide, tinted by land, with wave lines following every shore
uniform bool wide=false; // the chart of the wide world is square and says in its alpha what is dry
uniform sampler2D stain:repeat_enable,filter_linear_mipmap;
float wat(vec4 c){return wide?smoothstep(.75,.25,c.a):smoothstep(.02,.10,c.b-max(c.r,c.g));}
void fragment(){vec2 px=TEXTURE_PIXEL_SIZE;vec4 c4=texture(TEXTURE,UV);vec3 c=c4.rgb;float w=wat(c4);
 vec4 n=texture(stain,UV*vec2(1.8,.9));vec4 n2=texture(stain,UV*vec2(7.4,3.7)+.3);vec3 hide=mix(vec3(.62,.52,.37),vec3(.78,.68,.50),n.r)*(.90+.16*n2.g);
 float edge=0.;float sea=0.;for(int i=0;i<12;i++){float a=float(i)*.5236;vec2 d=vec2(cos(a),sin(a));edge+=abs(wat(texture(TEXTURE,UV+d*px*(wide?1.1:2.2)))-w);for(int k=1;k<4;k++)sea+=1.-wat(texture(TEXTURE,UV+d*px*(14.*float(k)+2.*n2.r)*(wide?.55:1.)));}
 edge=clamp(edge/6.,0.,1.);sea/=36.; // how much land is near, for the wave lines
 float l=dot(c,vec3(.3,.59,.11));vec3 land=hide*mix(vec3(1.),c/max(l,.04),wide?.80:.28)*(.52+1.05*smoothstep(.0,.62,wide?l*.8+.12:l));
 float line=smoothstep(.10,.0,abs(fract(sea*7.)-.5)-.03)*smoothstep(.0,.06,sea)*smoothstep(.62,.40,sea);vec3 water=hide*vec3(.50,.60,.66)*(1.-.34*line);
 vec3 o=mix(land,water,w);o=mix(o,vec3(.10,.07,.045),edge*.85);
 vec2 g=abs(fract(UV*(wide?vec2(8.):vec2(16.,8.)))-.5);o*=1.-.10*smoothstep(.494,.499,max(g.x,g.y));
 vec2 q=abs(UV-.5)*2.;if(!wide)q.x=1.-(1.-q.x)*2.;float ed=max(q.x,q.y)+(n2.r-.5)*.05+(n.g-.5)*.10;o*=mix(1.,.38,smoothstep(.86,1.02,ed));COLOR=vec4(o*.92,smoothstep(1.03,.985,ed));}
