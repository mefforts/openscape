shader_type spatial;
// Small life (scripts/small.gd). Everything it does is worked out here from the time; the program only says where each one lives and when it was startled.
// INSTANCE_CUSTOM = when it was startled (0 = it was not, -1 = never comes down), its own number 0..999 + which way it goes / 7, how the ground slopes x, z
render_mode cull_disabled,diffuse_burley;
#include "res://shaders/common.gdshaderinc"
uniform vec3 PIV[11];uniform float now=1.;
uniform int kind=0;       // 0 a bird of the flock, 1 flutters about flowers, 2 lives on the ground
uniform float flaps=5.;   // beats or strides a second
uniform vec4 way=vec4(24.,14.,11.,26.); // birds: how wide they circle, how high, how fast, how long. ground: how far it wanders, how high it hops, how far it runs, how long that takes
uniform float reach=130.;uniform float big=1.;uniform float two=0.; // two = it has two pairs of whole wings
varying vec3 col;varying float gl;varying float al;
mat3 rx(float a){float s=sin(a),c=cos(a);return mat3(vec3(1.,0.,0.),vec3(0.,c,s),vec3(0.,-s,c));}
mat3 ry(float a){float s=sin(a),c=cos(a);return mat3(vec3(c,0.,-s),vec3(0.,1.,0.),vec3(s,0.,c));}
mat3 rz(float a){float s=sin(a),c=cos(a);return mat3(vec3(c,s,0.),vec3(-s,c,0.),vec3(0.,0.,1.));}
// where it is at the time t, measured from its home; w = how much it is flying
vec4 fly(float t,float t0,float id,float dir){
	float up=t0<0.?1.:t0==0.?0.:smoothstep(0.,3.2,t-t0)*(1.-smoothstep(way.w-5.,way.w,t-t0));if(up<=0.)return vec4(0.);
	float R=way.x*(.88+.24*h12(vec2(id,3.))),turn=fract(floor(dir*1.9)*.5)<.25?1.:-1.;float s=t0<0.?t+dir*20.-h12(vec2(id,8.))*2.6:t-t0;float a=dir+3.1416+turn*s*way.z/R;
	vec2 c=t0<0.?vec2(0.):vec2(cos(dir),sin(dir))*R;vec2 p=c+vec2(cos(a),sin(a))*R;p+=vec2(sin(t*.7+id),cos(t*.53+id*2.))*1.6;
	return vec4(p.x*up,(way.y*(.85+.3*h12(vec2(id,5.)))+sin(t*.6+id*1.7)*1.4)*up,p.y*up,up);
}
vec4 crawl(float t,float t0,float id,float dir,vec2 g){ // w = how fast it is going, 0..1
	float P=2.6+3.*h12(vec2(id,1.)),u=t/P+id*.37,k=floor(u),m=clamp((fract(u)-.62)/.38,0.,1.);vec2 a=(h22(vec2(id,mod(k,997.)))-.5)*2.*way.x,b=(h22(vec2(id,mod(k+1.,997.)))-.5)*2.*way.x;vec2 p=mix(a,b,smoothstep(0.,1.,m));float go=m>0.&&m<1.?1.:0.,hop=abs(sin(m*3.1416*3.))*go;
	if(t0>0.){float v=clamp((t-t0)/way.w,0.,1.);p+=vec2(cos(dir),sin(dir))*way.z*v*(2.-v);if(v<1.){go=2.;hop=abs(sin((t-t0)*flaps*3.1416))*1.3;}}
	return vec4(p.x,dot(g,p)+hop*way.y,p.y,go);
}
vec4 hover(float t,float id){float a=t*.9+id;return vec4((sin(a)*1.1+sin(a*.37+2.)*1.7),sin(a*1.7)*.28+sin(a*3.1)*.1,(cos(a*.83)*1.1+sin(a*.29)*1.7),1.);}
void vertex(){
	vec4 I=INSTANCE_CUSTOM;float id=floor(I.y),dir=fract(I.y)*7.,t0=I.x;int q=int(UV.x+.5);vec3 v=VERTEX,n=NORMAL,home=MODEL_MATRIX[3].xyz;float t=now;vec4 p,p2;float phase=t*flaps+h12(vec2(id,9.))*7.;
	float size=big*(.88+.26*h12(vec2(id,2.)));mat3 R=mat3(1.);vec3 h=vec3(0.);float yaw=dir,pitch=0.,roll=0.;
	if(kind==0){
		p=fly(t,t0,id,dir);p2=fly(t+.06,t0,id,dir);vec3 d=(p2.xyz-p.xyz)/.06;float air=smoothstep(.0,.05,p.w),sp=length(d);if(sp>.3){yaw=atan(-d.x,-d.z);pitch=asin(clamp(d.y/sp,-.8,.8))*.7;}
		vec4 p3=fly(t+.4,t0,id,dir);vec3 e=p3.xyz-p2.xyz;float y3=atan(-e.x,-e.z);roll=clamp(sin(y3-yaw)*1.4,-.8,.8)*air;
		float glide=smoothstep(.35,.75,sin(t*.8+id)*.5+.5)*(1.-smoothstep(1.,3.,d.y))*air;float b=sin(phase*6.2832);float up=mix((b*.78+.1),.16+.03*b,glide),out_=mix(sin(phase*6.2832-.9)*.55,.05,glide);
		float fold=1.-air;float s=q==1||q==3?1.:-1.; // folded: the outer half goes under, the whole lies back along the body
		if(q==3||q==4){vec3 o=PIV[q];mat3 m=rz(s*(out_*air));v=m*(v-o)+o;n=m*n;if(fold>.5){v.x=o.x+(v.x-o.x)*-.82;v.y-=.01;}}
		if(q>=1&&q<=4){int w=q>2?q-2:q;vec3 o=PIV[w];mat3 m=fold>.5?ry(-s*1.28)*rz(-s*.55):rz(s*up);v=m*(v-o)+o;n=m*n;}
		if(q==5){float peck=smoothstep(.55,.7,sin(t*1.1+id*3.))*fold;h=vec3(-peck*(1.1+.3*sin(t*13.)),sin(floor(t*.9+id)*4.)*.7*fold,0.);v.y+=.02*fold;}
		pitch+=fold*.16; // they sit up
		if(fold>.5)v.y+=.11*(PIV[3].x+.05)*2.+.02;
	}else if(kind==1){
		p=hover(t,id);p2=hover(t+.05,id);vec3 d=p2.xyz-p.xyz;yaw=atan(-d.x,-d.z);pitch=.25;float b=sin(phase*6.2832);float s=(q==1||q==3)?1.:-1.;
		if(two>.5){if(q>=1&&q<=4){vec3 o=PIV[q];mat3 m=rz(s*(q>2?-b:b)*.6);v=m*(v-o)+o;n=m*n;}}
		else if(q>=1&&q<=4){if(q>2){vec3 o=PIV[q];mat3 m=rz(s*sin(phase*6.2832-.6)*.25);v=m*(v-o)+o;n=m*n;}vec3 o=PIV[q>2?q-2:q];mat3 m=rz(s*(b*.95+.28));v=m*(v-o)+o;n=m*n;}
		p.y+=b*.02;
	}else{
		p=crawl(t,t0,id,dir,I.zw);p2=crawl(t+.12,t0,id,dir,I.zw);vec4 p0=crawl(t-.12,t0,id,dir,I.zw);vec2 d=p2.xz-p0.xz;
		if(length(d)>.004)yaw=atan(-d.x,-d.y);else{float P=2.6+3.*h12(vec2(id,1.)),k=floor(t/P+id*.37);vec2 a=h22(vec2(id,mod(k-1.,997.))),b=h22(vec2(id,mod(k,997.)));yaw=atan(-(b.x-a.x),-(b.y-a.y));}
		float go=min(p.w,1.),leg=sin(phase*6.2832)*go;pitch=clamp((p2.y-p.y)*2.,-.5,.5)*go;
		if(q>=7&&q<=10){float s=way.y>.05?(q<9?1.:-1.):(q==7||q==10?1.:-1.);h=vec3(leg*s*.75,0.,0.);}
		if(q==1||q==2)h=vec3(0.,0.,(q==1?1.:-1.)*(.12+abs(leg)*.35));
		if(q==5)h=vec3(sin(t*1.3+id)*.10-smoothstep(.6,.75,sin(t*.7+id*2.))*.3*(1.-go),sin(floor(t*.8+id)*5.)*.45*(1.-go),0.);
		if(q==6)h=vec3(sin(t*2.+id)*.12,sin(t*(2.+go*8.)+id)*.28,0.);
	}
	if(kind==2||q==5||q==6){if(q>0){vec3 o=PIV[q];mat3 m=ry(h.y)*rx(h.x)*rz(h.z);v=m*(v-o)+o;n=m*n;}}
	R=ry(yaw)*rx(pitch)*rz(roll);vec3 w=home+p.xyz+R*(v*size);float dist=distance(home+p.xyz,CAMERA_POSITION_WORLD);float show=kind==0?1.:1.-smoothstep(reach*.75,reach,dist);w=mix(home+p.xyz,w,show);
	VERTEX=(inverse(MODEL_MATRIX)*vec4(w,1.)).xyz;NORMAL=normalize(R*n);col=COLOR.rgb;al=COLOR.a;gl=UV2.y;
}
void fragment(){
	if(al<.9&&fract(52.9829189*fract(dot(floor(FRAGCOORD.xy),vec2(.06711056,.00583715))))>al+.25)discard;
	vec3 a=mix(vec3(dot(col,vec3(.3,.55,.15))),col,.78);float hi=max(a.r,max(a.g,a.b));a*=min(1.,mix(1.,.46/max(hi,.001),smoothstep(.30,.8,hi)));ALBEDO=a;ROUGHNESS=.62;SPECULAR=.35;RIM=.2;RIM_TINT=.6;BACKLIGHT=a*.25*float(kind==1);if(!FRONT_FACING)NORMAL=-NORMAL;
	EMISSION=col*gl*(.5+2.2*night);
}
