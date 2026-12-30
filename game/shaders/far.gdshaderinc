// light for the far distance, baked by tools/farlight.py: takes over where the real shadow maps end
global uniform sampler2DArray far_tex : filter_linear,repeat_disable; // 0,1 horizon from the ground; 2,3 from the treetops; 4 canopy cover, canopy height, open sky
global uniform vec4 far_wa; global uniform vec4 far_wb; // blend between the two baked directions either side of the sun (or the moon)
global uniform vec4 far_sun_; // direction to the light; w = how dark its far shadows fall
global uniform vec4 far_col; // its colour and strength; a = where the real shadows end
global uniform vec4 far_amb; // average sky light; a = fog density
global uniform vec4 far_fog; // fog colour
float far_shadow(vec2 p,float layer){if(away(p))return mix(1.,llit(p).r,far_sun_.w);vec2 u=muv(p);float h=dot(texture(far_tex,vec3(u,layer)),far_wa)+dot(texture(far_tex,vec3(u,layer+1.)),far_wb);return mix(1.,smoothstep(-.030,.035,far_sun_.y-h),far_sun_.w);}
float far_mix(float d){return smoothstep(far_col.a*.62,far_col.a*.92,d);}
