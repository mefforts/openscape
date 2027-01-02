// How everything alive is lit (people, beasts, drakes, the hero): two clear planes of light instead of a slow roll from bright to dark, a warm edge where they meet on skin, and a thin bright rim on the side the sun is on, so that a figure stands out from grass and stone. Overwatch does much the same. cel = 0 is ordinary light
global uniform float cel;
void light(){ // careful: a name in here that is also a uniform of the shader that includes this does not compile
 vec3 N=vec3(NORMAL),L=vec3(LIGHT),V=vec3(VIEW),A=vec3(ALBEDO),B=vec3(BACKLIGHT);float R=float(ROUGHNESS),M=float(METALLIC);vec3 c=vec3(LIGHT_COLOR)*float(ATTENUATION)/3.14159;
 float nl=dot(N,L),nv=clamp(dot(N,V),0.,1.);float flesh=step(.01,B.r);float planes_=mix(.62*smoothstep(-.08,.20,nl)+.36*smoothstep(.34,.66,nl),.74*smoothstep(-.28,.34,nl)+.24*smoothstep(.40,.90,nl),flesh);float lit=mix(max(nl,0.),planes_,cel);
 float turn_=smoothstep(-.32,.02,nl)*(1.-smoothstep(.06,.46,nl));vec3 rich=A/max(max(A.r,max(A.g,A.b)),.02);vec3 df=c*lit+c*(B*1.5+(rich*rich-.35)*.16*(1.-M))*turn_*cel; // where light meets shade the colour is at its fullest
 vec3 h=normalize(V+L);float g=max(1.-R,.02),p=exp2(1.+9.*g);float s=pow(max(dot(N,h),0.),p);s=mix(s,smoothstep(.30,.60,s),cel*.6)*(.02+.98*g*g)*(1.+p*.03);vec3 shine_=c*s*mix(vec3(.16),A*2.6,M)*step(0.,nl);
 if(LIGHT_IS_DIRECTIONAL){float e=smoothstep(.62,.84,1.-nv)*smoothstep(-.25,.35,nl+.2);shine_+=c*e*.30*cel*mix(vec3(.5),rich,.55);}
 DIFFUSE_LIGHT+=max(df,vec3(0.));SPECULAR_LIGHT+=shine_;
}
