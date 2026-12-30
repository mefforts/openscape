#[compute]
#version 450
// How finely each 16 pixel tile of the next frame has to be shaded, judged from this one. A tile is shaded in pairs or squares of pixels only
// where neighbouring pixels are nearly alike, on the scale the eye sees and not the one light is counted in. Everything is measured two pixels
// apart, so a tile already shaded coarsely is judged by the same rule as one that is not, and the area looked at is wider than the tile, because
// the picture will have moved a little by the time the answer is used.
layout(local_size_x=8,local_size_y=8) in;
layout(set=0,binding=0) uniform sampler2D col;
layout(set=0,binding=1,rgba8) uniform restrict writeonly image2D rate;
layout(push_constant) uniform P{ivec2 size;float lim;float deep;ivec2 go;ivec2 pad;}p; // go: how far the picture is moving, pixels a frame
bool cut=false; // leaves are cut out pixel by pixel in the depth pass, and must be cut the same way in the colour pass or holes show
float seen(ivec2 q){vec3 c=texelFetch(col,clamp(q,ivec2(0),p.size-1),0).rgb;float l=dot(max(c,vec3(0)),vec3(.25,.65,.10));return sqrt(l/(l+.6));}
void main(){
 ivec2 t=ivec2(gl_GlobalInvocationID.xy);if(any(greaterThanEqual(t*16,p.size)))return;
 float v[17][17];ivec2 o=t*16-8-p.go;
 if(any(lessThan(o,ivec2(-9)))||any(greaterThan(o+32,p.size+24))){imageStore(rate,t,vec4(0,0,0,1));return;} // comes into view only next frame
 for(int y=0;y<17;y++)for(int x=0;x<17;x++)v[y][x]=seen(o+ivec2(x,y)*2);
 for(int y=0;y<17&&!cut;y++)for(int x=0;x<17;x++)if(any(lessThan(textureGather(col,(vec2(o+ivec2(x,y)*2)+1.)/vec2(p.size),3),vec4(.985)))){cut=true;break;} // every pixel, for a far leaf may be only one across
 vec2 worst=vec2(0);
 for(int b=0;b<4;b++)for(int a=0;a<4;a++){ // cells of 8 pixels: one small bright thing must not drown in a calm tile
  vec2 e=vec2(0);for(int y=0;y<4;y++)for(int x=0;x<4;x++){int i=b*4+y,j=a*4+x;vec2 d=vec2(v[i][j+1]-v[i][j],v[i+1][j]-v[i][j]);e+=d*d;}
  worst=max(worst,e/16.);
 }
 worst=sqrt(worst);vec2 r=vec2(worst.x<p.lim?.63:0.,worst.y<p.lim?.63:0.);
 if(max(worst.x,worst.y)<p.lim*p.deep)r=vec2(1);
 if(cut)r=vec2(0);
 imageStore(rate,t,vec4(r,0,1));
}
