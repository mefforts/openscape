global uniform sampler2D height_tex : filter_linear_mipmap,repeat_disable;
global uniform sampler2D cover_a : filter_linear,repeat_disable;
global uniform sampler2D cover_b : filter_linear,repeat_disable;
global uniform mat4 hole_a; global uniform mat4 hole_b; // where a cave comes up (caves.gd): circles of x, z and radius in which there is no land
bool hol(vec2 p,float more){for(int i=0;i<4;i++){vec2 d=p-hole_a[i].xy,e=p-hole_b[i].xy;float r=hole_a[i].z,s=hole_b[i].z;if((r>0.&&dot(d,d)<(r+more)*(r+more))||(s>0.&&dot(e,e)<(s+more)*(s+more)))return true;}return false;}
float lawn(vec2 p){return smoothstep(178.,140.,length(p-vec2(512.,560.)));} // the suburb keeps mown grass and asphalt
float gh(vec2 p){return away(p)?lh(p):textureLod(height_tex,muv(p),0.).r;}
vec3 gn(vec2 p,float e){return normalize(vec3(gh(p-vec2(e,0.))-gh(p+vec2(e,0.)),2.*e,gh(p-vec2(0.,e))-gh(p+vec2(0.,e))));}
// Saltglass keeps a finger of still water on its salt, Frostmarch sheets of blue ice: how much of that lies here. Nothing grows on either
float sheet(vec2 p,out float rim){rim=0.;int z=int(texelFetch(land_c,ivec3(clamp(ivec2(lcu(p)*512.),ivec2(0),ivec2(511)),3),0).a*255.+.5)&31;if(z!=3&&z!=5)return 0.;const float K=1./8192.;
 float a=textureLod(noise_tex,p*11.*K,0.).g*.56+textureLod(noise_tex,p*43.*K+.3,0.).r*.34+textureLod(noise_tex,p*190.*K,0.).r*.10;float f=smoothstep(.965,.992,gn(p,6.).y);rim=smoothstep(.445,.495,a)*f;return smoothstep(.497,.507,a)*f;}
