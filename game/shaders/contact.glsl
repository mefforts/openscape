#[compute]
#version 450
// contact.gd: shade where things meet, out of the depths of the finished picture alone. Two passes: a quarter of the pixels look about them, then every pixel takes the mean of sixteen that lie at its own depth
layout(local_size_x=8,local_size_y=8,local_size_z=1) in;
layout(set=0,binding=0) uniform sampler2D deep;
layout(set=0,binding=1,rg16f) uniform restrict writeonly image2D half_out;
layout(set=0,binding=2) uniform sampler2D half_in;
layout(set=0,binding=3,rgba16f) uniform restrict image2D pic;
layout(push_constant,std430) uniform P{vec2 size;vec2 inv;float near;float far;float reach;float force;int step_;float fade;float pad0;float pad1;} p;
float lin(float d){return p.near*p.far/(p.near+d*(p.far-p.near));}
vec3 at(vec2 uv,float z){return vec3((uv*2.-1.)*p.inv*z,z);}
vec3 get(vec2 uv){return at(uv,lin(textureLod(deep,uv,0.).r));}
void main(){ivec2 c=ivec2(gl_GlobalInvocationID.xy);
 if(p.step_==0){ivec2 hs=imageSize(half_out);if(any(greaterThanEqual(c,hs)))return;vec2 px=1./p.size;vec2 uv=(vec2(c*2)+.5)*px;vec3 o=get(uv);
  if(o.z>p.fade){imageStore(half_out,c,vec4(1.,o.z,0.,0.));return;}
  vec3 r=get(uv+vec2(px.x,0.))-o,l=o-get(uv-vec2(px.x,0.)),d=get(uv+vec2(0.,px.y))-o,u=o-get(uv-vec2(0.,px.y));
  vec3 n=normalize(cross(abs(d.z)<abs(u.z)?d:u,abs(r.z)<abs(l.z)?r:l));if(dot(n,o)>0.)n=-n;
  float R=min(p.reach/(o.z*p.inv.y)*.5,.11);vec2 asp=vec2(p.size.y/p.size.x,1.);int k=(c.x&3)+((c.y&3)<<2);float turn=float((k*7)&15)*.3927;float off=(float((k*11)&15)+.5)/16.;float sum=0.;
  for(int i=0;i<8;i++){float a=(float(i)+off)/8.;float an=turn+float(i)*2.3999;vec3 v=get(uv+vec2(cos(an),sin(an))*asp*R*max(a*a,.04))-o;float vv=dot(v,v);float f=max(1.-vv/(p.reach*p.reach),0.);sum+=f*f*max(dot(v,n)-.012*o.z*.1-.015,0.)/sqrt(vv+.0004);}
  float ao=clamp(1.-sum/8.*p.force,0.,1.);imageStore(half_out,c,vec4(mix(ao,1.,smoothstep(p.fade*.35,p.fade,o.z)),o.z,0.,0.));return;}
 if(any(greaterThanEqual(c,ivec2(p.size))))return;float z=lin(texelFetch(deep,c,0).r);if(z>p.fade)return;
 vec2 hp=1./vec2(textureSize(half_in,0));vec2 b=(floor(vec2(c)*.5)+.0)*hp;float s=0.,w=1e-4;
 for(int j=0;j<4;j++){vec2 q=b+vec2(float(j&1)*2.-1.,float(j>>1)*2.-1.)*hp;vec4 a=textureGather(half_in,q,0),zz=textureGather(half_in,q,1);vec4 g=max(vec4(1.)-abs(zz-z)/(.02*z+.05),0.);s+=dot(a,g);w+=dot(vec4(1.),g);}
 float ao=w>.01?s/w:1.;if(ao>.995)return;vec4 col=imageLoad(pic,c);float lum=dot(col.rgb,vec3(.3,.55,.15));
 ao=mix(ao,1.,.55*smoothstep(.25,1.,lum));imageStore(pic,c,vec4(col.rgb*mix(vec3(ao),vec3(1.),vec3(.10,.06,.0)*(1.-ao)),col.a));}
