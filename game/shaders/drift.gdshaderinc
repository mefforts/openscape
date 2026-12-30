// great rocks that hang in the air: they rise, sink and turn, and hold still for whoever comes close enough to land on them (their collision never moves)
void drift_(inout vec3 v,inout vec3 n,mat4 M,vec3 eye){vec3 o=M[3].xyz;float k=smoothstep(45.,190.,distance(o,eye))*smoothstep(80.,120.,o.y);if(k<=0.)return;float ph=dot(o.xz,vec2(.0137,.0171));float t=TIME;
 float a=(sin(t*.11+ph*3.)*.55+sin(t*.047+ph)*.9)*k;float c=cos(a),s=sin(a);v.xz=mat2(vec2(c,s),vec2(-s,c))*v.xz;n.xz=mat2(vec2(c,s),vec2(-s,c))*n.xz;
 vec3 w=vec3(sin(t*.16+ph*5.)*3.,sin(t*.23+ph*7.)*7.+sin(t*.51+ph)*1.6,cos(t*.13+ph*2.)*3.)*k;mat3 b=mat3(M);v+=(w*b)/dot(b[1],b[1]);}
