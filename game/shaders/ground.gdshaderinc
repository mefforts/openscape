global uniform sampler2D height_tex : filter_linear_mipmap,repeat_disable;
global uniform sampler2D cover_a : filter_linear,repeat_disable;
global uniform sampler2D cover_b : filter_linear,repeat_disable;
float lawn(vec2 p){return smoothstep(178.,140.,length(p-vec2(512.,560.)));} // the suburb keeps mown grass and asphalt
float gh(vec2 p){return away(p)?lh(p):textureLod(height_tex,muv(p),0.).r;}
vec3 gn(vec2 p,float e){return normalize(vec3(gh(p-vec2(e,0.))-gh(p+vec2(e,0.)),2.*e,gh(p-vec2(0.,e))-gh(p+vec2(0.,e))));}
